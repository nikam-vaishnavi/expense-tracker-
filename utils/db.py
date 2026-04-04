import sqlite3
def connect():
    return sqlite3.connect("database.db",check_same_thread=False)
def create_tables():
    conn=connect()
    c=conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users(username TEXT,password TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS expenses(username TEXT,date TEXT,description TEXT,amount REAL,category TEXT)")
    conn.commit()
