from passlib.context import CryptContext

# passlib'i proje planına uygun olarak bcrypt algoritması ile yapılandırıyoruz
# (deprecated="auto" ayarı, eski/zayıf hash'leri otomatik güncellemeyi sağlar)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Kullanıcının login olurken girdiği düz şifre ile 
    veritabanındaki hash'lenmiş şifreyi karşılaştırır.
    """
    if not hashed_password or not isinstance(hashed_password, str):
        return False
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except (ValueError, TypeError):
        return False

def get_password_hash(password: str) -> str:
    """
    Kullanıcı kayıt olurken düz şifreyi alıp 
    veritabanına kaydedilecek güvenli hash'e çevirir.
    """
    return pwd_context.hash(password)