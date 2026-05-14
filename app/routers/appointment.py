from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timedelta
import uuid
import hashlib

from app.database import get_db
from app.models.appointment import Slot, Appointment
from app.models.user import User, RoleEnum
from app.dependencies import get_current_user
from app.core.email import send_email_async

from pydantic import BaseModel


router = APIRouter(prefix="/slots", tags=["Slots (Müsaitlikler)"])


def _same_user_id(a, b) -> bool:
    """UUID / str karışık sürücü veya ORM tipleri için güvenli kullanıcı eşlemesi."""
    if a is None or b is None:
        return False
    return str(a).replace("-", "").lower() == str(b).replace("-", "").lower()


# ==========================================
# SCHEMAS
# ==========================================

class SlotCreate(BaseModel):
    start_time: datetime
    end_time: datetime
    is_recurring: bool = False
    weeks: int = 14


class SlotUpdate(BaseModel):
    start_time: datetime
    end_time: datetime


class BookRequest(BaseModel):
    slot_id: int
    is_online: bool = True


class NoteUpdate(BaseModel):
    note: str
    role: str


# ==========================================
# SLOT OLUŞTUR (TEK + RECURRING)
# ==========================================

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_slot(
    slot_in: SlotCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role not in (RoleEnum.FACULTY, RoleEnum.ADMIN):
        raise HTTPException(status_code=403, detail="Yetkin yok.")

    if slot_in.end_time <= slot_in.start_time:
        raise HTTPException(status_code=400, detail="Zaman hatası.")

    iterations = slot_in.weeks if slot_in.is_recurring else 1

    created_slots = []

    for i in range(iterations):

        current_start = slot_in.start_time + timedelta(weeks=i)
        current_end = slot_in.end_time + timedelta(weeks=i)

        # çakışma kontrol
        overlap = db.query(Slot).filter(
            Slot.academic_id == current_user.id,
            Slot.start_time < current_end,
            Slot.end_time > current_start
        ).first()

        if overlap:
            if not slot_in.is_recurring:
                raise HTTPException(status_code=400, detail="Çakışma var.")
            continue

        new_slot = Slot(
            academic_id=current_user.id,
            start_time=current_start,
            end_time=current_end,
            is_booked=False
        )

        db.add(new_slot)
        created_slots.append(new_slot)

    if not created_slots:
        raise HTTPException(status_code=400, detail="Slot oluşturulamadı.")

    db.commit()

    return {
        "detail": f"{len(created_slots)} slot oluşturuldu"
    }


# ==========================================
# SLOT GÜNCELLE
# ==========================================

@router.put("/{slot_id}")
def update_slot(
    slot_id: int,
    slot_data: SlotUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    slot = db.query(Slot).filter(Slot.id == slot_id).first()

    if not slot:
        raise HTTPException(status_code=404)

    if not _same_user_id(slot.academic_id, current_user.id) and current_user.role != RoleEnum.ADMIN:
        raise HTTPException(status_code=403)

    if slot.is_booked:
        raise HTTPException(status_code=400)

    slot.start_time = slot_data.start_time
    slot.end_time = slot_data.end_time

    db.commit()
    db.refresh(slot)

    return slot


# ==========================================
# SLOT SİL
# ==========================================

@router.delete("/{slot_id}")
def delete_slot(
    slot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    slot = db.query(Slot).filter(Slot.id == slot_id).first()

    if not slot:
        raise HTTPException(status_code=404, detail="Slot bulunamadı.")

    if not _same_user_id(slot.academic_id, current_user.id) and current_user.role != RoleEnum.ADMIN:
        raise HTTPException(status_code=403, detail="Bu slotu silme yetkiniz yok.")

    if slot.is_booked:
        raise HTTPException(
            status_code=400,
            detail="Randevulu slot silinemez. Önce randevuyu iptal edin.",
        )

    # FK: appointments.slot_id — tutarsız veya eski veride kalmış satır silmeyi engelleyebilir
    for appt in db.query(Appointment).filter(Appointment.slot_id == slot.id).all():
        db.delete(appt)

    db.delete(slot)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Slot veritabanı kısıtı nedeniyle silinemedi. Sayfayı yenileyip tekrar deneyin.",
        )

    return {"detail": "Silindi"}


# ==========================================
# AVAILABLE SLOT
# ==========================================

@router.get("/available")
def get_available_slots(db: Session = Depends(get_db)):

    slots = db.query(Slot).filter(
        Slot.is_booked == False,
        Slot.start_time > datetime.now()
    ).all()

    return slots


# ==========================================
# SLOT BOOK
# ==========================================

@router.post("/book")
def book_slot(
    req: BookRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    slot = db.query(Slot).filter(Slot.id == req.slot_id).first()

    if not slot or slot.is_booked:
        raise HTTPException(status_code=400)

    if slot.start_time < datetime.now():
        raise HTTPException(status_code=400)

    appointment = Appointment(
        student_id=current_user.id,
        slot_id=slot.id,
        is_online=req.is_online
    )

    slot.is_booked = True

    db.add(appointment)
    db.commit()

    faculty = db.query(User).filter(User.id == slot.academic_id).first()

    if faculty:
        background_tasks.add_task(
            send_email_async,
            "Yeni Randevu",
            faculty.email,
            f"{current_user.full_name} randevu aldı"
        )

    return {"detail": "Randevu oluşturuldu"}


# ==========================================
# MY SLOTS
# ==========================================

@router.get("/my-slots")
def my_slots(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    slots = db.query(Slot).filter(
        Slot.academic_id == current_user.id
    ).all()

    return slots


# ==========================================
# CANCEL
# ==========================================

@router.delete("/cancel/{slot_id}")
def cancel(slot_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):

    slot = db.query(Slot).filter(Slot.id == slot_id).first()
    appointment = db.query(Appointment).filter(Appointment.slot_id == slot_id).first()

    if not appointment:
        raise HTTPException(status_code=404)

    if not slot:
        raise HTTPException(status_code=404)

    if not (
        _same_user_id(current_user.id, slot.academic_id)
        or _same_user_id(current_user.id, appointment.student_id)
    ):
        raise HTTPException(status_code=403)

    slot.is_booked = False
    db.delete(appointment)

    db.commit()

    return {"detail": "İptal edildi"}