"""Google 이미지 검색 상위 N개의 원본(고화질) 이미지 다운로드.

- 드라이버: undetected-chromedriver 가 크롬 버전에 맞는 드라이버를 자동 다운로드/패치
  (스태틱 바이너리 미사용). 봇 탐지(navigator.webdriver 등)를 우회해 캡차를 피한다.
- 대기: time.sleep 없이 WebDriverWait 로 엘리먼트/상태 활성화를 기다린다.

흐름: 구글 접속 -> 검색 -> 이미지 탭 -> 상위 COUNT개 썸네일을 순서대로 클릭
      -> 우측 패널에 뜨는 원본 이미지 URL 확보 -> requests 로 다운로드.
"""

import logging
import os
from typing import Optional, cast

import requests
import undetected_chromedriver as uc
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

KEYWORD = '아이유'
COUNT = 5
SAVE_DIR = 'images'
WAIT_SEC = 15

# 구글 DOM 은 자주 바뀌므로 셀렉터/스크립트는 한 곳에서 관리
SEL_SEARCH_BOX = 'textarea[name="q"]'
SEL_IMAGE_TAB = 'a[href*="udm=2"]'  # 이미지 탭 링크 (udm=2 = 이미지 검색)

# 실제 결과 썸네일의 클릭 대상은 img 조상의 div[role="button"] 이다.
# 상단 '연관검색' 캐러셀 썸네일(46px)은 크기(>=120px)로 배제한다.
JS_COLLECT_BUTTONS = """
const out = [];
for (const img of document.querySelectorAll('img')) {
  const src = img.currentSrc || img.src || '';
  if (!src.includes('gstatic.com')) continue;
  const rect = img.getBoundingClientRect();
  if (rect.width < 120 || rect.height < 120) continue;
  const btn = img.closest('[role="button"]');
  if (btn) out.push(btn);
}
window.__imgButtons = out;
return out.length;
"""

# 클릭 후 우측 패널의 원본 이미지. 썸네일(gstatic)이 아닌 출처 서버의 http 이미지 중
# naturalWidth 가 가장 큰 것을 원본으로 본다.
JS_BIG_IMAGE = """
let best = null;
for (const img of document.querySelectorAll('img')) {
  const src = img.currentSrc || img.src || '';
  if (!src.startsWith('http')) continue;
  if (src.includes('gstatic.com') || src.includes('google.com')) continue;
  if (img.naturalWidth < 300) continue;
  if (!best || img.naturalWidth > best.naturalWidth) best = img;
}
return best ? best.src : null;
"""

logging.basicConfig(
  level=logging.INFO,
  format='%(asctime)s [%(levelname)s] %(message)s',
)
logger = logging.getLogger(__name__)


def create_driver() -> uc.Chrome:
  """undetected-chromedriver 로 봇 탐지 우회 + 드라이버 자동 다운로드."""
  options = uc.ChromeOptions()
  options.add_argument('--start-maximized')
  options.add_argument('--lang=ko-KR')
  return uc.Chrome(options=options)


def wait_new_high_res(driver: WebDriver, seen_urls: set[str]) -> str:
  """우측 패널의 원본 이미지 URL 이 나타날 때까지 대기.

  썸네일(base64/gstatic)에서 실제 출처 http URL 로 교체되는 시점을 기다린다.
  이미 받은 URL 은 제외해 중복 다운로드를 막는다.
  """
  def _ready(d: WebDriver) -> Optional[str]:
    src = d.execute_script(JS_BIG_IMAGE)
    return src if (src and src not in seen_urls) else None

  return cast(str, WebDriverWait(driver, WAIT_SEC).until(_ready))


def download(url: str, path_without_ext: str) -> str:
  """requests 로 이미지 다운로드. Content-Type 으로 확장자 결정."""
  headers = {'User-Agent': 'Mozilla/5.0', 'Referer': 'https://www.google.com/'}
  res = requests.get(url, headers=headers, timeout=15)
  res.raise_for_status()
  ext = res.headers.get('Content-Type', '').split('/')[-1].split(';')[0] or 'jpg'
  ext = 'jpg' if ext == 'jpeg' else ext
  full_path = f'{path_without_ext}.{ext}'
  with open(full_path, 'wb') as f:
    f.write(res.content)
  return full_path


def main() -> None:
  os.makedirs(SAVE_DIR, exist_ok=True)
  driver = create_driver()
  wait = WebDriverWait(driver, WAIT_SEC)
  seen_urls: set[str] = set()

  try:
    # 1. 구글 접속 후 검색
    driver.get('https://www.google.com')
    box = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, SEL_SEARCH_BOX)))
    box.send_keys(KEYWORD, Keys.ENTER)

    # 2. 이미지 탭 이동
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, SEL_IMAGE_TAB))).click()

    # 3. 결과 썸네일 클릭 버튼이 COUNT개 이상 수집될 때까지 대기
    wait.until(lambda d: d.execute_script(JS_COLLECT_BUTTONS) >= COUNT)

    # 4. 상위 COUNT개 순서대로 클릭 -> 원본 이미지 URL 확보 -> 다운로드
    for i in range(COUNT):
      # 클릭 시 DOM 이 갱신될 수 있으므로 매번 다시 수집 (StaleElement 방지)
      driver.execute_script(JS_COLLECT_BUTTONS)
      button = driver.execute_script('return window.__imgButtons[arguments[0]];', i)
      driver.execute_script('arguments[0].scrollIntoView({block: "center"});', button)
      button.click()

      try:
        url = wait_new_high_res(driver, seen_urls)
      except TimeoutException:
        logger.warning('[%d] 원본 이미지 로드 실패 (타임아웃)', i + 1)
        continue

      seen_urls.add(url)
      try:
        saved = download(url, os.path.join(SAVE_DIR, f'{KEYWORD}_{i + 1}'))
        logger.info('[%d] 저장 완료: %s', i + 1, saved)
      except requests.RequestException as exc:
        logger.error('[%d] 다운로드 실패: %s', i + 1, exc)

  except (TimeoutException, WebDriverException) as exc:
    logger.error('브라우저 처리 실패: %s', exc)
  finally:
    driver.quit()


if __name__ == '__main__':
  main()
