import psycopg
import os

#This connects to the postgre database via the credentials stored in the .env

def connect_to_database():
    conn = psycopg.connect(
        host=os.environ.get("DB_HOST"),
        port=os.environ.get("DB_PORT"),
        dbname=os.environ.get("DB_NAME"),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD")
        )
    print("Connected to PostgreSQL successfully!")
    return conn