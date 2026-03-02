from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

# ---------------- DATABASE SETUP ----------------

DATABASE_URL = "sqlite:///./telemetry.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# ---------------- TABLE MODEL ----------------

class TelemetryDB(Base):
    __tablename__ = "telemetry"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(String)
    speed = Column(Float)
    temperature = Column(Float)
    battery = Column(Float)

# Create table
Base.metadata.create_all(bind=engine)

# ---------------- API DATA MODEL ----------------

class Telemetry(BaseModel):
    vehicle_id: str
    speed: float
    temperature: float
    battery: float

# ---------------- FASTAPI APP ----------------

app = FastAPI()

# ---------------- POST ROUTE ----------------

@app.post("/telemetry")
def receive_data(data: Telemetry):
    db = SessionLocal()

    alerts = []

    if data.temperature > 100:
        alerts.append("Engine Overheating")

    if data.battery < 20:
        alerts.append("Low Battery")

    alert_text = ", ".join(alerts) if alerts else "No Alert"

    db_data = TelemetryDB(
        vehicle_id=data.vehicle_id,
        speed=data.speed,
        temperature=data.temperature,
        battery=data.battery
    )

    db.add(db_data)
    db.commit()
    db.close()

    return {
        "status": "Stored successfully",
        "alerts": alert_text
    }

# ---------------- GET ALL DATA ----------------

@app.get("/telemetry")
def get_data():
    db = SessionLocal()
    records = db.query(TelemetryDB).all()
    db.close()
    return records

# ---------------- GET BY VEHICLE ID ----------------

@app.get("/telemetry/{vehicle_id}")
def get_vehicle_data(vehicle_id: str):
    db = SessionLocal()
    records = db.query(TelemetryDB).filter(
        TelemetryDB.vehicle_id == vehicle_id
    ).all()
    db.close()
    return records

# ---------------- GET LATEST RECORD ----------------

@app.get("/telemetry/{vehicle_id}/latest")
def get_latest(vehicle_id: str):
    db = SessionLocal()
    record = db.query(TelemetryDB).filter(
        TelemetryDB.vehicle_id == vehicle_id
    ).order_by(TelemetryDB.id.desc()).first()
    db.close()
    return record

# ---------------- AVERAGE SPEED ----------------

@app.get("/telemetry/{vehicle_id}/average-speed")
def average_speed(vehicle_id: str):
    db = SessionLocal()
    records = db.query(TelemetryDB).filter(
        TelemetryDB.vehicle_id == vehicle_id
    ).all()

    if not records:
        db.close()
        return {"message": "No data found"}

    avg_speed = sum(r.speed for r in records) / len(records)
    db.close()

    return {
        "vehicle_id": vehicle_id,
        "average_speed": avg_speed
    }

# ---------------- BATTERY TREND ----------------

@app.get("/telemetry/{vehicle_id}/battery-trend")
def battery_trend(vehicle_id: str):
    db = SessionLocal()
    records = db.query(TelemetryDB).filter(
        TelemetryDB.vehicle_id == vehicle_id
    ).all()

    if not records:
        db.close()
        return {"message": "No data found"}

    avg_battery = sum(r.battery for r in records) / len(records)
    db.close()

    return {
        "vehicle_id": vehicle_id,
        "average_battery_level": avg_battery
    }