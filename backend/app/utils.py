def normalize_type(t:str|None)->str|None:
    if not t: return None
    return t

def dedup(items:list[dict])->list[dict]:
    """يزيل التكرار بناءً على (title, price, city, type)."""
    seen = set()
    out = []
    for it in items:
        key = (it.get("title"), it.get("price"), it.get("city"), it.get("type"))
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out
