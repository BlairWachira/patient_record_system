import bcrypt
import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="blair900",
    database="hospital_records"
)

cursor = db.cursor()

plain_password = "admin123"
hashed = bcrypt.hashpw(plain_password.encode('utf-8'), bcrypt.gensalt())

sql = "INSERT INTO workers (full_name, worker_username, worker_password, role) VALUES (%s, %s, %s, %s)"
values = ("blair", "admin", hashed.decode('utf-8'), "admin")

cursor.execute(sql, values)
db.commit()

print("✅ Admin inserted!")
print("Username: admin")
print("Password: admin123")