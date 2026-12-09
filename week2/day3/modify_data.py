import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "school.db")


def show_marks(connection, student_name):
    rows = connection.execute(
        """
        SELECT marks.subject, marks.score
        FROM marks
        JOIN students ON students.id = marks.student_id
        WHERE students.name = ?
        ORDER BY marks.subject
        """,
        (student_name,),
    ).fetchall()
    print(f"{student_name}: {rows}")


def main():
    if not os.path.exists(DB_PATH):
        print("school.db not found. Run setup_db.py first.")
        return

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    print("Before:")
    show_marks(connection, "Kiran Patel")

    connection.execute(
        "INSERT INTO marks (student_id, subject, score) VALUES (?, ?, ?)",
        (4, "English", 70),
    )
    connection.execute(
        "UPDATE marks SET score = ? WHERE student_id = ? AND subject = ?",
        (65, 4, "Maths"),
    )
    connection.commit()
    print("\nAfter one INSERT and one UPDATE:")
    show_marks(connection, "Kiran Patel")

    connection.execute(
        "DELETE FROM marks WHERE student_id = ? AND subject = ?",
        (4, "English"),
    )
    connection.commit()
    print("\nAfter one DELETE:")
    show_marks(connection, "Kiran Patel")

    print("\nTrying data that breaks the rules:")
    bad_rows = [
        (999, "Maths", 50),
        (1, "Maths", 150),
    ]
    for student_id, subject, score in bad_rows:
        try:
            connection.execute(
                "INSERT INTO marks (student_id, subject, score) VALUES (?, ?, ?)",
                (student_id, subject, score),
            )
            connection.commit()
        except sqlite3.IntegrityError as error:
            connection.rollback()
            print(f"Rejected {(student_id, subject, score)}: {error}")

    connection.close()


if __name__ == "__main__":
    main()