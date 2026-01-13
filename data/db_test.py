import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="password",
    database="face_attendance"
)

if conn.is_connected():
    print("✅ MySQL connected successfully")

conn.close()
