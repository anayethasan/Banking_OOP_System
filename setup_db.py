
import mysql.connector
from mysql.connector import Error

HOST = "localhost"
PORT = 3306
USER = "root"           
PASSWORD = "password"  
DB_NAME = "Bank_Sys_OOP"

try:
    conn = mysql.connector.connect(host=HOST, port=PORT, user=USER, password=PASSWORD)
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    conn.commit()
    print(f"Database '{DB_NAME}' created (or already exists).")
    conn.close()
    print("Now update config.py with your credentials and run: python main.py")
except Error as e:
    print(f" Failed to create database: {e}")