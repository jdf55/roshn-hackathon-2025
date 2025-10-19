# aqar_scraper.py
from bs4 import BeautifulSoup
from .fetch import get
import os, re
from urllib.parse import urljoin, urlparse

BASE = "https://sa.aqar.fm"

DEBUG_DIR = os.path.join(os.getcwd(), "scratch")
os.makedirs(DEBUG_DIR, exist_ok=True)

def _save_debug_html(name: str, html: str):
    path = os.path.join(DEBUG_DIR, name)
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"[DEBUG] saved HTML -> {path}")
    except Exception as e:
        print("[DEBUG] save failed:", e)

# -----------------------
# Utilities
# -----------------------

def normalize_url(u: str | None) -> str | None:
    """تطبيع الرابط: يجعله مطلقًا ويزيل السلاش الأخير."""
    if not u:
        return None
    u = urljoin(BASE, u.strip())
    return u.rstrip("/")

# مسارات/صفحات نعرف أنها ليست إعلان فعلي
EXCLUDE_PREFIXES = {
    "", "/", "/شقق", "/عقارات", "/مشاريع", "/map", "/login", "/about", "/contact", "/terms"
}
# اعتبر المسار القصير جدًا (بايتات قليلة) غير إعلان
_SHORT_PATH_BYTES = 8
# وجود رقم طويل (>=5) غالبًا يدل على آيدي إعلان
_PAT_LONG_DIGIT = re.compile(r"\d{5,}")

def looks_like_listing(u: str | None) -> bool:
    """فلترة صارمة: استبعد الهوم/التصنيفات/الترقيم وقَبَل فقط ما يشبه إعلان."""
    u = normalize_url(u)
    if not u:
        return False
    if u == BASE:
        return False
    p = urlparse(u)
    path = (p.path or "").strip()
    if path in EXCLUDE_PREFIXES:
        return False

    # استبعاد مسارات قصيرة جدًا/عامة
    if len(path.encode("utf-8")) <= _SHORT_PATH_BYTES:
        return False

    # استبعاد ترقيم صفحات التصنيف مثل /شقق/2 أو /عقارات/3
    segs = [s for s in path.split("/") if s]
    if segs:
        first = segs[0]
        if first in {"شقق", "عقارات", "مشاريع"}:
            # /شقق  أو  /شقق/2  أو /عقارات/3
            if len(segs) == 1:
                return False
            if len(segs) == 2 and segs[1].isdigit():
                return False

    # لازم نلاقي رقم طويل داخل المسار (يدل على آيدي/معرّف)
    if not _PAT_LONG_DIGIT.search(path):
        return False

    return True

def parse_price(txt: str) -> int:
    """استخراج أول رقم من نص السعر."""
    if not txt:
        return 0
    m = re.search(r"(\d[\d\s,\.]+)", txt)
    if not m:
        return 0
    clean = m.group(1)
    clean = clean.replace(",", "").replace(" ", "").replace("٫", "").replace("٬", "")
    try:
        return int(float(clean))
    except:
        return 0

def _cascade_select_cards(soup: BeautifulSoup):
    """
    جرّب عدة محددات لالتقاط البطاقات/الروابط. نبدأ بالأضيق ثم الأوسع.
    ملاحظة: لو DOM تغيّر، نرجع لكل الروابط كـ fallback.
    """
    selectors = [
        "article a[href]",
        "div.card a[href]",
        "[data-testid*='card'] a[href]",
        "li a[href]",
        "div a[href]",
    ]
    for sel in selectors:
        cards = soup.select(sel)
        if len(cards) >= 5:
            print(f"[SCRAPER] using selector: {sel} -> {len(cards)} nodes")
            return cards
    links = soup.select("a[href]")
    print(f"[SCRAPER] fallback to links: {len(links)}")
    return links

def _extract_from_card(node) -> dict | None:
    """يحاول استخراج (url/title/price/bedrooms...) من عقدة واحدة."""
    # الرابط أولًا
    href = None
    if hasattr(node, "get"):
        href = node.get("href")
    if not href and hasattr(node, "select_one"):
        a = node.select_one("a[href]")
        href = a.get("href") if a else None

    url = normalize_url(href)
    if not looks_like_listing(url):
        return None

    # العنوان
    title = ""
    title_el = None
    if hasattr(node, "select_one"):
        for sel in ["h2", "h3", ".title", "[title]"]:
            title_el = node.select_one(sel)
            if title_el:
                break
    if title_el:
        title = title_el.get_text(strip=True)
    elif hasattr(node, "get_text"):
        title = node.get_text(" ", strip=True)[:255]

    # السعر
    price = 0
    if hasattr(node, "select"):
        price_texts = []
        for sel in [".price", "[class*='price']", "*"]:
            for el in node.select(sel):
                t = el.get_text(" ", strip=True)
                if "ريال" in t or re.search(r"\d[\d\s,\.]+", t):
                    price_texts.append(t)
                    if len(price_texts) > 3:
                        break
            if price_texts:
                break
        for t in price_texts:
            price = parse_price(t)
            if price:
                break

    # غرف (اختياري)
    bedrooms = None
    if hasattr(node, "get_text"):
        txt = node.get_text(" ", strip=True)
        m = re.search(r"(\d+)\s*(?:غرف|غرفة|غرفه|bed|غرف نوم)", txt, re.IGNORECASE)
        if m:
            bedrooms = int(m.group(1))

    return {
        "ext_id": None,                 # ممكن لاحقًا تستخرج آيدي من الـ URL
        "title": title or "إعلان عقاري",
        "price": price or 0,
        "city": "الرياض",               # تتغير من الدالة الرئيسية
        "bedrooms": bedrooms,
        "type": "apartment",            # هذه صفحة شقق
        "url": url,
        "source": "aqar.fm",
    }

# -----------------------
# Entry
# -----------------------
def scrape_aqar_list(city_slug: str = "الرياض", page: int = 1) -> list[dict]:
    """يجلب صفحة الشقق للصفحة المطلوبة ويعيد عناصر نظيفة."""
    url = f"{BASE}/%D8%B4%D9%82%D9%82?p={page}"
    html = get(url)
    _save_debug_html(f"aqar_page_{page}.html", html)

    soup = BeautifulSoup(html, "lxml")
    nodes = _cascade_select_cards(soup)

    items: list[dict] = []
    seen: set[str] = set()

    for node in nodes:
        item = _extract_from_card(node)
        if not item:
            continue
        # غيّر المدينة لو مررت city_slug
        item["city"] = city_slug
        # منع تكرار الرابط داخل نفس الصفحة
        if item["url"] in seen:
            continue
        seen.add(item["url"])
        items.append(item)

    print(f"[SCRAPER] page={page} -> parsed items: {len(items)}")
    return items
