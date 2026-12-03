from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import Device, Reading, Alert 
from app.schemas import DeviceCreate, DeviceResponse, ReadingCreate, ReadingResponse
from datetime import datetime
from app.security import verify_api_key
from fastapi.middleware.cors import CORSMiddleware

# Create FastAPI application
app = FastAPI(
    title="IoT Sensor Data Platform",
    description="A platform for collecting and monitoring simulated IoT sensor data",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Welcome endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to IoT Sensor Data Platform"
    }


# Register a new device
@app.post(
    "/devices",
    response_model=DeviceResponse,
    status_code=201
)
def register_device(
    device: DeviceCreate,
    db: Session = Depends(get_db)
):
    new_device = Device(
        device_name=device.device_name,
        location=device.location
    )

    db.add(new_device)
    db.commit()
    db.refresh(new_device)

    return new_device

# Retrieve all registered devices
@app.get(
    "/devices",
    response_model=list[DeviceResponse]
)
def get_devices(
    db: Session = Depends(get_db)
):
    devices = db.query(Device).all()

    return devices

# Receive and store sensor readings
@app.post("/readings", status_code=201)
def create_reading(
    reading: ReadingCreate,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):

    # Check whether the device exists
    device = db.query(Device).filter(
        Device.id == reading.device_id
    ).first()

    if device is None:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    # Create a new reading
    new_reading = Reading(
        device_id=reading.device_id,
        temperature=reading.temperature,
        humidity=reading.humidity
    )

    db.add(new_reading)

    # Insert the reading and obtain its generated ID
    db.flush()

    alert_generated = False

    # Check temperature threshold
    if reading.temperature > 35:

        new_alert = Alert(
            device_id=reading.device_id,
            reading_id=new_reading.id,
            message=f"High temperature detected: {reading.temperature} C"
        )

        db.add(new_alert)
        alert_generated = True

    # Save reading and alert together
    db.commit()

    return {
        "message": "Sensor reading stored successfully",
        "reading_id": new_reading.id,
        "device_id": new_reading.device_id,
        "temperature": new_reading.temperature,
        "humidity": new_reading.humidity,
        "alert_generated": alert_generated
    }

# Retrieve sensor readings with filters
@app.get(
    "/readings",
    response_model=list[ReadingResponse]
)
def get_readings(
    device_id: int = None,
    start_time: datetime = None,
    end_time: datetime = None,
    db: Session = Depends(get_db)
):
    query = db.query(Reading)

    # Filter by device ID
    if device_id is not None:

        device = db.query(Device).filter(
            Device.id == device_id
        ).first()

        if device is None:
            raise HTTPException(
                status_code=404,
                detail="Device not found"
            )

        query = query.filter(
            Reading.device_id == device_id
        )

    # Filter by starting time
    if start_time is not None:
        query = query.filter(
            Reading.recorded_at >= start_time
        )

    # Filter by ending time
    if end_time is not None:
        query = query.filter(
            Reading.recorded_at <= end_time
        )

    # Validate time range
    if start_time is not None and end_time is not None:
        if start_time > end_time:
            raise HTTPException(
                status_code=400,
                detail="Start time cannot be later than end time"
            )

    readings = query.order_by(
        Reading.recorded_at.desc()
    ).all()

    return readings

# Calculate sensor statistics
@app.get("/statistics")
def get_statistics(
    device_id: int,
    db: Session = Depends(get_db)
):

    # Check whether the device exists
    device = db.query(Device).filter(
        Device.id == device_id
    ).first()

    if device is None:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    # Calculate statistical values
    result = db.query(
        func.min(Reading.temperature),
        func.max(Reading.temperature),
        func.avg(Reading.temperature),
        func.min(Reading.humidity),
        func.max(Reading.humidity),
        func.avg(Reading.humidity),
        func.count(Reading.id)
    ).filter(
        Reading.device_id == device_id
    ).first()

    # Extract results
    (
        min_temp,
        max_temp,
        avg_temp,
        min_humidity,
        max_humidity,
        avg_humidity,
        total_readings
    ) = result

    return {
        "device_id": device_id,
        "device_name": device.device_name,
        "total_readings": total_readings,
        "temperature": {
            "minimum": min_temp,
            "maximum": max_temp,
            "average": round(avg_temp, 2) if avg_temp is not None else None
        },
        "humidity": {
            "minimum": min_humidity,
            "maximum": max_humidity,
            "average": round(avg_humidity, 2) if avg_humidity is not None else None
        }
    }

# Retrieve alerts with optional device filtering
@app.get("/alerts")
def get_alerts(
    device_id: int = None,
    db: Session = Depends(get_db)
):

    query = db.query(Alert)

    # Filter alerts by device ID
    if device_id is not None:

        device = db.query(Device).filter(
            Device.id == device_id
        ).first()

        if device is None:
            raise HTTPException(
                status_code=404,
                detail="Device not found"
            )

        query = query.filter(
            Alert.device_id == device_id
        )

    alerts = query.order_by(
        Alert.created_at.desc()
    ).all()

    return alerts

@app.get("/health")
def health_check(db: Session = Depends(get_db)):

    try:
        db.execute(func.now())

        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.utcnow()
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "unhealthy",
                "database": "disconnected"
            }
        )

@app.get("/readings/moving-average")
def get_moving_average(
    device_id: int,
    limit: int = 5,
    db: Session = Depends(get_db)
):

    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 100"
        )

    device = db.query(Device).filter(
        Device.id == device_id
    ).first()

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    readings = (
        db.query(Reading)
        .filter(Reading.device_id == device_id)
        .order_by(Reading.recorded_at.desc())
        .limit(limit)
        .all()
    )

    if not readings:
        raise HTTPException(
            status_code=404,
            detail="No readings found for this device"
        )

    average_temperature = sum(
        reading.temperature for reading in readings
    ) / len(readings)

    return {
        "device_id": device_id,
        "number_of_readings": len(readings),
        "average_temperature": round(average_temperature, 2)
    }

@app.get("/readings/top-k")
def get_top_k_readings(
    device_id: int,
    k: int = 5,
    db: Session = Depends(get_db)
):

    if k < 1 or k > 100:
        raise HTTPException(
            status_code=400,
            detail="K must be between 1 and 100"
        )

    device = db.query(Device).filter(
        Device.id == device_id
    ).first()

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    readings = (
        db.query(Reading)
        .filter(Reading.device_id == device_id)
        .order_by(Reading.temperature.desc())
        .limit(k)
        .all()
    )

    return {
        "device_id": device_id,
        "top_k": k,
        "readings": [
            {
                "temperature": reading.temperature,
                "humidity": reading.humidity,
                "recorded_at": reading.recorded_at
            }
            for reading in readings
        ]
    }