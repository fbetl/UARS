from datetime import datetime, timedelta, timezone
from jose import jwt

# Normalde bu değerleri güvenlik gereği .env dosyasından (config.py üzerinden) okuruz.
# İlerleyen aşamalarda config entegrasyonu yapana kadar şimdilik burada tanımlıyoruz.
SECRET_KEY = "uars-super-gizli-anahtar-kelimesi"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7

def create_access_token(data: dict) -> str:
    """
    Kullanıcının her API isteğinde kimliğini doğrulamak için kullanacağı
    kısa ömürlü (15 dk) JWT üretir. İçine user_id (sub) ve role eklenir.
    """
    to_encode = data.copy()
    
    # Şu anki UTC zamanına 15 dakika ekliyoruz
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    # Şifreleyip token'ı oluşturuyoruz
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict) -> str:
    """
    Access token süresi dolduğunda, kullanıcıyı tekrar logine zorlamadan
    yeni token almasını sağlayan uzun ömürlü (7 gün) JWT üretir.
    """
    to_encode = data.copy()
    
    # Şu anki UTC zamanına 7 gün ekliyoruz
    expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt