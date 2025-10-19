from sqlalchemy import Column, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import declarative_base

Base = declarative_base()
import hashlib


class Listing(Base):
    __tablename__ = "listings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ext_id = Column(String(100))
    title = Column(String(255), nullable=False)
    price = Column(Integer, nullable=False)
    city = Column(String(100))
    bedrooms = Column(Integer)
    type = Column(String(50))
    url = Column(Text, nullable=False)          # انتبه: بدون unique=True
    source = Column(String(50))
    url_hash = Column(String(64), nullable=False)

    __table_args__ = (
        UniqueConstraint("source", "url_hash", name="uniq_source_urlhash"),
    )
