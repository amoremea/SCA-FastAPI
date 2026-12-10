from fastapi import HTTPException
from sqlalchemy.orm import Session
from models.couriers.courier import Courier
from datetime import datetime as dt
from models.orders.order import Order
from models.orders.order_delivery_hours import OrderDeliveryHours
from models.orders.order_assignment import OrderAssignment

from datetime import datetime

def create_order(db: Session, order_data):  # Убрали аннотацию dict, так как получаем Pydantic модель
    try:
        # Доступ к атрибутам через точку (как в Pydantic моделях)
        weight = order_data.weight
        region = order_data.region

        # Проверка веса
        if weight <= 0:
            raise HTTPException(
                status_code=422,
                detail="Weight must be positive"
            )

        # Проверка региона
        if region <= 0:
            raise HTTPException(
                status_code=422,
                detail="Region must be positive integer"
            )

        # Обработка временных интервалов
        delivery_hours = []
        for interval in order_data.delivery_hours:
            try:
                if "-" not in interval:
                    raise ValueError("Invalid time interval format")

                start_str, end_str = interval.split("-")
                start_time = dt.strptime(start_str.strip(), "%H:%M").time()
                end_time = dt.strptime(end_str.strip(), "%H:%M").time()

                if start_time >= end_time:
                    raise ValueError("Start time must be before end time")

                delivery_hours.append(
                    OrderDeliveryHours(
                        start_time=start_time,
                        end_time=end_time
                    )
                )
            except ValueError as e:
                raise HTTPException(
                    status_code=422,
                    detail=f"Invalid time interval format: {interval}. Use 'HH:MM-HH:MM' and ensure start < end"
                )

        # Создание заказа
        order = Order(
            weight=weight,
            region=region,
            delivery_hours=delivery_hours
        )

        db.add(order)
        db.commit()
        db.refresh(order)
        return order

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create order: {str(e)}"
        )


def get_order(db: Session, order_id: int):
    return db.query(Order).filter(Order.id == order_id).first()


def get_all_orders(db: Session):
    return db.query(Order).all()


def delete_order(db: Session, order_id: int):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        return None
    db.delete(order)
    db.commit()
    return order


def update_order(
    db: Session,
    order_id: int,
    weight: float,
    region: int,
    delivery_hours: str,
    status: str = 'pending'  # параметр по умолчанию
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        return None

    order.weight = weight
    order.region = region
    order.status = status  # теперь status есть

    # Остальной код обработки delivery_hours остается без изменений
    order.delivery_hours.clear()

    for time_range in delivery_hours.split(","):
        time_range = time_range.strip()
        if "-" not in time_range:
            continue

        start, end = time_range.split("-")
        start = start.strip()
        end = end.strip()

        try:
            start_time = datetime.strptime(start, "%H:%M").time()
            end_time = datetime.strptime(end, "%H:%M").time()
        except ValueError:
            try:
                start_time = datetime.strptime(start, "%H:%M:%S").time()
                end_time = datetime.strptime(end, "%H:%M:%S").time()
            except ValueError as e:
                raise ValueError(f"Invalid time format: {time_range}") from e

        order.delivery_hours.append(OrderDeliveryHours(
            start_time=start_time,
            end_time=end_time
        ))

    if status == "completed":
        assignment = db.query(OrderAssignment).filter(
            OrderAssignment.order_id == order.id,
            OrderAssignment.courier_id == order.courier_id
        ).first()
        if assignment:
            assignment.complete_time = datetime.utcnow()
            update_courier_rating(db, order.courier_id)

    db.commit()
    return order

def update_courier_rating(db: Session, courier_id: int | None):
    assignments = db.query(OrderAssignment).filter(
        OrderAssignment.courier_id == courier_id,
        OrderAssignment.complete_time != None
    ).all()
    if not assignments:
        return

    scores = []
    for a in assignments:
        if a.complete_time and a.assign_time:
            duration = abs((a.complete_time - a.assign_time).total_seconds()) / 60
            score = 1000 / (duration + 1)
            scores.append(score)
    avg_rating = sum(scores) / len(scores) if scores else 0

    courier = db.query(Courier).filter(Courier.id == courier_id).first()
    if courier:
        courier.rating = round(avg_rating, 2)
        db.commit()

def get_courier_order_count(db: Session, courier_id: int) -> int:
    return db.query(OrderAssignment).filter(OrderAssignment.courier_id == courier_id).count()