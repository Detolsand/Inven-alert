import os
import re
import requests
from bs4 import BeautifulSoup

URL = "https://party.inven.co.kr/csgo"
WEBHOOK_URL = os.environ["DISCORD_WEBHOOK"]
STATE_FILE = "last_post.txt"

IGNORE_TITLES = {"글쓰기", "목록", "수정", "삭제", "로그인", "회원가입", "검색", "초기화", "이전", "다음", "전체", "공지"}

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    "Referer": "https://party.inven.co.kr/",
}

res = requests.get(URL, headers=headers, timeout=15)
res.encoding = res.apparent_encoding
soup = BeautifulSoup(res.text, "html.parser")

posts = []
for a in soup.find_all("a", href=True):
    href = a["href"].strip()
    title = " ".join(a.get_text().split())

    # 버튼 텍스트나 너무 짧은 텍스트 제외
    if not title or len(title) < 2 or title in IGNORE_TITLES or "글쓰기" in title:
        continue

    # 게시글 번호(1 이상의 숫자) 추출
    match = re.search(r"(?:/csgo/|idx=)(\d+)", href)
    if match and int(match.group(1)) > 0:
        if href.startswith("http"):
            full_link = href
        elif href.startswith("/"):
            full_link = f"https://party.inven.co.kr{href}"
        else:
            full_link = f"https://party.inven.co.kr/csgo/{href}"

        if not any(p[0] == full_link for p in posts):
            posts.append((full_link, title))

print("Found posts:", posts[:5])
if not posts:
    exit(0)

latest_link, latest_title = posts[0]
print("Latest post:", latest_title, latest_link)

last_link = ""
if os.path.exists(STATE_FILE):
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        last_link = f.read().strip()

if latest_link != last_link:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        f.write(latest_link)
    r = requests.post(WEBHOOK_URL, json={
        "content": f"📢 **인벤 CS2 파티모집 새 글**\n**{latest_title}**\n{latest_link}"
    }, timeout=10)
    print("Discord webhook status:", r.status_code)
