# backend/app/create_tables.py
from app.db import engine
from app.models import Base

def main():
    print("🔧 Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created successfully!")

if __name__ == "__main__":
    main()
