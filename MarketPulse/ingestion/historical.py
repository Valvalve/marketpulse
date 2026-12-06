import math
from datetime import datetime
from utils.colors import Color
from alpaca.data.timeframe import TimeFrame
from alpaca.data.enums import DataFeed
from transformation.transform import transform_for_sql
from database.inserting import insert_batch

#Function to backfill any missing stock data from a start and end date in minutes timescale
def historical_backfill(database_connection, alpaca_client, ticker_list, start_date, end_date, batch_size: int):

    parameters = {
    "symbol_or_symbols": ticker_list,
    "start": datetime.strptime(start_date, "%Y/%m/%d"), #user will input somthing like yyyy/mm/dd
    "end": datetime.strptime(end_date, "%Y/%m/%d"),
    "timeframe": TimeFrame.Minute,
    "feed": DataFeed.IEX
    }

    records = transform_for_sql(alpaca_client, parameters) #transforms for ready to use insert_batch()

    with database_connection.cursor() as cursor:
    
            #Do as many times as there records div batch_size
            for i in range(0, math.ceil(len(records)/batch_size)):
    
                batch = records[batch_size*i:batch_size*(i+1)] #select current batch from the records

                insert_batch(cursor, batch) #execute the code to insert the batch to sql database
    
                print(f"Batch {i + 1} has been loaded.")

            database_connection.commit()

            print(f"{Color.GREEN}All batches has been loaded.{Color.RESET}")

    return f"{Color.GREEN}Historical backfill completed successfully!{Color.RESET}"





