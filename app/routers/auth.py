from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserOut
from app.core.security import get_password_hash, verify_password
from app.core.jwt import create_access_token, create_refresh_token
from app.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])

# 1. KAYIT OLMA (REGISTER)
@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)):
    # Bu email ile daha önce kayıt olunmuş mu kontrol et
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Bu email adresi zaten sisteme kayıtlı.")
    
    # Şifreyi hash'le ve veritabanına kaydet
    hashed_password = get_password_hash(user.password)
    
    # GÜNCELLENEN KISIM BURASI
    new_user = User(
        email=user.email,
        password_hash=hashed_password,
        full_name=user.full_name,
        role=user.role,
        university_name=user.university_name,  # Yeni alan
        department=user.department             # Yeni alan
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user

# 2. GİRİŞ YAPMA (LOGIN)
@router.post("/login")
def login(
    response: Response, 
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
    # Kullanıcıyı email (username) ile bul — boşluk ve büyük/küçük harf farkını yok say
    email_key = (form_data.username or "").strip()
    if not email_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-posta ve şifre gerekli",
            headers={"WWW-Authenticate": "Bearer"},
        )
    db_user = (
        db.query(User)
        .filter(func.lower(User.email) == func.lower(email_key))
        .first()
    )

    # Kullanıcı yoksa veya şifre eşleşmiyorsa güvenlik gereği aynı hatayı ver
    if not db_user or not verify_password(form_data.password, db_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Hatalı email veya şifre",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    # Access ve Refresh Token'ları üret 
    access_token = create_access_token(
        data={"sub": str(db_user.id), "role": db_user.role.value}
    )
    refresh_token = create_refresh_token(
        data={"sub": str(db_user.id)}
    )
    
    # Refresh token'ı HTTP-Only Cookie olarak ayarla
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        max_age=7 * 24 * 60 * 60,  # 7 gün
        samesite="lax",
        secure=False 
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

# 3. KULLANICI PROFİLİ (ME)
@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    """
    Sisteme giriş yapmış kullanıcının kendi bilgilerini görmesini sağlar.
    """
    return current_user

# 4. ÇIKIŞ YAPMA (LOGOUT)
@router.post("/logout")
def logout(response: Response):
    """
    Çerezlerdeki refresh_token'ı silerek çıkış işlemini yapar.
    """
    response.delete_cookie("refresh_token")
    return {"msg": "Başarıyla çıkış yapıldı"}