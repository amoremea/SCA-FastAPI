from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from models.base import Base

from db_session import init_db
from db_session import engine
from db_session import get_db

from routers import couriers, orders

Base.metadata.create_all(bind=engine)
init_db()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

get_db()

app.include_router(couriers.router, prefix="/couriers", tags=["couriers"])
app.include_router(orders.router, prefix="/orders", tags=["orders"])