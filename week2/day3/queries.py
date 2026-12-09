import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "school.db")

QUERIES = [
    (
        "1. List all students",
        """
        SELECT * FROM students
        """,
    ),
    (
        "2. Students from Bhopal, sorted by name",
        """
        SELECT name, email
        FROM students
        WHERE city = 'Bhopal'
        ORDER BY name
        """,
    ),
    (
        "3. Number of students in each city",
        """
        SELECT city, COUNT(*) AS total
        FROM students
        GROUP BY city
        ORDER BY total DESC, city
        """,
    ),
    (
        "4. All marks above 80, highest first",
        """
        SELECT students.name, marks.subject, marks.score
        FROM marks
        JOIN students ON students.id = marks.student_id
        WHERE marks.score > 80
        ORDER BY marks.score DESC
        """,
    ),
    (
        "5. Average mark per student",
        """
        SELECT students.name, ROUND(AVG(marks.score), 2) AS average
        FROM students
        JOIN marks ON marks.student_id = students.id
        GROUP BY students.id
        ORDER BY average DESC
        """,
    ),
    (
        "6. Average mark and number of marks per subject",
        """
        SELECT subject, ROUND(AVG(score), 2) AS average, COUNT(*) AS total_marks
        FROM marks
        GROUP BY subject
        ORDER BY subject
        """,
    ),
    (
        "7. The single highest mark",
        """
        SELECT students.name, marks.subject, marks.score
        FROM marks
        JOIN students ON students.id = marks.student_id
        ORDER BY marks.score DESC
        LIMIT 1
        """,
    ),
    (
        "8. Students with no marks",
        """
        SELECT students.name
        FROM students
        LEFT JOIN marks ON marks.student_id = students.id
        WHERE marks.id IS NULL
        """,
    ),
    (
        "9. Students whose average is above the overall average",
        """
        SELECT students.name, ROUND(AVG(marks.score), 2) AS average
        FROM students
        JOIN marks ON marks.student_id = students.id
        GROUP BY students.id
        HAVING AVG(marks.score) > (SELECT AVG(score) FROM marks)
        ORDER BY average DESC
        """,
    ),
    (
        "10. Students who joined on or after 1 February 2026",
        """
        SELECT name, joined_on
        FROM students
        WHERE joined_on >= '2026-02-01'
        ORDER BY joined_on
        """,
    ),
]


def show(connection, title, sql):
    cursor = connection.execute(sql)
    headers = [column[0] for column in cursor.description]
    rows = cursor.fetchall()

    print(f"\n{title}")
    print("-" * 70)
    print("".join(f"{header:<20}" for header in headers))
    for row in rows:
        print("".join(f"{str(value):<20}" for value in row))
    print(f"({len(rows)} rows)")


def main():
    if not os.path.exists(DB_PATH):
        print("school.db not found. Run setup_db.py first.")
        return

    connection = sqlite3.connect(DB_PATH)
    for title, sql in QUERIES:
        show(connection, title, sql)
    connection.close()


if __name__ == "__main__":
    main()