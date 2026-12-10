from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from db_session import get_db
from CRUD.courier import get_courier, update_courier, create_courier, get_all_courier
from CRUD.order import  get_courier_order_count
from schemas.schemas import CourierCreate, CourierResponse

router = APIRouter()

@router.post("/", response_model=CourierResponse)
def add_courier(courier_data: CourierCreate, db: Session = Depends(get_db)):
    return create_courier(db, courier_data)

@router.get("/", response_model=List[CourierResponse])
def read_all_couriers(db: Session = Depends(get_db)):
    return get_all_courier(db)

@router.get("/{courier_id}", response_model=CourierResponse)
def read_courier(courier_id: int, db: Session = Depends(get_db)):
    courier = get_courier(db, courier_id)
    if not courier:
        raise HTTPException(status_code=404, detail="Courier not found")
    return courier

@router.put("/{courier_id}", response_model=CourierResponse)
def edit_courier(
    courier_id: int,
    courier_type: str = Query(...),
    regions: str = Query(...),
    working_hours: str = Query(...),
    earnings: int = Query(0),
    db: Session = Depends(get_db)
):

    courier = update_courier(
        db,
        courier_id,
        courier_type,
        regions,
        working_hours,
        earnings
    )
    if not courier:
        raise HTTPException(status_code=404, detail="Courier not found")
    return courier

@router.delete("/{courier_id}", response_model=CourierResponse)
def remove_courier(courier_id: int, db: Session = Depends(get_db)):
    courier = get_courier(db, courier_id)
    if not courier:
        raise HTTPException(status_code=404, detail="Courier not found")
    db.delete(courier)
    db.commit()
    return courier

@router.get("/{courier_id}/orders/count")
def courier_orders_count(courier_id: int, db: Session = Depends(get_db)):
    count = get_courier_order_count(db, courier_id)
    return {"courier_id": courier_id, "orders_count": count}