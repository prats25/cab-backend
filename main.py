import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()  # .env file se DATABASE_URL padho
DATABASE_URL = os.environ["DATABASE_URL"]

app = FastAPI()

# React page (dusri website) ko is API se data lene ki permission
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Naya fare kaisa dikhna chahiye (validation)
class Fare(BaseModel):
    route: str
    time_slot: str
    app: str
    vehicle: str
    price: int = Field(gt=0)  # price 0 se zyada hona chahiye


@app.get("/fares")
def get_fares():
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        return conn.execute(
            "SELECT id, route, time_slot, app, vehicle, price FROM fares ORDER BY id"
        ).fetchall()


@app.post("/fares", status_code=201)
def add_fare(fare: Fare):
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        return conn.execute(
            """INSERT INTO fares (route, time_slot, app, vehicle, price)
               VALUES (%s, %s, %s, %s, %s)
               RETURNING id, route, time_slot, app, vehicle, price""",
            (fare.route, fare.time_slot, fare.app, fare.vehicle, fare.price),
        ).fetchone()