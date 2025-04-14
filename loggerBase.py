import sqlite3


class DatabaseLogger:
    table_name = 'log'

    def __init__(self, table_name):
        self.table_name = table_name
