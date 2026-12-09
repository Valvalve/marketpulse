import os
import dotenv
import time
import psycopg
from database.connection import connect_to_database
from database.query import count
from ingestion.historical import historical_backfill
from ingestion.incremental import incremental_updates
from utils.colors import Color
from config.stocks import stocks
from alpaca.data.historical.stock import StockHistoricalDataClient

#Loading the environment variables from the .env file and checking if .env was found
if not dotenv.load_dotenv(".env"):
    raise FileNotFoundError("Could not load .env file.")

#Getting API credentials from the environment variables
API_CREDENTIALS = ["API_ENDPOINT", "API_KEY", "API_SECRET"]

###POTENTIAL BUG WITH THIS CHECK.
#Checking if API keys are set
for credential in API_CREDENTIALS:
    if not os.environ.get(credential):
        raise ValueError(f"Missing {credential} in environment variables. Check your .env file.")
    print(f"{Color.BLUE}{credential} found in environment variables.{Color.RESET}")

try:
    #This one we actually configure as its only used once
    client = StockHistoricalDataClient(api_key=os.environ.get(API_CREDENTIALS[1]), 
                                    secret_key=os.environ.get(API_CREDENTIALS[2])
                                    )
except Exception as error:
    print(f"{Color.RED}Failed to initialise Alpaca client: {error}{Color.RESET}")
    raise

#Initialising conn.
conn = None
try:
    conn = connect_to_database() #connects to sql database client, used in historical_backfill and incremental_updates functions
except psycopg.Error as error:
    print(f"{Color.RED}Failed to connect to PostgreSQL: {error}{Color.RESET}")
    raise

#Choose to backfill historical or continous incremental updates.
RUN_MODE = "incremental"

try:
    if RUN_MODE == "historical":
        historical_backfill(conn, client, stocks, "2026/01/01", "2026/12/09", 10000)
        hist_count = count(conn, "stock_bars")
        print(f"{Color.YELLOW}Record count:{hist_count}{Color.RESET}")
    elif RUN_MODE == "incremental":
        #every 10 min update the sql database with new records from alpaca.
        while True:
            #Logic to compare previous record count with new one to display message.
            old_count = count(conn, "stock_bars")
            incremental_updates(conn, client, stocks, 100)
            new_count = count(conn, "stock_bars")
            if old_count == new_count:
                print(f"{Color.RED}Database NOT updated! Record count:{new_count}{Color.RESET}")
            else:
                print(f"{Color.GREEN}Database updated! Record count:{new_count}{Color.RESET}")
            time.sleep(600) #sleep 10min
    else:
        raise ValueError(f"Invalid RUN_MODE: {RUN_MODE}") #Simple check if RUN_MODE was chosen correctly.

#If use does like ctrl+c or something that causes the program to stop running
except KeyboardInterrupt:
    print(f"{Color.YELLOW}MarketPulse ingestion stopped by user.{Color.RESET}")

#Catches any unexpected errors not caught by anything else.
except Exception as error:
    print(f"{Color.RED}MarketPulse ingestion failed: {error}{Color.RESET}")
    raise

#Close the connection to sql and this program.
finally:
    if conn is not None and not conn.closed:
        conn.close()



