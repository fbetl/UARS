from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime

# --- SLOT (MÜSAİTLİK) ŞEMALARI ---

# Akademisyenin yeni bir müsaitlik eklerken göndereceği veri
class SlotCreate(BaseModel):
    start_time: datetime
    end_time: datetime

# Sistemin dışarıya (örneğin Swagger'a veya frontend'e) döneceği slot verisi
class SlotOut(BaseModel):
    id: int
    academic_id: UUID
    start_time: datetime
    end_time: datetime
    is_booked: bool

    class Config:
        from_attributes = True

# --- APPOINTMENT (RANDEVU) ŞEMALARI ---

# Öğrencinin randevu alırken göndereceği veri (Sadece hangi slot'u istediğini belirtecek)
class AppointmentCreate(BaseModel):
    slot_id: int
    is_online: bool = True

# Sistemin dışarıya döneceği randevu verisi
class AppointmentOut(BaseModel):
    id: int
    student_id: UUID
    slot_id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

