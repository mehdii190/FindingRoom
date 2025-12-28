import httpx
from bs4 import BeautifulSoup
import re

BASE_URL = "https://www.wg-gesucht.de"
URL = "https://www.wg-gesucht.de/wg-zimmer-und-1-zimmer-wohnungen-und-wohnungen-und-haeuser-in-Innsbruck.161.0+1+2+3.1.0.html"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Referer": "https://www.google.com/"
}


def main():
    r = httpx.get(URL, headers=headers, timeout=15)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")


    price = soup.find_all("div", class_="col-xs-3")
    
    for div in price:
        text = div.get_text(strip=True)

        # فقط قیمت
        if "€" in text:
            
            print("Price found:", text)
            

if __name__ == "__main__":
    main()
