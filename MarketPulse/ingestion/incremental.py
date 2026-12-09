import math
import psycopg
from utils.colors import Color
from datetime import datetime, timezone
from alpaca.data.timeframe import TimeFrame
from alpaca.data.enums import DataFeed
from transformation.transform import transform_for_sql
from database.inserting import insert_batch

#Function to run every few miniutes filling any missing stock data from the last oldest timestamp from the stocklist
def incremental_updates(database_connection, alpaca_client, ticker_list, batch_size):

    #Checking for invalid batch sizes inputted by user.
    if batch_size <= 0:
        raise ValueError("Batch size must be greater than zero.")
    #Due to execution order of this function, the try-exception handling is kind of lengthy and not the best.
    try:
        with database_connection.cursor() as cursor:
                #Select the newest timestamps for each stock
                cursor.execute(
                        """--sql
                        SELECT
                            symbol,
                            MAX(timestamp) AS latest_timestamp
                        FROM stock_bars
                        GROUP BY symbol;
                        """
                    )   
                #extract the results from the above code
                temp_extract = cursor.fetchall()
                #grab the oldest timestamp out the the results to be used in parameters dictionary
                if not temp_extract:
                    print(f"{Color.RED}Database is empty!{Color.RESET}")
                    return f"{Color.RED}Database is empty. Cannot perform incremental update.{Color.RESET}"

                oldest_latest_time = min(
                    row[1] for row in temp_extract
                )

                #Uses the oldest timestamp from above and current time in utc
                parameters = {
                    "symbol_or_symbols": ticker_list,
                    "start": oldest_latest_time, #user will input somthing like "yyyy/mm/dd"
                    "end": datetime.now(timezone.utc),
                    "timeframe": TimeFrame.Minute,
                    "feed": DataFeed.IEX
                }

                records = transform_for_sql(alpaca_client, parameters) #transforms for ready to use insert_batch()
                #error echecking if no records are returned by alpaca call.
                if not records: 
                    print(f"{Color.RED}No records returned by Alpaca for the requested date range.{Color.RESET}")
        
                #Do as many times as there records div batch_size
                for i in range(0,math.ceil(len(records)/batch_size)):
        
                    batch = records[batch_size*i:batch_size*(i+1)] #select current batch from the records
        
                    insert_batch(cursor, batch) #execute the code to insert the batch to sql database

                    print(f"Batch {i + 1} processed.")

                database_connection.commit()
    except psycopg.Error as error:
        database_connection.rollback()
        print(f"{Color.RED}Database operation failed: {error}{Color.RESET}")
        raise
            
    print(f"{Color.GREEN}All batches has been loaded.{Color.RESET}")

    return print(f"{Color.GREEN}Incremental update committed successfully.{Color.RESET}")





