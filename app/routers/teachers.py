from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.database import get_db
from app.models.user import User, RoleEnum
from app.schemas.user import UserOut
# from app.schemas.schedule import ScheduleOut # Takvim şeman olduğunu varsayıyorum

router = APIRouter(prefix="/teachers", tags=["Teachers"])

@router.get("/search", response_model=List[UserOut])
def search_teachers(name: str, db: Session = Depends(get_db)):
    """
    İsim veya soyisim ile hoca araması yapar.
    Örn: /teachers/search?name=Yılmaz
    """
    # Veritabanında sadece hocaları filtrele ve full_name içinde aranan kelimeyi bul
    teachers = db.query(User).filter(
        User.role == RoleEnum.FACULTY,  # Sadece hocaları getir
        User.full_name.ilike(f"%{name}%")  # %name% ile kısmi ve harf duyarsız arama
    ).all()
    
    if not teachers:
        raise HTTPException(status_code=404, detail="Bu isimde bir hoca bulunamadı.")
        
    return teachers