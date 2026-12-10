from datetime import time
from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.base import Base

if TYPE_CHECKING:
    from models.orders.order import Order

class OrderDeliveryHours(Base):
    __tablename__ = 'order_delivery_hours'

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    start_time: Mapped[time] = mapped_column()
    end_time: Mapped[time] = mapped_column()

    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="delivery_hours",
        passive_deletes=True
    )