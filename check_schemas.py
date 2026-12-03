from app.schemas import ReadingCreate

reading = ReadingCreate(
    device_id=1,
    temperature=28.5,
    humidity=65.2
)

print("Schema validation successful!")
print(reading)