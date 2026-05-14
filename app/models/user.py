import uuid
import enum
from sqlalchemy import Column, String, Boolean, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

# database.py dosyasında tanımlayacağımız Base sınıfını içe aktarıyoruz
# Eğer henüz database.py'yi yazmadıysan hata verebilir, sorun değil, onu da yazacağız.
from app.database import Base 

# Kullanıcı rolleri için Enum tanımı
class RoleEnum(str, enum.Enum):
    STUDENT = 'student'
    FACULTY = 'faculty'
    ADMIN = 'admin'

class User(Base):
    __tablename__ = 'users'

    # Sütun Tanımlamaları
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)

    university_name = Column(String(150), nullable=False) # Üniversite adı
    department = Column(String(100), nullable=False)      # Bölüm adı
    
    # Rol alanı (Enum)
    role = Column(Enum(RoleEnum), nullable=False)
    
    # Durum bayrakları
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # Zaman damgaları
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())