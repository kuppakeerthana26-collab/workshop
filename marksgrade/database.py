
import sqlite3
import os

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.db")

students = [
    ("CS2026001", "Rahul Kumar"),
    ("CS2026002", "Priya Sharma"),
    ("CS2026003", "Arjun Reddy"),
    ("CS2026004", "Sneha Patel"),
    ("CS2026005", "Kiran Kumar"),
    ("CS2026006", "Divya Reddy"),
    ("CS2026007", "Naveen Kumar"),
    ("CS2026008", "Anjali Sharma"),
    ("CS2026009", "Rohit Verma"),
    ("CS2026010", "Pooja Reddy")
]

subjects = [
    ("CS101", "Programming in Python"),
    ("CS102", "Database Management Systems"),
    ("CS103", "Computer Networks"),
    ("CS104", "Web Technologies"),
    ("CS105", "Operating Systems")
]


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            roll_no TEXT PRIMARY KEY,
            name TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            subject_code TEXT PRIMARY KEY,
            subject_name TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT NOT NULL,
            subject_code TEXT NOT NULL,
            marks INTEGER NOT NULL CHECK(marks BETWEEN 0 AND 100),
            UNIQUE(roll_no, subject_code),
            FOREIGN KEY(roll_no) REFERENCES students(roll_no),
            FOREIGN KEY(subject_code) REFERENCES subjects(subject_code)
        )
    """)

    cursor.executemany("""
        INSERT OR IGNORE INTO students
        (roll_no, name) VALUES (?, ?)
    """, students)

    cursor.executemany("""
        INSERT OR IGNORE INTO subjects
        (subject_code, subject_name) VALUES (?, ?)
    """, subjects)

    conn.commit()
    conn.close()
if __name__ == "__main__":
    initialize_database()
    print("Database created successfully!")
