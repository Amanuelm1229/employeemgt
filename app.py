from flask import Flask, render_template, request, redirect, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"  # Needed for flash messages

# Connect to DB
def get_db_connection():
    conn = sqlite3.connect('grades.db')
    conn.row_factory = sqlite3.Row # access column by nname
    return conn

# Create table if not exists
with get_db_connection() as conn:
    conn.execute('''
        CREATE TABLE IF NOT EXISTS grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            subject1 REAL NOT NULL,
            subject2 REAL NOT NULL,
            subject3 REAL NOT NULL
        )
    ''')
    conn.commit()

# Show grades
@app.route('/')
def index():
    conn = get_db_connection()
    grades = conn.execute('SELECT * FROM grades').fetchall()
    conn.close()

    grades_with_avg = []
    for row in grades:
        avg = (row['subject1'] + row['subject2'] + row['subject3']) / 3
        grades_with_avg.append({
            'id': row['id'],
            'name': row['name'],
            'subject1': row['subject1'],
            'subject2': row['subject2'],
            'subject3': row['subject3'],
            'avg': round(avg, 2)
        })

    return render_template('index.html', grades=grades_with_avg, edit_mode=False)

# Add grade
@app.route('/add', methods=['POST'])
def add():
    name = request.form['name']
    s1 = float(request.form['subject1'])
    s2 = float(request.form['subject2'])
    s3 = float(request.form['subject3'])

    # Validation
    for score in (s1, s2, s3):
        if score < 0 or score > 100:
            flash("Each subject score must be between 0 and 100!")
            return redirect('/')

    conn = get_db_connection()
    conn.execute(
        'INSERT INTO grades (name, subject1, subject2, subject3) VALUES (?, ?, ?, ?)',
        (name, s1, s2, s3)
    )
    conn.commit()
    conn.close()
    
    return redirect('/')

# Edit mode
@app.route('/edit/<int:id>')
def edit(id):
    conn = get_db_connection()
    grade = conn.execute('SELECT * FROM grades WHERE id = ?', (id,)).fetchone()
    conn.close()

    conn = get_db_connection()
    grades = conn.execute('SELECT * FROM grades').fetchall()
    conn.close()

    grades_with_avg = []
    for row in grades:
        avg = (row['subject1'] + row['subject2'] + row['subject3']) / 3
        grades_with_avg.append({
            'id': row['id'],
            'name': row['name'],
            'subject1': row['subject1'],
            'subject2': row['subject2'],
            'subject3': row['subject3'],
            'avg': round(avg, 2)
        })

    return render_template('index.html', grades=grades_with_avg, edit_mode=True, grade=grade)

# Update grade
@app.route('/update/<int:id>', methods=['POST'])
def update(id):
    name = request.form['name']
    s1 = float(request.form['subject1'])
    s2 = float(request.form['subject2'])
    s3 = float(request.form['subject3'])

    # Validation
    for score in (s1, s2, s3):
        if score < 0 or score > 100:
            flash("Each subject score must be between 0 and 100!")
            return redirect(f'/edit/{id}')

    conn = get_db_connection()
    conn.execute('''
        UPDATE grades 
        SET name = ?, subject1 = ?, subject2 = ?, subject3 = ?
        WHERE id = ?
    ''', (name, s1, s2, s3, id))
    conn.commit()
    conn.close()

    return redirect('/')

# Delete grade
@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM grades WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
