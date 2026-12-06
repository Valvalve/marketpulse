import psycopg
import os
from utils.colors import Color

#This connects to the postgre database via the credentials stored in the .env
def connect_to_database():
    try:
        conn = psycopg.connect(
            host=os.environ.get("DB_HOST"),
            port=os.environ.get("DB_PORT"),
            dbname=os.environ.get("DB_NAME"),
            user=os.environ.get("DB_USER"),
            password=os.environ.get("DB_PASSWORD")
            )
        print("Connected to PostgreSQL successfully!")

    #Error checking if credentials match or theres a timeout
    except psycopg.OperationalError as error:
        print(f"{Color.RED}Database connection failed: {error}{Color.RESET}")
        raise

    return conn