from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Slot(Base):
    __tablename__ = "slots"

    id = Column(Integer, primary_key=True, index=True)

    academic_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)

    is_booked = Column(Boolean, default=False)

    # ilişkiler
    academic = relationship("User", foreign_keys=[academic_id])
    appointment = relationship("Appointment", back_populates="slot", uselist=False)


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    slot_id = Column(
        Integer,
        ForeignKey("slots.id"),
        nullable=False,
        unique=True
    )

    status = Column(String, default="active")

    created_at = Column(DateTime, default=datetime.utcnow)

    # 🔥 DOĞRU YER: appointment'a ait
    is_recurring = Column(Boolean, default=False)

    recurring_group_id = Column(UUID(as_uuid=True), nullable=True)

    is_online = Column(Boolean, default=True)

    faculty_private_note = Column(String, nullable=True)
    student_private_note = Column(String, nullable=True)

    # ilişkiler
    student = relationship("User", foreign_keys=[student_id])
    slot = relationship("Slot", back_populates="appointment")