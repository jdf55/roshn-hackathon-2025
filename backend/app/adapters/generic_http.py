import httpx
from typing import Dict, Any, List

async def fetch_json(url:str, params:Dict[str,Any]|None=None, headers:Dict[str,str]|None=None)->Any:
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url, params=params, headers=headers)
        r.raise_for_status()
        return r.json()

async def search_example_public(filters:Dict[str,Any])->List[Dict[str,Any]]:
    _ = filters
    return []
