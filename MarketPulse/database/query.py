from psycopg import sql

#This file will contain query commands that will be commonly used.

#Counting function for sql database
def count(database_connection, table_name):
    with database_connection.cursor() as cursor:
        cursor.execute(
            sql.SQL("SELECT COUNT(*) FROM {}").format(
            sql.Identifier(table_name)
            )
        )
        temp = cursor.fetchall()
        count = temp[0][0]
        return count