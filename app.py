
from flask import Flask, request, redirect
import psycopg2
import os
import time

app = Flask(__name__)


def connect_db():
    return psycopg2.connect(
        host="db",
        database=os.getenv("POSTGRES_DB", "studentdb"),
        user=os.getenv("POSTGRES_USER", "admin"),
        password=os.getenv("POSTGRES_PASSWORD", "admin")
    )


@app.route('/')
def home():
    return """
    <h1>Student Management System - Updated</h1>

    <form action="/add" method="post">
        Name: <input name="name" required><br><br>
        Department: <input name="department" required><br><br>
        Income: <input name="income" type="number" step="0.01" required><br><br>
        <button type="submit">Add Student</button>
    </form>

    <br>
    <a href="/students">View Students</a>
    """


@app.route('/add', methods=['POST'])
def add():
    name = request.form['name']
    department = request.form['department']
    income = request.form['income']

    conn = connect_db()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO students (name, department, income) VALUES (%s, %s, %s)",
        (name, department, income)
    )

    conn.commit()
    cur.close()
    conn.close()

    return redirect('/students')


@app.route('/students')
def students():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")
    data = cur.fetchall()

    cur.close()
    conn.close()

    result = "<h1>Student Records</h1><table border='1' cellpadding='10'>"
    result += """
    <tr>
        <th>ID</th>
        <th>Name</th>
        <th>Department</th>
        <th>Income</th>
    </tr>
    """

    for row in data:
        result += f"""
        <tr>
            <td>{row[0]}</td>
            <td>{row[1]}</td>
            <td>{row[2]}</td>
            <td>{row[3]}</td>
        </tr>
        """

    return result + "</table><br><a href='/'>Home</a>"


def init_db():
    for i in range(10):
        try:
            conn = connect_db()
            cur = conn.cursor()

            cur.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100),
                    department VARCHAR(100),
                    income NUMERIC(12,2)
                )
            """)

            # Add income column to an existing database if necessary
            cur.execute("""
                ALTER TABLE students
                ADD COLUMN IF NOT EXISTS income NUMERIC(12,2)
            """)

            conn.commit()
            cur.close()
            conn.close()
            return

        except psycopg2.OperationalError:
            time.sleep(3)

    raise Exception("Database connection failed")


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)

