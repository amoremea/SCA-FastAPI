from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.couriers.courier import Courier

class CourierRegion(Base):
    __tablename__ = 'courier_regions'
    courier_id: Mapped[int] = mapped_column(ForeignKey("couriers.id"), primary_key=True)
    region: Mapped[int] = mapped_column(primary_key=True)

    courier: Mapped["Courier"] = relationship("Courier", back_populates="regions")