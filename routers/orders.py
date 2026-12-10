from fastapi import APIRouter, Depends, HTTPException, Form
from datetime import datetime as dt

from sqlalchemy.orm import Session
from CRUD.courier import get_courier

from models.orders.order_assignment import OrderAssignment
from CRUD.order import update_order, create_order, get_order, get_all_orders, delete_order

from schemas.schemas import OrderCreate, OrderResponse
from typing import List

from db_session import get_db

from fastapi.templating import Jinja2Templates
from fastapi import Body

templates = Jinja2Templates(directory="templates")

router = APIRouter()

WEIGHT_LIMITS = {
    "foot": 10,
    "bike": 15,
    "car": 50
}

@router.post("/", response_model=OrderResponse)
def add_order(order_data: OrderCreate, db: Session = Depends(get_db)):
    return create_order(db, order_data)

@router.get("/{order_id}", response_model=OrderResponse)
def read_order(order_id: int, db: Session = Depends(get_db)):
    order = get_order(db, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.get("/", response_model=List[OrderResponse])
def list_orders(db: Session = Depends(get_db)):
    return get_all_orders(db)

@router.put("/{order_id}", response_model=OrderResponse)
def edit_order(
    order_id: int,
    order_data: dict = Body(...),  # принимаем весь объект как словарь
    db: Session = Depends(get_db)
):
    order = update_order(
        db=db,
        order_id=order_id,
        weight=order_data.get("weight"),
        region=order_data.get("region"),
        delivery_hours=order_data.get("delivery_hours"),
        status=order_data.get("status", "pending")  # значение по умолчанию
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.delete("/{order_id}", response_model=OrderResponse)
def remove_order(order_id: int, db: Session = Depends(get_db)):
    order = delete_order(db, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.post("/assign")
def assign_order(
        data: dict = Body(...),  # Принимаем JSON данные
        db: Session = Depends(get_db)
):
    # Извлекаем параметры из JSON
    courier_id = data.get('courier_id')
    order_id = data.get('order_id')

    # Проверяем типы данных
    if not isinstance(courier_id, int) or not isinstance(order_id, int):
        raise HTTPException(status_code=422, detail="Invalid data types")

    # Остальной код остается без изменений
    order = get_order(db, order_id)
    courier = get_courier(db, courier_id)

    if not order or not courier:
        raise HTTPException(status_code=404, detail="Courier or order not found")

    if order.status != "pending":
        raise HTTPException(status_code=400, detail="Order already assigned")

    if order.weight > WEIGHT_LIMITS.get(courier.type, 0):
        raise HTTPException(
            status_code=400,
            detail=f"Order weight exceeds courier limit ({WEIGHT_LIMITS[courier.type]} kg)"
        )

    if order.region not in [r.region for r in courier.regions]:
        raise HTTPException(status_code=400, detail="Courier doesn't work in this region")

    order.status = "assigned"
    order.courier_id = courier.id
    order.assign_time = dt.now()

    assignment = OrderAssignment(
        order_id=order.id,
        courier_id=courier.id,
        assign_time=order.assign_time
    )

    db.add(assignment)
    db.commit()

    return {"message": "Order assigned successfully"}

def get_courier_order_count(db: Session, courier_id: int) -> int:
    return db.query(OrderAssignment).filter(OrderAssignment.courier_id == courier_id).count()