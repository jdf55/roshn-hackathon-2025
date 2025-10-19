# pipeline.py
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..db import SessionLocal
from ..models import Listing

def upsert_listings(items: list[dict], unique_by: str = "url") -> dict:
    """
    يحفظ النتائج في MySQL مع منع التكرار حسب الحقل المحدد (url أو ext_id).
    """
    db: Session = SessionLocal()
    inserted, updated, skipped = 0, 0, 0
    try:
        for it in items:
            key_val = it.get(unique_by)
            if not key_val:
                skipped += 1
                continue

            # افحص هل موجود مسبقًا
            if unique_by == "url":
                stmt = select(Listing).where(Listing.url == key_val)
            else:
                stmt = select(Listing).where(Listing.ext_id == key_val)
            existing = db.execute(stmt).scalar_one_or_none()

            if existing:
                # تحديث بسيط
                existing.title = it.get("title") or existing.title
                existing.price = it.get("price") or existing.price
                existing.city = it.get("city") or existing.city
                existing.bedrooms = it.get("bedrooms") or existing.bedrooms
                existing.type = it.get("type") or existing.type
                existing.source = it.get("source") or existing.source
                updated += 1
            else:
                db.add(Listing(**it))
                inserted += 1
        db.commit()
        return {"inserted": inserted, "updated": updated, "skipped": skipped}
    finally:
        db.close()
