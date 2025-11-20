# config.py
import mysql.connector

def get_db_connection():
    conn = mysql.connector.connect(
        host='localhost',
        user='root',           # your MySQL username
        password='Moolarama1234', # your MySQL password
        database='TOURISM'
    )
    return conn
