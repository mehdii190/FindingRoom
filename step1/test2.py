import httpx
from bs4 import BeautifulSoup
import re

AD_URL = "https://www.wg-gesucht.de/wg-zimmer-in-Innsbruck-Pradl.12840485.html"

headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
}

r = httpx.get(AD_URL, headers=headers, timeout=15)
r.raise_for_status()

soup = BeautifulSoup(r.text, "html.parser")

print("STATUS OK")
print(soup.title.text if soup.title else "NO TITLE")


def extract_price(soup):
    # جستجو در تمام divها
    for div in soup.find_all("div"):
        text = div.get_text(" ", strip=True)
        if "Gesamtmiete" in text:
            # پیدا کردن عدد قبل از € و تبدیل به int
            match = re.search(r"Gesamtmiete.*?(\d+)\s*€", text)
            if match:
                return int(match.group(1))
    return None


final_price = extract_price(soup)
if final_price:
    print("FINAL PRICE:", final_price)
else:
    print("Price not found")
