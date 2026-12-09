import math
import psycopg
from datetime import datetime
from utils.colors import Color
from alpaca.data.timeframe import TimeFrame
from alpaca.data.enums import DataFeed
from transformation.transform import transform_for_sql
from database.inserting import insert_batch

#Function to backfill any missing stock data from a start and end date in minutes timescale
def historical_backfill(database_connection, alpaca_client, ticker_list, start_date, end_date, batch_size: int):

    #Checking for invalid batch sizes inputted by user.
    if batch_size <= 0:
        raise ValueError("Batch size must be greater than zero.")

    #Error error checking for input date range and format
    try:
        start_date = datetime.strptime(start_date, "%Y/%m/%d")
        end_date = datetime.strptime(end_date, "%Y/%m/%d")

    except ValueError as error:
        print(f"{Color.RED}Invalid date format. Use YYYY/MM/DD: {error}{Color.RESET}")
        raise

    if start_date > end_date:
        raise ValueError("Start date cannot be later than end date.")

    #Parameters used for alpaca client
    parameters = {
    "symbol_or_symbols": ticker_list,
    "start": start_date,
    "end": end_date,
    "timeframe": TimeFrame.Minute,
    "feed": DataFeed.IEX
    }

    records = transform_for_sql(alpaca_client, parameters) #transforms for ready to use insert_batch()
    #error echecking if no records are returned by alpaca call.
    if not records: 
        print(f"{Color.RED}No records returned by Alpaca for the requested date range.{Color.RESET}")

    try:
        with database_connection.cursor() as cursor:
        
                #Do as many times as there records div batch_size
                for i in range(0, math.ceil(len(records)/batch_size)):
        
                    batch = records[batch_size*i:batch_size*(i+1)] #select current batch from the records

                    insert_batch(cursor, batch) #execute the code to insert the batch to sql database
        
                    print(f"Batch {i + 1} processed.")

                database_connection.commit()

    except psycopg.Error as error:
        database_connection.rollback()
        print(f"{Color.RED}Database insertion failed: {error}{Color.RESET}")
        raise

    print(f"{Color.GREEN}Historical backfill committed successfully.{Color.RESET}")

    #Maybe add a return for this function as well.






