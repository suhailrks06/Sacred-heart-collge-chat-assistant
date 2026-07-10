import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "sqlite.db")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS academic_day_order (
    course TEXT,
    day_order INTEGER,
    period INTEGER,
    subject TEXT,
    faculty TEXT,
    room TEXT
)
""")

cur.execute("DELETE FROM academic_day_order")

rows = [
    ("BCA", 1, 1, "Mathematics", "Dr. A", "Room 101"),
    ("BCA", 1, 2, "Programming in C", "Mr. B", "Lab 1"),
    ("BCA", 1, 3, "Data Structures", "Ms. C", "Room 102"),
    ("BCA", 1, 4, "Data Structures Lab", "Ms. C", "Lab 2"),
    ("BCA", 2, 1, "Operating Systems", "Dr. D", "Room 103"),
    ("BCA", 2, 2, "Python", "Mr. E", "Lab 3")
]

cur.executemany("""
INSERT INTO academic_day_order
(course, day_order, period, subject, faculty, room)
VALUES (?, ?, ?, ?, ?, ?)
""", rows)

conn.commit()
conn.close()

print("✅ academic_day_order table initialized")
