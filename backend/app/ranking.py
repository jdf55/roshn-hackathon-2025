from typing import Dict, Any, List
def score(item:Dict[str,Any], filters:Dict[str,Any])->float:
    s = 0.0
    if filters.get("city") and item["city"] == filters["city"]: s += 2
    if filters.get("type") and item["type"] == filters["type"]: s += 1.5
    if filters.get("bedrooms"):
        if item.get("bedrooms",0) >= filters["bedrooms"]: s += 1.0
    if filters.get("price_max"):
        diff = abs(item["price"] - filters["price_max"])
        s += max(0, 1.5 - diff / max(filters["price_max"],1) * 1.5)
    return round(s, 3)

def rank(items:List[Dict[str,Any]], filters:Dict[str,Any])->List[Dict[str,Any]]:
    for it in items:
        it["score"] = score(it, filters)
    return sorted(items, key=lambda x: x["score"], reverse=True)
