# Catalog scraper

Collects a product catalog (title, price, stock, rating, URL) across paginated pages and writes `catalog.xlsx` (frozen header, filters, column widths) and `catalog.csv` (UTF-8 with BOM, opens correctly in Excel).

```
pip install -r requirements.txt
py scrape.py https://books.toscrape.com/ 3
```

Demo: 3 pages, 60 rows. For another site, edit only the `SELECTORS` block in `scrape.py`. Delay between requests is built in.
