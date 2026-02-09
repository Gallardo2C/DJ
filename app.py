from flask import Flask, render_template
from flask import Flask, request, render_template, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3


app = Flask(__name__)

app.secret_key = 'your_secret_key'  # for sessions

# MySQL connection



db = mysql.connector.connect(
    host="localhost",
    user="root",          # your XAMPP MySQL user
    password="",          # your MySQL password
    database="cinema_ticketing"
)
cursor = db.cursor(dictionary=True)


@app.route("/seats/<int:venue_id>")
def seats(venue_id):
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            y_row,
            x_row,
            LOWER(TRIM(status)) AS status
        FROM chairs
        WHERE venue_id = %s
        ORDER BY y_row, x_row
    """, (venue_id,))

    seats = cursor.fetchall()
    print("Fetched seats:", seats)  # <--- DEBUG

    seat_map = {}
    for seat in seats:
        row_letter = chr(64 + seat["y_row"])
        seat_map.setdefault(row_letter, []).append(seat)

    print("Seat map:", seat_map)  # <--- DEBUG

    return render_template("seats.html", seat_map=seat_map)


@app.route('/register', methods=['GET', 'POST'])
def register():
    message = ''
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip()
        password = request.form['password'].strip()  # plain text
        role = request.form.get('role', 'user')

        if role not in ['user', 'admin']:
            role = 'user'

        try:
            cursor.execute(
                "INSERT INTO user (username, email, password, role) VALUES (%s, %s, %s, %s)",
                (username, email, password, role)
            )
            db.commit()
            message = 'User registered successfully.'
        except mysql.connector.IntegrityError:
            message = 'Username or Email already exists.'

    return render_template('register.html', message=message)



@app.route('/admin')
def admin():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    return render_template('admin.html')

# Landing Page
@app.route('/')
def landing():
    return render_template('landing.html')

# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():
    message = ''
    if request.method == 'POST':
        email = request.form['email'].strip()
        password = request.form['password'].strip()

        cursor.execute("SELECT * FROM user WHERE email=%s", (email,))
        user = cursor.fetchone()

        if user and user['password'] == password:
            session['user_id'] = user['user_id']
            session['role'] = user['role']
            if user['role'] == 'admin':
                return redirect(url_for('admin'))
            else:
                return redirect(url_for('landing'))
        else:
            message = 'Invalid email or password.'

    return render_template('login.html', message=message)





if __name__ == '__main__':
    app.run(debug=True)
