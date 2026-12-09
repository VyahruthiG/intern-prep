import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "school.db")


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            city TEXT,
            joined_on TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
            FOREIGN KEY (student_id) REFERENCES students (id)
        )
    """)

    students = [
        ("Asha Rao", "asha@example.com", "Bhopal", "2026-01-10"),
        ("Ravi Kumar", "ravi@example.com", "Indore", "2026-01-15"),
        ("Meena Iyer", "meena@example.com", "Bhopal", "2026-02-01"),
        ("Kiran Patel", "kiran@example.com", "Ujjain", "2026-02-10"),
        ("Sana Khan", "sana@example.com", "Indore", "2026-03-05"),
        ("Vikram Singh", "vikram@example.com", "Bhopal", "2026-03-20"),
    ]
    cursor.executemany(
        "INSERT INTO students (name, email, city, joined_on) VALUES (?, ?, ?, ?)",
        students,
    )

    marks = [
        (1, "Maths", 85), (1, "Science", 92), (1, "English", 78),
        (2, "Maths", 72), (2, "Science", 65), (2, "English", 80),
        (3, "Maths", 91), (3, "Science", 88), (3, "English", 95),
        (4, "Maths", 55), (4, "Science", 60),
        (5, "Maths", 78), (5, "Science", 83), (5, "English", 69),
    ]
    cursor.executemany(
        "INSERT INTO marks (student_id, subject, score) VALUES (?, ?, ?)",
        marks,
    )

    connection.commit()
    connection.close()
    print("Created school.db with 6 students and 14 marks.")


if __name__ == "__main__":
    main()