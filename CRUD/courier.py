from fastapi import HTTPException
from sqlalchemy.orm import Session
from models.couriers.courier import Courier
from models.couriers.courier_working_hours import  CourierWorkingHours
from models.couriers.courier_region import CourierRegion
from datetime import datetime as dt

def create_courier(db: Session, courier_data):
    # Проверка обязательных полей
    if not hasattr(courier_data, 'courier_id'):
        raise ValueError("Missing required field: courier_id")

    courier_id = courier_data.courier_id

    # Проверка существования курьера
    if db.query(Courier).filter(Courier.id == courier_id).first():
        raise HTTPException(status_code=400, detail=f"Courier {courier_id} already exists")

    # Обработка working_hours с проверкой ошибок
    working_hours = []
    for wh in getattr(courier_data, 'working_hours', []):
        try:
            if "-" in wh:
                start, end = wh.split("-")
                working_hours.append(
                    CourierWorkingHours(
                        start_time=dt.strptime(start, "%H:%M").time(),
                        end_time=dt.strptime(end, "%H:%M").time()
                    )
                )
        except ValueError as e:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid time format in working_hours: {wh}. Use HH:MM-HH:MM"
            )

    # Создание объекта курьера
    courier = Courier(
        id=courier_id,
        type=getattr(courier_data, 'courier_type', None),
        earnings=getattr(courier_data, 'earnings', 0),
        regions=[CourierRegion(region=region) for region in getattr(courier_data, 'regions', [])],
        working_hours=working_hours
    )

    # Сохранение в БД
    db.add(courier)
    db.commit()
    db.refresh(courier)

    # Возвращаем созданный объект
    return courier

def update_courier(db: Session, courier_id: int, courier_type: str, regions: str, working_hours: str, earnings: int):

    courier = db.query(Courier).filter(Courier.id == courier_id).first()
    if not courier:
        return None

    courier.type = courier_type
    courier.earnings = earnings
    courier.regions.clear()
    courier.working_hours.clear()

    courier.regions = [CourierRegion(region=int(r.strip())) for r in regions.split(",")]
    courier.working_hours = [
        CourierWorkingHours(
            start_time=dt.strptime(t.split("-")[0].strip(), "%H:%M").time(),
            end_time=dt.strptime(t.split("-")[1].strip(), "%H:%M").time()
        )
        for t in working_hours.split(",")
    ]

    db.commit()
    return courier


def get_courier(db: Session, courier_id: int):
    return db.query(Courier).filter(Courier.id == courier_id).first()

def get_all_courier(db: Session):
    return db.query(Courier).all()