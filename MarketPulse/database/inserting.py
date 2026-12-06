import psycopg
from utils.colors import Color

#To insert values into stock_bars table, a simple execute function.
def insert_batch(cursor, batch):
    try:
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
    except psycopg.Error as error:
        print(f"{Color.RED}Failed to insert records to database: {error}{Color.RESET}")
        raise