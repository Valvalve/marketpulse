import math
from datetime import datetime
from utils.colors import Color
from datetime import datetime, timezone

#importing alpaca classes
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.data.enums import DataFeed


def incremental_updates(database_connection, alpaca_client, ticker_list):

    oldest_latest_time = min(cursor.execute(
        """--sql
        SELECT
            symbol,
            MAX(timestamp) AS latest_timestamp
        FROM stock_bars
        GROUP BY symbol;
        """
    ))

    parameters = {
    "symbol_or_symbols": ticker_list,
    "start": datetime.strptime(oldest_latest_time, "%Y/%m/%d"), #user will input somthing like yyyy/mm/dd
    "end": datetime.strptime(datetime.now(timezone.utc), "%Y/%m/%d"),
    "timeframe": TimeFrame.Minute,
    "feed": DataFeed.IEX
    }

    #This one we dont configure as this will be used multiple times with different stocks (parameters)
    stock_request = StockBarsRequest(**parameters) #The '**' unpacks the dictionary into keyword arguments as expected.
    
    #Retrieving the actual data
    stock_data = alpaca_client.get_stock_bars(stock_request)

    #resetting index levels into ordinary columns.
    df = stock_data.df.reset_index()

    #store as a list, iterate through each tuple exclude the Pandas index and produce ordinary python tuples.
    records = list(df.itertuples(index=False, name=None)) 

    with database_connection.cursor() as cursor:
    
            #Do as many times as there records div 100
            for i in range(0,math.ceil(len(records)/100)):
    
                batch = records[100*i:100*(i+1)] #select current batch
    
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
            database_connection.commit()
            print(f"{Color.GREEN}All batches has been loaded.{Color.RESET}")

    return f"{Color.GREEN}Incremental completed successfully!{Color.RESET}"





