from pydantic import BaseModel, EmailStr, ConfigDict, field_validator
from uuid import UUID

from app.models.user import RoleEnum

# 1. Temel Şema (Ortak Alanlar)
class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    role: RoleEnum
    # Yeni Alanlar: Tüm şemalarda ortak olması için buraya ekliyoruz
    university_name: str
    department: str

# 2. Kayıt Şeması (Request)
class UserCreate(UserBase):
    password: str

# 3. Çıktı Şeması (Response) — eski/manuel DB satırlarında NULL veya geçersiz e-posta için gevşetilir
class UserOut(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: RoleEnum
    university_name: str = ""
    department: str = ""
    is_active: bool = True

    model_config = ConfigDict(from_attributes=True)

    @field_validator("email", mode="before")
    @classmethod
    def email_as_str(cls, v):
        if v is None:
            return ""
        return str(v).strip()

    @field_validator("full_name", "university_name", "department", mode="before")
    @classmethod
    def none_to_str(cls, v):
        if v is None:
            return ""
        return str(v).strip()

    @field_validator("role", mode="before")
    @classmethod
    def normalize_role(cls, v):
        if isinstance(v, RoleEnum):
            return v
        if isinstance(v, str):
            s = v.strip()
            try:
                return RoleEnum(s.lower())
            except ValueError:
                pass
            upper_map = {
                "STUDENT": RoleEnum.STUDENT,
                "FACULTY": RoleEnum.FACULTY,
                "ADMIN": RoleEnum.ADMIN,
            }
            if s.upper() in upper_map:
                return upper_map[s.upper()]
        return v

# 4. Veritabanı İçi Kullanım Şeması
class UserInDB(UserBase):
    id: UUID
    password_hash: str
    is_active: bool
    is_verified: bool

    model_config = ConfigDict(from_attributes=True)
