import os, csv, io
import httpx
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

load_dotenv()
SHEET_URL = os.getenv("SHEET_CSV_URL")

COLUMNS = {
    "id": ["id", "معرّف", "رقم"],
    "title": ["title", "العنوان", "وصف"],
    "price": ["price", "السعر"],
    "city": ["city", "المدينة"],
    "bedrooms": ["bedrooms", "الغرف", "عدد الغرف"],
    "type": ["type", "النوع"],
    "url": ["url", "رابط", "link"]
}

def _find(row:Dict[str,str], keys:list[str])->Optional[str]:
    # يبحث باسم العمود (case-insensitive) ويرجع str نظيفة
    for k in keys:
        if k in row and row[k] != "":
            return str(row[k]).strip()
    lower = {k.lower(): ("" if v is None else str(v)) for k,v in row.items()}
    for k in keys:
        if k.lower() in lower and lower[k.lower()].strip() != "":
            return lower[k.lower()].strip()
    return None

def _to_int(val:Optional[str])->Optional[int]:
    if not val: return None
    txt = str(val).replace(",", "").replace(" ", "").replace("٬","")
    try:
        return int(float(txt))
    except:
        return None

def _norm_type(t:Optional[str])->str:
    if not t: return "apartment"
    t = t.strip().lower()
    if "ap" in t or "شقه" in t or "شقة" in t: return "apartment"
    if "vil" in t or "فيلا" in t or "بيت" in t: return "villa"
    if "land" in t or "ارض" in t or "أرض" in t: return "land"
    return t

def search(filters:Dict[str,Any])->List[Dict[str,Any]]:
    if not SHEET_URL:
        print("[Sheet] SHEET_CSV_URL مفقود في .env")
        return []
    try:
        r = httpx.get(SHEET_URL, timeout=20, follow_redirects=True)
        r.raise_for_status()
        csv_data = r.text
    except Exception as e:
        print("[Sheet] فشل الجلب:", e)
        return []

    items: List[Dict[str,Any]] = []
    reader = csv.DictReader(io.StringIO(csv_data))
    count_raw = 0
    for row in reader:
        count_raw += 1
        price = _to_int(_find(row, COLUMNS["price"]))
        city = (_find(row, COLUMNS["city"]) or "").strip()
        typ = _norm_type(_find(row, COLUMNS["type"]))
        bedrooms = _to_int(_find(row, COLUMNS["bedrooms"]))

        # فلترة مبدئية بناءً على الطلب
        if filters.get("city") and city != filters["city"]:
            continue
        if filters.get("price_min") and price is not None and price < filters["price_min"]:
            continue
        if filters.get("price_max") and price is not None and price > filters["price_max"]:
            continue
        if filters.get("type") and typ != filters["type"]:
            continue
        if filters.get("bedrooms") and bedrooms is not None and bedrooms < filters["bedrooms"]:
            continue

        items.append({
            "id": _find(row, COLUMNS["id"]) or f"sheet-{len(items)+1}",
            "title": _find(row, COLUMNS["title"]) or "عقار بدون عنوان",
            "price": price or 0,
            "city": city,
            "bedrooms": bedrooms,
            "type": typ,
            "source": "GoogleSheet",
            "url": _find(row, COLUMNS["url"]),
        })
        
    print(f"[Sheet] read_ok={len(items)} (after filters)")
    print(f"[Sheet] صفوف CSV المقروءة: {count_raw} | المطابقة للفلاتر: {len(items)}")
    # مثال: أول عنصر للمعاينة
    if items:
        print("[Sheet] مثال أول عنصر:", items[0])
    return items
