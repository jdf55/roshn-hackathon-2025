from pydantic import BaseModel, Field
from typing import Optional, List

class SearchQuery(BaseModel):
  text: str = Field(..., description="جملة المستخدم الطبيعية")

class Filters(BaseModel):
  city: Optional[str] = None
  price_min: Optional[int] = None
  price_max: Optional[int] = None
  bedrooms: Optional[int] = None
  type: Optional[str] = None
  rent_or_sale: Optional[str] = None  # rent / sale

class Listing(BaseModel):
  id: str
  title: str
  price: int
  city: str
  bedrooms: Optional[int] = None
  type: str
  source: str
  url: Optional[str] = None
  score: float

class SearchResponse(BaseModel):
  filters: Filters
  results: List[Listing]
