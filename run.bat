@echo off
echo Docker proje baslatiliyor...

REM Docker compose'u arka planda baslat
start "" /B docker compose up --build

echo Sunucu hazir olana kadar bekleniyor...

REM Basit bekleme (5 saniye yerine daha mantikli 10-15 sn önerilir)
timeout /t 10 /nobreak > nul

echo Tarayici aciliyor...
start "" http://localhost:8000

pause