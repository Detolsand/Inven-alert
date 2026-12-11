import os
import re
import time
import requests
from bs4 import BeautifulSoup

URL = "https://www.inven.co.kr/board/party/6050"
WEBHOOK_URL = os.environ["DISCORD_WEBHOOK"]
STATE_FILE = "last_post.txt"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    "Referer": "https://www.inven.co.kr/",
}

res = None
for attempt in range(1, 4):
    try:
        res = requests.get(URL, headers=headers, timeout=25)
        res.raise_for_status()
        break
    except requests.RequestException as e:
        print(f"Attempt {attempt}/3 failed: {e}")
        if attempt < 3:
            time.sleep(5)

if res is None:
    print("Inven server temporarily unreachable. Skipping this cycle.")
    exit(0)

res.encoding = res.apparent_encoding
soup = BeautifulSoup(res.text, "html.parser")

posts = []
for tr in soup.select("table tr"):
    tds = tr.find_all("td")
    if len(tds) < 2:
        continue

    num_text = tds[0].get_text(strip=True)
    if not num_text.isdigit():
        continue

    post_id = int(num_text)
    a_tag = tr.select_one("a[href*='/board/party/6050/']") or tr.find("a", href=True)
    if not a_tag:
        continue

    title = " ".join(a_tag.get_text().split())
    title = re.sub(r"\s*\[\d+\]$", "", title).strip()
    link = f"https://www.inven.co.kr/board/party/6050/{post_id}"

    posts.append((post_id, link, title))

print("Found normal posts:", posts[:5])
if not posts:
    exit(0)

latest_id, latest_link, latest_title = max(posts, key=lambda x: x[0])
print(f"Latest post: [{latest_id}] {latest_title} -> {latest_link}")

last_id = 0
if os.path.exists(STATE_FILE):
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        saved = f.read().strip()
        m = re.search(r"(\d+)$", saved)
        if m:
            last_id = int(m.group(1))

if latest_id > last_id:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        f.write(str(latest_id))
    r = requests.post(WEBHOOK_URL, json={
        "content": f"📢 **인벤 CS2 거래게시판 새 글**\n**{latest_title}**\n{latest_link}"
    }, timeout=10)
    print("Discord webhook status:", r.status_code)
