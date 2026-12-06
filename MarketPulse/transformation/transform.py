from alpaca.data.requests import StockBarsRequest

#This is used twice in historical and incremental .py for getting the data from alpaca, reseting index and making python tuples for sql ingestion.

def transform_for_sql(alpaca_client, parameters):
    #Connect to alpaca client and get the OHLCV data for the given parameters unpack the dictionary into function arguments.
    raw_data = alpaca_client.get_stock_bars(StockBarsRequest(**parameters))

    #resetting the ticker symbol and timestamp in the index.
    resetted_index_data = raw_data.df.reset_index()

    #Making python tuples to be inserted as values for the SQL
    records = list(resetted_index_data.itertuples(index=False, name=None))

    return records