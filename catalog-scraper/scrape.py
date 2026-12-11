"""Catalog scraper: collects products from a paginated catalog into Excel and CSV.

Usage:  py scrape.py [start_url] [max_pages]
Demo target: https://books.toscrape.com (a public practice site).
To adapt it to another site, edit the SELECTORS block only.
"""
import csv, sys, time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

SELECTORS = {
    "item": "article.product_pod",
    "title": "h3 a",            # text taken from the title attribute
    "price": "p.price_color",
    "stock": "p.instock.availability",
    "link": "h3 a",
    "next": "li.next a",
}
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
HEADERS = {"User-Agent": "Mozilla/5.0 (catalog-scraper demo)"}


def parse_page(html, base):
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    for el in soup.select(SELECTORS["item"]):
        a = el.select_one(SELECTORS["title"])
        rating_cls = [c for c in el.select_one("p.star-rating")["class"] if c in RATINGS]
        rows.append({
            "Title": a.get("title", a.get_text(strip=True)),
            "Price": float(el.select_one(SELECTORS["price"]).get_text(strip=True).lstrip("£Â")),
            "In stock": "In stock" in el.select_one(SELECTORS["stock"]).get_text(),
            "Rating": RATINGS.get(rating_cls[0], 0) if rating_cls else 0,
            "URL": urljoin(base, a["href"]),
        })
    nxt = soup.select_one(SELECTORS["next"])
    return rows, (urljoin(base, nxt["href"]) if nxt else None)


def crawl(url, max_pages):
    out, page = [], 0
    while url and page < max_pages:
        r = requests.get(url, headers=HEADERS, timeout=30)
        r.raise_for_status()
        r.encoding = "utf-8"
        rows, url = parse_page(r.text, r.url)
        out.extend(rows)
        page += 1
        print(f"page {page}: {len(rows)} items")
        time.sleep(0.5)  # be polite to the server
    return out


def save(rows, stem="catalog"):
    cols = list(rows[0])
    with open(f"{stem}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    wb = Workbook()
    ws = wb.active
    ws.title = "Catalog"
    ws.append(cols)
    for c in ws[1]:
        c.font = Font(bold=True)
    for r in rows:
        ws.append([r[c] for c in cols])
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for i, c in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(i)].width = min(60, max(len(c), *(len(str(r[c])) for r in rows)) + 2)
    wb.save(f"{stem}.xlsx")


if __name__ == "__main__":
    start = sys.argv[1] if len(sys.argv) > 1 else "https://books.toscrape.com/"
    pages = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    data = crawl(start, pages)
    save(data)
    print(f"saved {len(data)} rows to catalog.xlsx and catalog.csv")
