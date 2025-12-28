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
    "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
}

def main():
    r = httpx.get(URL, headers=headers, timeout=15)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")

    offers = soup.select("div.offer_list_item")

    print(f"Found {len(offers)} offers\n")

    for offer in offers[:5]:
        link_el = offer.select_one("a")
        link = BASE_URL + link_el["href"]

        price = None
        for div in offer.find_all("div", class_="col-xs-3"):
            text = div.get_text(strip=True)
            if "€" in text:
                price = text
                break

        print("-----")
        print("Link :", link)
        print("Price:", price)

if __name__ == "__main__":
    main()
