import httpx
from bs4 import BeautifulSoup
import re

URL = "https://www.wg-gesucht.de/wg-zimmer-und-1-zimmer-wohnungen-und-wohnungen-und-haeuser-in-Innsbruck.161.0+1+2+3.1.0.html"

headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
}

r = httpx.get(URL, headers=headers, timeout=15)
r.raise_for_status()

soup = BeautifulSoup(r.text, "html.parser")

links = soup.find_all("a", href=True)

ads = []

pattern = re.compile(r"\.\d+\.html$")  # فقط آگهی واقعی

for a in links:
    href = a["href"]

    if (
        href.startswith("/wg-zimmer-")
        or href.startswith("/1-zimmer-wohnung-")
    ) and pattern.search(href):
        ads.append("https://www.wg-gesucht.de" + href)

ads = list(set(ads))

print("Ads of Houses: ", len(ads))
for link in ads:
    print(link)
