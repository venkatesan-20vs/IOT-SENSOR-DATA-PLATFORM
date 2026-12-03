import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT DATABASE(), CURRENT_USER()")
        )

        database_name, user_name = result.fetchone()

        print("Database connection successful!")
        print("Database:", database_name)
        print("Connected user:", user_name)

except Exception as error:
    print("Database connection failed!")
    print(error)