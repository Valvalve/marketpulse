from alpaca.data.requests import StockBarsRequest
from alpaca.common.exceptions import APIError
from utils.colors import Color

#This is used twice in historical and incremental .py for getting the data from alpaca, reseting index and making python tuples for sql ingestion.
def transform_for_sql(alpaca_client, parameters):
    try:
        #Connect to alpaca client and get the OHLCV data for the given parameters unpack the dictionary into function arguments.
        raw_data = alpaca_client.get_stock_bars(StockBarsRequest(**parameters))

    except APIError as error:
        print(f"{Color.RED}Alpaca API request failed: {error}{Color.RESET}")
        raise

    try:
        #resetting the ticker symbol and timestamp in the index.
        resetted_index_data = raw_data.df.reset_index()

        #Making python tuples to be inserted as values for the SQL
        records = list(resetted_index_data.itertuples(index=False, name=None))

    except Exception as error:
        print(f"{Color.RED}Data transformation failed: {error}{Color.RESET}")
        raise

    return records