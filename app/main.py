from fastapi import FastAPI
from app.routers import auth  # Yazdığımız auth dosyasını içeri aktarıyoruz
from app.routers import appointment
from fastapi.staticfiles import StaticFiles
from app.routers import teachers



app = FastAPI(
    title="UARS API",
    version="1.0.0",
    description="Üniversite Akıllı Randevu Sistemi"
)

# Auth router'ını uygulamaya dahil ediyoruz
app.include_router(auth.router)
app.include_router(appointment.router) # 2. YENİ EKLENEN
app.include_router(teachers.router)

#@app.get("/")
#def read_root():
 #   return {"status": "ok", "version": "1.0.0", "message": "UARS API"}

@app.get("/health")
def health_check():
    return {"status": "ok", "db_connection": "pending", "uptime": "ok"}

# Statik dosyaları (HTML, CSS, JS) sunmak için
app.mount("/", StaticFiles(directory="app/static", html=True), name="static")