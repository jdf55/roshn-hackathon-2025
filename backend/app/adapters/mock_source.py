import json, pathlib
from typing import List, Dict, Any

DATA_PATH = pathlib.Path(__file__).resolve().parent.parent / "sample_data.json"

def load_data() -> List[Dict[str,Any]]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def search(filters:Dict[str,Any])->List[Dict[str,Any]]:
    items = load_data()
    def ok(x):
        if filters.get("city") and x["city"] != filters["city"]: return False
        if filters.get("type") and x["type"] != filters["type"]: return False
        if filters.get("bedrooms") and x.get("bedrooms",0) < filters["bedrooms"]: return False
        if filters.get("price_min") and x["price"] < filters["price_min"]: return False
        if filters.get("price_max") and x["price"] > filters["price_max"]: return False
        return True
    return [i for i in items if ok(i)]
