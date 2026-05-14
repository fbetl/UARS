from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.core.jwt import SECRET_KEY, ALGORITHM

# Swagger UI'da "Authorize" butonu çıkmasını ve login endpoint'ini işaret etmesini sağlar
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """
    İstekteki JWT token'ı çözer, içindeki user_id'yi (sub) alır
    ve veritabanından kullanıcıyı bulup döndürür.
    Token geçersizse veya kullanıcı yoksa 401 hatası fırlatır.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Kimlik doğrulanamadı veya token geçersiz",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Token'ı çözüyoruz
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        try:
            user_uuid = UUID(str(user_id))
        except (TypeError, ValueError):
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    # Kullanıcıyı DB'den sorguluyoruz (sub her zaman UUID string olmalı)
    user = db.query(User).filter(User.id == user_uuid).first()
    if user is None:
        raise credentials_exception
        
    return user

def require_role(allowed_roles: list[str]):
    """
    Rol bazlı erişim kontrolü (RBAC) yapar.
    Örnek kullanım: @app.get("/admin", dependencies=[Depends(require_role(["admin"]))])
    """
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bu işlemi yapmak için yeterli yetkiniz bulunmuyor"
            )
        return current_user
    return role_checker