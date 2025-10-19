import re
from typing import Dict, Any

CITIES = ["الرياض","جدة","الدمام","الخبر","مكة","المدينة","الطائف","أبها","حائل","تبوك","جازان","ينبع","القصيم","بريدة","الظهران","خميس مشيط"]
TYPES = {"شقة":"apartment","شقه":"apartment","فيلا":"villa","بيت":"villa","أرض":"land","عمارة":"building"}
RENT_WORDS = {"ايجار":"rent","إيجار":"rent","استأجر":"rent","شهري":"rent","بيع":"sale","شراء":"sale","أبيع":"sale","تمليك":"sale"}

def _to_int(num_text:str)->int|None:
    num_text = num_text.replace(",", "").replace("٬","")
    m = re.search(r'(\d+(\.\d+)?)\s*(مليون|الف|ألف|k|K|m|M)?', num_text, re.I)
    if not m: return None
    val = float(m.group(1))
    unit = m.group(3)
    if unit:
        if unit.lower() in ["m","مليون"]: val *= 1_000_000
        elif unit.lower() in ["k","الف","ألف"]: val *= 1_000
    return int(val)

def parse(text:str)->Dict[str,Any]:
    t = text.strip()
    filters: Dict[str,Any] = {}
    for c in CITIES:
        if c in t: filters["city"] = c; break
    for k,v in TYPES.items():
        if k in t: filters["type"] = v; break
    for k,v in RENT_WORDS.items():
        if k in t: filters["rent_or_sale"] = v; break
    m_range = re.search(r'من\s+([0-9\.\,kKmMألفالفمليون]+)\s*(إلى|-)\s*([0-9\.\,kKmMألفالفمليون]+)', t)
    if m_range:
        filters["price_min"] = _to_int(m_range.group(1))
        filters["price_max"] = _to_int(m_range.group(3))
    else:
        m_max = re.search(r'(حدي|ب|بحدود|ميزانيتي|ماكس|حتى)\s*([0-9\.\,kKmMألفالفمليون]+)', t)
        if m_max: filters["price_max"] = _to_int(m_max.group(2))
        m_num = re.search(r'(\d[\d\.\,]*\s*(?:مليون|ألف|الف|k|K|m|M)?)', t)
        if m_num and "price_max" not in filters:
            filters["price_max"] = _to_int(m_num.group(1))
    m_bed = re.search(r'(\d+)\s*(غرف|غرفة|غرفه|bed|غ)', t)
    if m_bed: filters["bedrooms"] = int(m_bed.group(1))
    return filters
