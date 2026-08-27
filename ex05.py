"""namu.wiki 문서 크롤링 예제.

https://namu.wiki/w/Python 페이지를 requests로 받아
BeautifulSoup으로 본문 텍스트를 추출하여 텍스트 파일로 저장한다.

주의:
- namu.wiki는 클래스명이 빌드마다 바뀌는 난독화 클래스를 사용하므로
  클래스 셀렉터 대신 "모든 h2(섹션 제목)를 포함하는 최소 공통 조상"을
  본문 컨테이너로 찾는 방식을 사용한다.
- 과도한 요청은 차단 대상이 될 수 있으므로 학습 목적으로 1회성 호출만 한다.
"""

import logging
import sys

import requests
from bs4 import BeautifulSoup
from bs4.element import Tag

URL: str = "https://namu.wiki/w/Python"
OUTPUT_FILE: str = "namuwiki_python.txt"
TIMEOUT_SEC: int = 10

# 브라우저 User-Agent가 없으면 403으로 차단될 수 있다.
HEADERS: dict[str, str] = {
  "User-Agent": (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/127.0.0.0 Safari/537.36"
  ),
  "Accept-Language": "ko-KR,ko;q=0.9",
}

logging.basicConfig(
  level=logging.INFO,
  format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def fetch_html(url: str) -> str:
  """페이지 HTML을 받아온다. 실패 시 예외를 그대로 올린다."""
  response = requests.get(url, headers=HEADERS, timeout=TIMEOUT_SEC)
  response.raise_for_status()
  response.encoding = "utf-8"
  logger.info("응답 수신: status=%d, size=%d bytes", response.status_code, len(response.text))
  return response.text


def find_article_body(soup: BeautifulSoup) -> Tag:
  """본문 컨테이너를 찾는다.

  나무위키 문서의 섹션 제목은 h2 태그로 렌더링되므로,
  첫 h2에서 부모 방향으로 올라가며 마지막 h2까지 포함하는
  최소 공통 조상을 본문으로 판단한다.
  """
  headings = soup.find_all("h2")
  if not headings:
    raise ValueError("h2 섹션 제목을 찾을 수 없습니다. 페이지 구조가 변경되었을 수 있습니다.")

  first, last = headings[0], headings[-1]
  last_ancestors = set(map(id, last.parents))

  body = first.parent
  while body is not None and id(body) not in last_ancestors:
    body = body.parent

  if body is None:
    raise ValueError("본문 컨테이너를 찾지 못했습니다.")
  return body


def extract_text(html: str) -> str:
  """HTML에서 본문 텍스트를 추출해 빈 줄을 정리한 문자열로 반환한다."""
  soup = BeautifulSoup(html, "html.parser")

  for tag in soup(["script", "style", "noscript"]):
    tag.decompose()

  body = find_article_body(soup)
  raw_text = body.get_text(separator="\n", strip=True)

  lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
  logger.info("본문 추출 완료: %d줄, %d자", len(lines), sum(len(l) for l in lines))
  return "\n".join(lines)


def save_text(text: str, path: str) -> None:
  """추출한 텍스트를 UTF-8 텍스트 파일로 저장한다."""
  with open(path, "w", encoding="utf-8") as f:
    f.write(text)
  logger.info("저장 완료: %s", path)


def main() -> int:
  try:
    html = fetch_html(URL)
    text = extract_text(html)
    save_text(text, OUTPUT_FILE)
  except requests.RequestException:
    logger.exception("HTTP 요청 실패")
    return 1
  except ValueError:
    logger.exception("본문 추출 실패")
    return 1
  return 0


if __name__ == "__main__":
  sys.exit(main())
