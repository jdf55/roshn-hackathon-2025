# fetch.py
import time
import random
import requests

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/127.0 Safari/537.36"
    ),
    "Accept-Language": "ar,en;q=0.9",
}

def get(url: str, timeout: int = 20, min_delay: float = 1.2, max_delay: float = 2.8) -> str:
    """
    جلب صفحة HTML مع ترويسة مناسبة وتأخير عشوائي بسيط لتخفيف الضغط على الموقع.
    """
    delay = random.uniform(min_delay, max_delay)
    time.sleep(delay)
    resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
    resp.raise_for_status()
    return resp.text
