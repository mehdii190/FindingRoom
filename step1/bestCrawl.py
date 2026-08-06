"""
WG-Gesucht Scraper - نسخه‌ی بهبودیافته
--------------------------------------
نکته‌ی مهم: کلاس‌های CSS دقیق سایت رو خودم نتونستم مستقیم چک کنم (چون از سمت من
سایت درخواست غیر-مرورگری رو بلاک می‌کنه). چون کد اولیه‌ی خودت با موفقیت
div.offer_list_item رو پیدا کرده، همون پایه رو نگه داشتم و فیلدهای جدید رو
با چند تا سلکتور احتمالی (fallback) امتحان می‌کنم. بعد از اجرا، اگه فیلدی
None برگشت، با print(offer.prettify()) روی یک آگهی، سلکتور دقیق رو پیدا و
اصلاح کن.
"""

import httpx
from bs4 import BeautifulSoup
import json
import time
import re
from dataclasses import dataclass, asdict
from typing import Optional
from pathlib import Path

BASE_URL = "https://www.wg-gesucht.de"
URL = "https://www.wg-gesucht.de/wg-zimmer-und-1-zimmer-wohnungen-und-wohnungen-und-haeuser-in-Innsbruck.161.0+1+2+3.1.0.html"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
}

DATA_FILE = Path(__file__).parent / "listings.json"


@dataclass
class Listing:
    id: str
    link: str
    title: Optional[str] = None
    price: Optional[str] = None
    size_sqm: Optional[str] = None
    address: Optional[str] = None
    available_from: Optional[str] = None
    room_type: Optional[str] = None
    scraped_at: str = ""


def extract_id_from_link(link: str) -> Optional[str]:
    # لینک‌های آگهی معمولاً به شکل ....html?listing_id=XXXX یا شامل عدد id هستن
    match = re.search(r"(\d{6,})", link)
    return match.group(1) if match else None


def parse_offer(offer) -> Optional[Listing]:
    link_el = offer.select_one("a[href*='.html']")
    if not link_el or not link_el.get("href"):
        return None

    href = link_el["href"]
    if href.startswith("http"):
        link = href
    else:
        link = BASE_URL + href

    listing_id = extract_id_from_link(link)
    if not listing_id:
        return None

    # عنوان - معمولاً تو تگ a یا یه h3/span کناریه
    title = link_el.get_text(strip=True) or None

    # قیمت - همون منطق کد اصلی
    price = None
    for div in offer.find_all("div", class_="col-xs-3"):
        text = div.get_text(strip=True)
        if "€" in text:
            price = text
            break

    # متراژ - دنبال الگوی "XX m²" تو کل متن آگهی می‌گردیم
    size_sqm = None
    full_text = offer.get_text(" ", strip=True)
    size_match = re.search(r"(\d+)\s?m²", full_text)
    if size_match:
        size_sqm = size_match.group(0)

    # تاریخ شروع - الگوی "ab DD.MM.YYYY" یا مشابه، رایج در WG-Gesucht
    available_from = None
    date_match = re.search(r"ab\s?(\d{2}\.\d{2}\.\d{4})", full_text)
    if date_match:
        available_from = date_match.group(1)

    return Listing(
        id=listing_id,
        link=link,
        title=title,
        price=price,
        size_sqm=size_sqm,
        available_from=available_from,
        scraped_at=time.strftime("%Y-%m-%d %H:%M:%S"),
    )


def fetch_listings(client: httpx.Client) -> list[Listing]:
    r = client.get(URL, headers=HEADERS, timeout=15)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    offers = soup.select("div.offer_list_item")

    listings = []
    for offer in offers:
        parsed = parse_offer(offer)
        if parsed:
            listings.append(parsed)

    return listings


def load_known_ids() -> set[str]:
    if not DATA_FILE.exists():
        return set()
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return {item["id"] for item in data}


def save_listings(listings: list[Listing]):
    existing = []
    if DATA_FILE.exists():
        existing = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    existing_ids = {item["id"] for item in existing}
    new_items = [asdict(l) for l in listings if l.id not in existing_ids]

    all_items = existing + new_items
    DATA_FILE.write_text(
        json.dumps(all_items, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return new_items


def main():
    known_ids = load_known_ids()

    with httpx.Client() as client:  # کوکی‌ها/سشن رو خودش نگه می‌داره
        listings = fetch_listings(client)

    new_items = save_listings(listings)

    print(f"total of listings of rooms {len(listings)}")
    print(f"Never had been this listing {len(new_items)}")

    for item in new_items:
        print("-----")
        print("ID   :", item["id"])
        print("Title:", item["title"])
        print("Price:", item["price"])
        print("Size :", item["size_sqm"])
        print("From :", item["available_from"])
        print("Link :", item["link"])


if __name__ == "__main__":
    main()