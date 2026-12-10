from datetime import time
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.base import Base

class CourierWorkingHours(Base):
    __tablename__ = 'courier_working_hours'

    id: Mapped[int] = mapped_column(primary_key=True)
    courier_id: Mapped[int] = mapped_column(ForeignKey("couriers.id", ondelete="CASCADE"))
    start_time: Mapped[time] = mapped_column()
    end_time: Mapped[time] = mapped_column()

    courier: Mapped["Courier"] = relationship(
        "Courier",
        back_populates="working_hours",
        passive_deletes=True
    )