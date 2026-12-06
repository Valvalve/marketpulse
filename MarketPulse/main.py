import os
import dotenv
import time
from database.connection import connect_to_database
from database.query import count
from ingestion.historical import historical_backfill
from ingestion.incremental import incremental_updates
from utils.colors import Color
from config.stocks import stocks
from alpaca.data.historical.stock import StockHistoricalDataClient

#Loading the environment variables from the .env file
dotenv.load_dotenv(".env")

#Getting API credentials from the environment variables
API_CREDENTIALS = ["API_ENDPOINT", "API_KEY", "API_SECRET"]

###POTENTIAL BUG WITH THIS CHECK.
#Checking if API keys are set
for credential in API_CREDENTIALS:
    if os.environ.get(credential) is None:
        raise ValueError(f"Missing {credential} in environment variables. Please check your .env file.")
    else:
        print(f"{Color.BLUE}{credential} found in environment variables.{Color.RESET}")

#This one we actually configure as its only used once
client = StockHistoricalDataClient(api_key=os.environ.get(API_CREDENTIALS[1]), 
                                   secret_key=os.environ.get(API_CREDENTIALS[2])
                                   )
conn = connect_to_database() #connects to sql database client, used in historical_backfill and incremental_updates functions

#Choose to backfill historical or continous incremental updates.
RUN_MODE = "incremental"

if RUN_MODE == "historical":
    historical_backfill(conn, client, stocks, "2026/01/01", "2026/12/06", 10000)
elif RUN_MODE == "incremental":
    #every 10 min update the sql database with new records from alpaca.
    while True:
        #Logic to compare previous record count with new one to display message.
        old_count = count(conn, "stock_bars")
        incremental_updates(conn, client, stocks, 100)
        new_count = count(conn, "stock_bars")
        if old_count == new_count:
            print(f"{Color.RED} Database NOT updated! Record count:{new_count}{Color.RESET}")
        else:
            print(f"{Color.GREEN} Database updated! Record count:{new_count}{Color.RESET}")
        time.sleep(600) #sleep 10min




