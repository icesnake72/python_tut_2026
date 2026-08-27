"""구글 이미지 검색 크롤링 예제 (Selenium).

구글 메인 페이지에서 "아이유"를 검색한 뒤 이미지 탭으로 이동,
썸네일을 순서대로 클릭하여 우측 패널에 뜨는 고화질(원본) 이미지를
앞에서부터 5장 다운로드하여 저장한다.

동작 확인 기준 셀렉터 (구글 UI 변경 시 수정 필요):
- 검색창: textarea[name='q']
- 이미지 탭: href에 "udm=2"가 포함된 링크
- 썸네일: div[jsname='dTDiAc']
- 우측 패널 원본 이미지: img[jsname='kn3ccd']

주의:
- headless 모드는 구글 봇 감지에 걸리므로 일반 창 모드로 실행한다.
- 학습 목적의 소량(5장) 다운로드 예제이며, 이미지 저작권은 각 출처에 있다.
"""

import logging
import mimetypes
import sys
import time
from pathlib import Path

import requests
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait

SEARCH_KEYWORD: str = "아이유"
MAX_IMAGES: int = 5
SAVE_DIR: Path = Path("images")
WAIT_SEC: int = 10

THUMBNAIL_SELECTOR: str = "div[jsname='dTDiAc']"
FULL_IMAGE_SELECTOR: str = "img[jsname='kn3ccd']"

DOWNLOAD_HEADERS: dict[str, str] = {
  "User-Agent": (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/127.0.0.0 Safari/537.36"
  ),
  "Referer": "https://www.google.com/",
}

logging.basicConfig(
  level=logging.INFO,
  format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def create_driver() -> WebDriver:
  """자동화 감지 완화 옵션을 적용한 Chrome 드라이버를 생성한다."""
  options = Options()
  options.add_argument("--window-size=1400,1000")
  options.add_argument("--lang=ko-KR")
  options.add_argument("--disable-blink-features=AutomationControlled")
  options.add_experimental_option("excludeSwitches", ["enable-automation"])
  options.add_experimental_option("useAutomationExtension", False)
  return webdriver.Chrome(options=options)


def search_keyword(driver: WebDriver, keyword: str) -> None:
  """구글 메인에서 키워드를 검색한다."""
  driver.get("https://www.google.com")
  search_box = WebDriverWait(driver, WAIT_SEC).until(
    lambda d: d.find_element(By.CSS_SELECTOR, "textarea[name='q']")
  )
  search_box.send_keys(keyword, Keys.ENTER)
  WebDriverWait(driver, WAIT_SEC).until(lambda d: "search" in d.current_url)
  logger.info("검색 완료: %s", keyword)


def go_to_image_tab(driver: WebDriver) -> None:
  """검색 결과 상단의 이미지 탭으로 이동한다."""
  image_tab = WebDriverWait(driver, WAIT_SEC).until(
    lambda d: next(
      (
        a for a in d.find_elements(By.CSS_SELECTOR, "a")
        if "udm=2" in (a.get_attribute("href") or "") and a.text == "이미지"
      ),
      None,
    )
  )
  if image_tab is None:
    raise TimeoutException("이미지 탭 링크를 찾지 못했습니다.")
  image_tab.click()
  WebDriverWait(driver, WAIT_SEC).until(
    lambda d: d.find_elements(By.CSS_SELECTOR, THUMBNAIL_SELECTOR)
  )
  logger.info("이미지 탭 이동 완료")


def get_full_image_url(driver: WebDriver) -> str | None:
  """썸네일 클릭 후 우측 패널의 원본 이미지 URL을 기다렸다가 반환한다.

  패널에는 처음에 gstatic 썸네일(encrypted-tbn)이 떴다가
  원본 URL로 교체되므로, 교체될 때까지 대기한다.
  """
  def _full_src(d: WebDriver) -> str | None:
    for img in d.find_elements(By.CSS_SELECTOR, FULL_IMAGE_SELECTOR):
      src = img.get_attribute("src") or ""
      if src.startswith("http") and "encrypted-tbn" not in src:
        return src
    return None

  try:
    return WebDriverWait(driver, WAIT_SEC).until(_full_src)
  except TimeoutException:
    return None


def download_image(url: str, save_path_without_ext: Path) -> Path | None:
  """이미지를 다운로드해 Content-Type에 맞는 확장자로 저장한다."""
  try:
    response = requests.get(url, headers=DOWNLOAD_HEADERS, timeout=10)
    response.raise_for_status()
  except requests.RequestException as e:
    logger.warning("다운로드 실패 (%s): %s", url[:60], e)
    return None

  content_type = response.headers.get("Content-Type", "").split(";")[0].strip()
  ext = mimetypes.guess_extension(content_type) or ".jpg"
  if ext == ".jpe":
    ext = ".jpg"

  save_path = save_path_without_ext.with_suffix(ext)
  save_path.write_bytes(response.content)
  return save_path


def crawl_images(driver: WebDriver, count: int) -> int:
  """썸네일을 앞에서부터 클릭하며 원본 이미지 count장을 저장한다."""
  SAVE_DIR.mkdir(exist_ok=True)
  saved = 0
  index = 0

  while saved < count:
    thumbnails = driver.find_elements(By.CSS_SELECTOR, THUMBNAIL_SELECTOR)
    if index >= len(thumbnails):
      logger.warning("썸네일이 더 이상 없습니다. (저장 %d장)", saved)
      break

    try:
      thumbnails[index].click()
    except WebDriverException as e:
      logger.warning("썸네일 클릭 실패 (index=%d): %s", index, e)
      index += 1
      continue

    url = get_full_image_url(driver)
    index += 1

    if url is None:
      logger.warning("원본 이미지 URL을 찾지 못해 건너뜁니다. (index=%d)", index - 1)
      continue

    save_path = download_image(url, SAVE_DIR / f"iu_{saved + 1:02d}")
    if save_path is None:
      continue

    saved += 1
    logger.info("[%d/%d] 저장 완료: %s (%s)", saved, count, save_path, url[:60])
    time.sleep(1)  # 과도한 요청 방지

  return saved


def main() -> int:
  driver = create_driver()
  try:
    search_keyword(driver, SEARCH_KEYWORD)
    go_to_image_tab(driver)
    saved = crawl_images(driver, MAX_IMAGES)
  except (TimeoutException, WebDriverException):
    logger.exception("크롤링 실패")
    return 1
  finally:
    driver.quit()

  logger.info("총 %d장 저장 완료 (폴더: %s/)", saved, SAVE_DIR)
  return 0 if saved == MAX_IMAGES else 1


if __name__ == "__main__":
  sys.exit(main())
