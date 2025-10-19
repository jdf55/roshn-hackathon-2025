from ..scrapers.aqar_scraper import scrape_aqar_list
from ..scrapers.pipeline import upsert_listings

def main():
    all_items = []
    for page in (1, 2):
        items = scrape_aqar_list(city_slug="الرياض", page=page)
        print(f"[RUN] collected from page {page}: {len(items)}")
        all_items.extend(items)

    print(f"[RUN] total collected: {len(all_items)}")
    res = upsert_listings(all_items, unique_by="url")
    print(f"✅ Done. Inserted: {res['inserted']}, Updated: {res['updated']}, Skipped: {res['skipped']}")

if __name__ == "__main__":
    main()
