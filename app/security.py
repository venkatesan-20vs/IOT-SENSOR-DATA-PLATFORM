import os
import secrets

from dotenv import load_dotenv
from fastapi import Header, HTTPException, status

load_dotenv()

DEVICE_API_KEY = os.getenv("DEVICE_API_KEY")


def verify_api_key(x_api_key: str | None = Header(default=None)):

    if not DEVICE_API_KEY:
        raise RuntimeError("DEVICE_API_KEY is not configured")

    if x_api_key is None or not secrets.compare_digest(
        x_api_key, DEVICE_API_KEY
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )

    return x_api_key