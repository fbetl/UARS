import os
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from dotenv import load_dotenv

# .env dosyasındaki gizli ayarlarımızı okuması için yüklüyoruz
load_dotenv()

# fastapi-mail kütüphanesine postacı ayarlarımızı tanıtıyoruz
conf = ConnectionConfig(
    MAIL_USERNAME = os.getenv("MAIL_USERNAME"),
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD"),
    MAIL_FROM = os.getenv("MAIL_FROM"),
    MAIL_PORT = int(os.getenv("MAIL_PORT", 587)),
    MAIL_SERVER = os.getenv("MAIL_SERVER"),
    MAIL_STARTTLS = os.getenv("MAIL_STARTTLS") == "True",
    MAIL_SSL_TLS = os.getenv("MAIL_SSL_TLS") == "True",
    USE_CREDENTIALS = True,
    VALIDATE_CERTS = True
)

# Arka planda mail gönderecek asıl fonksiyonumuz
async def send_email_async(subject: str, email_to: str, body: str):
    message = MessageSchema(
        subject=subject,
        recipients=[email_to], # Kime gideceği
        body=body,             # Mailin içeriği (HTML veya düz metin)
        subtype=MessageType.html # Şık görünmesi için HTML formatı kullanıyoruz
    )
    
    fm = FastMail(conf)
    await fm.send_message(message)