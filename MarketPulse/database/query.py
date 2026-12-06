import psycopg
from psycopg import sql
from utils.colors import Color

#This file will contain query commands that will be commonly used.

#Counting function for sql database
def count(database_connection, table_name):
    try:
        with database_connection.cursor() as cursor:
            cursor.execute(
                sql.SQL("SELECT COUNT(*) FROM {}").format(
                sql.Identifier(table_name)
                )
            )
            count = cursor.fetchone()[0] #as theres only one row thus appropriate, and gets first element in that row
            
    #Should find the most approrpriate error for a failed count query.    
    except psycopg.Error as error:
        print(f"{Color.RED}Failed to query the count: {error}{Color.RESET}")
        raise

    return count
