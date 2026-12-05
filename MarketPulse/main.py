import os
import dotenv
import psycopg
import math
from datetime import datetime

class Color:
    RED = '\033[31m'
    GREEN = '\033[32m'
    BLUE = '\033[34m'
    RESET = '\033[0m'

#importing alpaca classes
from alpaca.data.historical.stock import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.data.enums import DataFeed

#importing local classes
from config.stocks import stocks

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

#Instanciating Alpaca Classes

#This one we actually configure as its only used once
client = StockHistoricalDataClient(api_key=os.environ.get(API_CREDENTIALS[1]), 
                                   secret_key=os.environ.get(API_CREDENTIALS[2])
                                   )

#The stock ticker list to pull data for
ticker_list = stocks
#Parameters to feed into the stock_request
parameters = {
    "symbol_or_symbols": ticker_list,
    "start": datetime(2026, 1, 1),
    "end": datetime(2026, 11, 21),
    "timeframe": TimeFrame.Minute,
    "feed": DataFeed.IEX
}

#This one we dont configure as this will be used multiple times with different stocks (parameters)
stock_request = StockBarsRequest(**parameters) #The '**' unpacks the dictionary into keyword arguments as expected.

#Retrieving the actual data
stock_data = client.get_stock_bars(stock_request)
print(stock_data.df.head()) #display first 5 rows
print(stock_data.df.shape) #table size so x by y.
print(stock_data.df.groupby("symbol").size()) #group the data according to stock ticker.

#resetting index levels into ordinary columns.
print("\nResetted index of stock data df")
df = stock_data.df.reset_index()
print(df.head())
print(df.columns)

#store as a list, iterate through each tuple exclude the Pandas index and produce ordinary python tuples.
print("\nRecords list")
records = list(df.itertuples(index=False, name=None)) 
print(records[0])
print(len(records))


#PostGre SQL connection code:
#Grab connection credentials from .env to connect to database and print succesess message.
# PostgreSQL connection and data insertion
with psycopg.connect(
    host=os.environ.get("DB_HOST"),
    port=os.environ.get("DB_PORT"),
    dbname=os.environ.get("DB_NAME"),
    user=os.environ.get("DB_USER"),
    password=os.environ.get("DB_PASSWORD")
) as conn:

    print("Connected to PostgreSQL successfully!")

    #Open a cursor (point towards) to perform database operations
    with conn.cursor() as cursor:

        #Do as many times as there records div 10000 so about 40 times.
        for i in range(0,math.ceil(len(records)/10000)):

            batch = records[10000*i:10000*(i+1)] #select current batch

            #Inserting the first record into stock_bars
            cursor.executemany(
                """--sql
                INSERT INTO stock_bars (
                    symbol, timestamp, open, high, low,
                    close, volume, trade_count, vwap
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (symbol, timestamp) DO NOTHING
                """,
                batch #run batch of records

            )
            print(f"Batch {i + 1} has been loaded.")
        print(f"{Color.GREEN}All batches has been loaded.{Color.RESET}")





