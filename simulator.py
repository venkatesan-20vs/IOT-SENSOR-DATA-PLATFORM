import random
import time
import requests
import os

from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# API configuration
API_URL = "http://127.0.0.1:8000/readings"
DEVICE_ID = 1
API_KEY = os.getenv("DEVICE_API_KEY")

if not API_KEY:
    raise RuntimeError("DEVICE_API_KEY is missing from .env")

print("Virtual IoT Device Started...")
print("Sending sensor readings...\n")

while True:

    # Generate simulated sensor values
    temperature = round(random.uniform(20, 40), 2)
    humidity = round(random.uniform(40, 90), 2)

    # Prepare JSON data
    sensor_data = {
        "device_id": DEVICE_ID,
        "temperature": temperature,
        "humidity": humidity
    }

    try:
        # Send authenticated data to FastAPI
        response = requests.post(
            API_URL,
            json=sensor_data,
            headers={"X-Api-Key": API_KEY},
            timeout=5
        )

        if response.status_code == 201:
            print(
                f"Temperature: {temperature} °C | "
                f"Humidity: {humidity}% | "
                f"Data sent successfully"
            )
        else:
            print("Error:", response.status_code, response.text)

    except requests.RequestException as error:
        print("Connection error:", error)

    # Wait 5 seconds before the next reading
    time.sleep(5)
