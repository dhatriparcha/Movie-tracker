

import sqlite3

# this function creates the database and tables
def init_db():
    conn = sqlite3.connect('movies.db')
    with open('schema.sql') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()

# this function opens a connection to the database
def get_db():
    conn = sqlite3.connect('movies.db')
    conn.row_factory = sqlite3.Row  # lets us use row["column_name"]
    return conn