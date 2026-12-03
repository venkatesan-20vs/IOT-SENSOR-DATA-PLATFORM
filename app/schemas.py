from datetime import datetime
from pydantic import BaseModel, Field


# Schema for registering a new device
class DeviceCreate(BaseModel):
    device_name: str = Field(
        min_length=3,
        max_length=100
    )

    location: str = Field(
        min_length=2,
        max_length=100
    )


# Schema for receiving sensor readings
class ReadingCreate(BaseModel):
    device_id: int = Field(gt=0)

    temperature: float = Field(
        ge=-50,
        le=150
    )

    humidity: float = Field(
        ge=0,
        le=100
    )


# Schema for returning device information
class DeviceResponse(BaseModel):
    id: int
    device_name: str
    location: str
    created_at: datetime

    model_config = {
        "from_attributes": True
    }

class ReadingResponse(BaseModel):
    id: int
    device_id: int
    temperature: float
    humidity: float
    recorded_at: datetime

    model_config = {
        "from_attributes": True
    }