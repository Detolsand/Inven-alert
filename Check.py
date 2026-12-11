import os
import re
import requests
from bs4 import BeautifulSoup

URL = "https://party.inven.co.kr/csgo"
WEBHOOK_URL = os.environ["DISCORD_WEBHOOK"]
STATE_FILE = "last_post.txt"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    "Referer": "https://party.inven.co.kr/",
}

res = requests.get(URL, headers=headers, timeout=15)
res.encoding = res.apparent_encoding
print("HTTP Status:", res.status_code, "HTML Length:", len(res.text))

soup = BeautifulSoup(res.text, "html.parser")

posts = []
for a in soup.find_all("a", href=True):
    href = a["href"].strip()
    title = " ".join(a.get_text().split())
    if title and len(title) >= 2 and re.search(r"(/csgo/\d+|idx=\d+|party\.inven\.co\.kr/csgo/\d+)", href):
        if href.startswith("http"):
            full_link = href
        elif href.startswith("/"):
            full_link = f"https://party.inven.co.kr{href}"
        else:
            full_link = f"https://party.inven.co.kr/csgo/{href}"
        if not any(p[0] == full_link for p in posts):
            posts.append((full_link, title))

print("Found posts count:", len(posts))
if not posts:
    print("Sample links:", [a["href"] for a in soup.find_all("a", href=True)[:25]])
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
    prefix = "✅ **[연동 테스트 완료] 현재 최신 파티 글**" if last_link == "" else "📢 **인벤 CS2 파티모집 새 글**"
    r = requests.post(WEBHOOK_URL, json={
        "content": f"{prefix}\n**{latest_title}**\n{latest_link}"
    }, timeout=10)
    print("Discord webhook status:", r.status_code)
