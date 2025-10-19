# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from .schemas import SearchResponse, Listing, Filters
from . import nlu
from .adapters import sheet_source        # نستخدم Google Sheet
from .ranking import rank
from .utils import dedup

import os, httpx
from dotenv import load_dotenv
load_dotenv()

app = FastAPI(title="PropTech AI Aggregator", version="0.2.0")

# ✅ فعّل CORS للواجهة
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],            # أو ["http://localhost:5173"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------- نماذج الطلب الموافقة للفرونت ---------
class FrontSearch(BaseModel):
    q: str = ""
    city: Optional[str] = None
    budget: Optional[int] = None

# --------- مسارات عامة ---------
@app.get("/")
def root():
    return {"message": "API is running. Try /health, /debug/sheet, or POST /search"}

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/debug/sheet_text")
def debug_sheet_text():
    url = os.getenv("SHEET_CSV_URL")
    if not url:
        return {"error": "SHEET_CSV_URL is missing in .env"}
    r = httpx.get(url, timeout=20)
    r.raise_for_status()
    return {"first_300_chars": r.text[:300]}

@app.get("/debug/sheet")
def debug_sheet():
    data = sheet_source.search({})
    return {"count": len(data), "first": (data[0] if data else None)}

# --------- البحث الأساسي (POST + GET اختياري) ---------
def _run_search(q: str = "", city: Optional[str] = None, budget: Optional[int] = None) -> SearchResponse:
    # NLU من النص
    filters_dict = nlu.parse(q or "")

    # لو المستخدم حدّد city/budget يدوياً من الواجهة، نغطي على NLU
    if city:
        filters_dict["city"] = city
    if budget is not None:
        filters_dict["budget"] = budget

    # جلب البيانات من الشيت
    items = sheet_source.search(filters_dict)

    # إزالة التكرار + ترتيب
    items = dedup(items)
    ranked = rank(items, filters_dict)

    # بناء الاستجابة حسب الـ schemas
    listings = [Listing(**it) for it in ranked]
    return SearchResponse(filters=Filters(**filters_dict), results=listings)

@app.post("/search", response_model=SearchResponse)
def search_post(body: FrontSearch):
    return _run_search(q=body.q, city=body.city, budget=body.budget)

# (اختياري) لو تحب تجربة سريعة من المتصفح
@app.get("/search", response_model=SearchResponse)
def search_get(q: str = "", city: Optional[str] = None, budget: Optional[int] = None):
    # budget يصل كسلسلة عبر GET، نحاول نحوله
    try:
        b = int(budget) if budget is not None else None
    except Exception:
        b = None
    return _run_search(q=q, city=city, budget=b)