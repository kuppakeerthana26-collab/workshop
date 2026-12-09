
import os

from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_connection, initialize_database

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "student_marks_secret_key")

SUBJECT_COUNT = 5


def calculate_grade(marks):
    if 90 <= marks <= 100:
        return "O"
    elif 81 <= marks <= 89:
        return "A+"
    elif 71 <= marks <= 80:
        return "A"
    elif 61 <= marks <= 70:
        return "B"
    elif 51 <= marks <= 60:
        return "C"
    elif 41 <= marks <= 50:
        return "D"
    elif 31 <= marks <= 40:
        return "E"
    else:
        return "Fail"


@app.route("/")
def index():
    conn = get_connection()

    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    total_subjects = conn.execute(
        "SELECT COUNT(*) FROM subjects"
    ).fetchone()[0]

    total_entries = conn.execute(
        "SELECT COUNT(*) FROM marks"
    ).fetchone()[0]

    students = conn.execute(
        "SELECT * FROM students ORDER BY roll_no"
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        students=students,
        total_students=total_students,
        total_subjects=total_subjects,
        total_entries=total_entries
    )


@app.route("/add_marks", methods=["GET", "POST"])
def add_marks():

    conn = get_connection()

    students = conn.execute(
        "SELECT * FROM students ORDER BY roll_no"
    ).fetchall()

    subjects = conn.execute(
        "SELECT * FROM subjects ORDER BY subject_code"
    ).fetchall()

    if request.method == "POST":

        roll_no = request.form.get("roll_no")
        subject_code = request.form.get("subject_code")
        marks_input = request.form.get("marks", "").strip()

        try:
            if not marks_input:
                raise ValueError("Marks are required.")

            marks = int(marks_input)

            if not 0 <= marks <= 100:
                raise ValueError("Marks must be between 0 and 100.")

            existing = conn.execute("""
                SELECT id FROM marks
                WHERE roll_no = ? AND subject_code = ?
            """, (roll_no, subject_code)).fetchone()

            if existing:
                flash(
                    "Marks already exist! Duplicate entry is not allowed.",
                    "error"
                )
            else:
                conn.execute("""
                    INSERT INTO marks
                    (roll_no, subject_code, marks)
                    VALUES (?, ?, ?)
                """, (roll_no, subject_code, marks))

                conn.commit()

                flash("Marks saved successfully!", "success")

        except ValueError as error:
            flash(str(error), "error")

        except Exception:
            flash(
                "Unable to save marks. Please check your selection.",
                "error"
            )

        conn.close()
        return redirect(url_for("add_marks"))

    conn.close()

    return render_template(
        "add_marks.html",
        students=students,
        subjects=subjects
    )


@app.route("/results")
def results():

    search = request.args.get("search", "").strip()

    conn = get_connection()

    students = conn.execute("""
        SELECT * FROM students
        WHERE roll_no LIKE ? OR name LIKE ?
        ORDER BY roll_no
    """, (f"%{search}%", f"%{search}%")).fetchall()

    results_data = []

    for student in students:

        marks_data = conn.execute("""
            SELECT subjects.subject_name,
                   subjects.subject_code,
                   marks.marks
            FROM subjects
            LEFT JOIN marks
            ON subjects.subject_code = marks.subject_code
            AND marks.roll_no = ?
            ORDER BY subjects.subject_code
        """, (student["roll_no"],)).fetchall()

        obtained = [
            row["marks"]
            for row in marks_data
            if row["marks"] is not None
        ]

        total = sum(obtained)
        entered_count = len(obtained)

        percentage = (
            round(total / (SUBJECT_COUNT * 100) * 100, 2)
            if entered_count == SUBJECT_COUNT else None
        )

        subject_results = []

        for row in marks_data:
            mark = row["marks"]

            subject_results.append({
                "subject": row["subject_name"],
                "marks": mark,
                "grade": calculate_grade(mark) if mark is not None else "Pending"
            })

        if entered_count < SUBJECT_COUNT:
            overall_grade = "Pending"
            status = "Marks Pending"
        else:
            overall_grade = calculate_grade(round(percentage))
            status = (
                "Pass"
                if all(mark >= 31 for mark in obtained)
                else "Fail"
            )

        results_data.append({
            "roll_no": student["roll_no"],
            "name": student["name"],
            "subjects": subject_results,
            "total": total,
            "percentage": percentage,
            "grade": overall_grade,
            "status": status,
            "entered_count": entered_count
        })

    conn.close()

    return render_template(
        "results.html",
        results=results_data,
        search=search
    )


initialize_database()

if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))
    app.run(host=host, port=port, debug=False)
