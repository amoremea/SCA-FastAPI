from typing import List, TYPE_CHECKING
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.base import Base

if TYPE_CHECKING:
    from models.orders.order import Order
    from models.orders.order_assignment import OrderAssignment
    from models.couriers.courier_working_hours import CourierWorkingHours
    from models.couriers.courier_region import CourierRegion

class Courier(Base):
    __tablename__ = 'couriers'

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String(10))
    earnings: Mapped[int] = mapped_column(default=0)
    rating: Mapped[float] = mapped_column(default=0.0)

    regions: Mapped[List["CourierRegion"]] = relationship(
        "CourierRegion",
        back_populates="courier",
        cascade="all, delete-orphan"
    )

    working_hours: Mapped[List["CourierWorkingHours"]] = relationship(
        "CourierWorkingHours",
        back_populates="courier",
        cascade="all, delete-orphan"
    )

    orders: Mapped[List["Order"]] = relationship(
        "Order",
        back_populates="courier",
        cascade="all, delete-orphan"
    )

    assignments: Mapped[List["OrderAssignment"]] = relationship(
        "OrderAssignment",
        back_populates="courier",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"Courier(id={self.id}, type={self.type})"