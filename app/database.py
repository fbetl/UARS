import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Veritabanı URL'sini doğrudan .env'den alıyoruz. 
# Bulamazsa Docker'daki varsayılan adresimizi kullanacak.
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://uars_admin:gizlisifre123@db:5432/uars_db")

# SQLAlchemy motorunu oluşturuyoruz
engine = create_engine(DATABASE_URL)

# Veritabanı oturumlarını (session) yönetecek sınıf
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Tüm modellerimizin miras alacağı temel sınıf
Base = declarative_base()

# Her API isteğinde yeni bir veritabanı bağlantısı açıp, 
# işlem bitince güvenli bir şekilde kapatan fonksiyon
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()