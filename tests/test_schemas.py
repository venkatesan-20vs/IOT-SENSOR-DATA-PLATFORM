import pytest
from pydantic import ValidationError

from app.schemas import ReadingCreate


def test_valid_reading():

    reading = ReadingCreate(
        device_id=1,
        temperature=28.5,
        humidity=65.2
    )

    assert reading.device_id == 1
    assert reading.temperature == 28.5
    assert reading.humidity == 65.2


def test_invalid_device_id():

    with pytest.raises(ValidationError):
        ReadingCreate(
            device_id=0,
            temperature=28.5,
            humidity=65.2
        )


def test_invalid_humidity():

    with pytest.raises(ValidationError):
        ReadingCreate(
            device_id=1,
            temperature=28.5,
            humidity=120
        )

from app.schemas import DeviceCreate


def test_valid_device():

    device = DeviceCreate(
        device_name="ESP32_TEST",
        location="Madurai"
    )

    assert device.device_name == "ESP32_TEST"
    assert device.location == "Madurai"


def test_invalid_device_name():

    with pytest.raises(ValidationError):
        DeviceCreate(
            device_name="AB",
            location="Madurai"
        )


def test_invalid_location():

    with pytest.raises(ValidationError):
        DeviceCreate(
            device_name="ESP32_TEST",
            location="A"
        )