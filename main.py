import sqlite3
import bcrypt
import datetime
from flask import Flask, request, redirect, url_for, session, render_template, make_response

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = 'LEONARDKEYFORSECRET'

MAINDATABASE = 'mydatabase.db'

@app.route("/signup", methods=["GET", "POST"])
def signup():
    error_msg = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        level = request.form["level"]
        employee_reference = request.form["employee_reference"]

        connect = sqlite3.connect('employeereferences.db')
        connecting = connect.cursor()

        connecting.execute("SELECT * FROM ref WHERE ref=?", (employee_reference,))
        ref = connecting.fetchone()
        connect.close()

        if not ref:
            error_msg = 'Invalid employee reference'
        else:
            connect = sqlite3.connect(MAINDATABASE)
            connecting = connect.cursor()

            connecting.execute("SELECT * FROM users WHERE username=?", (username,))
            user_exists = connecting.fetchone()

            if user_exists:
                error_msg = 'Username already in use'
            else:
                hashp = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

                connecting.execute("INSERT INTO users (username, password, level) VALUES (?, ?, ?)", (username, hashp.decode('utf-8'), level))
                connect.commit()
                connect.close()

                return redirect(url_for('login'))

    return render_template("signup.html", error=error_msg)

@app.route("/", methods=["GET", "POST"])
def login():
    error_msg = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        level = request.form["level"]
        remember = True if request.form.get("remember-me") else False

        connect = sqlite3.connect(MAINDATABASE)
        connecting = connect.cursor()

        connecting.execute("SELECT * FROM users WHERE username=?", (username,))
        user = connecting.fetchone()
        connect.close()

        if user and bcrypt.checkpw(password.encode('utf-8'), user[2].encode('utf-8')):
            session['username'] = username
            session['level'] = level

            if remember:
                response = make_response(redirect(url_for('valid')))
                response.set_cookie("username", username, max_age=604800)
                response.set_cookie("level", level, max_age=604800)
                return response
            else:
                return redirect(url_for('valid'))
        else:
            error_msg = "Invalid username or password."

    return render_template("login.html", error=error_msg)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    error_msg = None
    if request.method == "POST":
        adminusername = request.form["adminusername"]
        adminpassword = request.form["adminpassword"]
        username = request.form["username"]
        password = request.form["password"]
        level = request.form["level"]

        connect = sqlite3.connect('admindatabase.db')
        connecting = connect.cursor()

        connecting.execute("SELECT * FROM users WHERE username=? AND password=?", (adminusername, adminpassword))
        user = connecting.fetchone()

        if user:
            connect = sqlite3.connect(MAINDATABASE)
            connecting = connect.cursor()

            connecting.execute("SELECT * FROM users WHERE username=?", (username,))
            user_exists = connecting.fetchone()

            if user_exists:
                error_msg = 'Username already in use'
            else:
                hashp = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

                connect = sqlite3.connect(MAINDATABASE)
                connecting = connect.cursor()

                connecting.execute("INSERT INTO users (username, password, level) VALUES (?, ?, ?)", (username, hashp.decode('utf-8'), level))
                connect.commit()
                connect.close()
                return redirect(url_for('login'))
        else:
            error_msg = 'Incorrect admin credentials'
    return render_template('admin.html', error=error_msg)

@app.route('/accset')
def accset():
    username = session.get('username')
    level = session.get('level')
    return render_template('accset.html', username=username, level=level)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route("/tend", methods=["GET", "POST"])
def tend():
    error_msg = None
    username = session.get('username')
    reason = 'N/A'

    if request.method == 'POST':
        attendancestatus = request.form.get('attendancestatus')
        reason = request.form.get('reason', 'N/A')
        date = datetime.date.today()
        authorisation = request.form.get('authorisation', 'Authorised')

        if attendancestatus == 'Present':
            connect = sqlite3.connect(MAINDATABASE)
            connecting = connect.cursor()

            connecting.execute('INSERT INTO attendance (user, attendance, authorisation, date, reason) VALUES (?, ?, ?, ?, ?)', (username, attendancestatus, authorisation, date, reason))
            connect.commit()
            connect.close()
            return render_template('redirect template.html', username=username, attendancestatus=attendancestatus)
        
        elif attendancestatus == 'Absent':
            return render_template('absent.html', attendancestatus=attendancestatus)
        else:
            error_msg = 'Invalid input entered'
    
    return render_template('attendance.html', username=username, error=error_msg)

@app.route("/absent", methods=["GET", "POST"])
def absent():
    error_msg = None
    username = session.get('username')

    if request.method == 'POST':
        reason = request.form['reason']
        date = datetime.date.today()
        attendancestatus = request.form.get('attendancestatus', 'Absent')
        authorisation = request.form.get('authorisation', 'Authorised')

        if reason == '--':
            error_msg = 'Invalid input entered'
        elif reason == 'Other':
            return render_template('reasoning.html', attendancestatus=attendancestatus)
        else:
            connect = sqlite3.connect(MAINDATABASE)
            connecting = connect.cursor()

            connecting.execute('INSERT INTO attendance (user, attendance, authorisation, date, reason) VALUES (?, ?, ?, ?, ?)', (username, attendancestatus, authorisation, date, reason))
            connect.commit()
            connect.close()
            return render_template('redirect template.html', username=username, attendancestatus=attendancestatus)
        
    return render_template('absent.html', username=username, error=error_msg)

@app.route("/reasoning", methods=["GET", "POST"])
def reasoning():
    error_msg = None
    username = session.get('username')

    if request.method == 'POST':
        reason = request.form['reason']
        date = datetime.date.today()
        attendancestatus = request.form.get('attendancestatus', 'Absent')
        authorisation = request.form.get('authorisation', 'Unauthorised')

        if reason == '':
            error_msg = 'Please enter a reason.'
        else:
            connect = sqlite3.connect(MAINDATABASE)
            connecting = connect.cursor()

            connecting.execute('INSERT INTO attendance (user, attendance, authorisation, date, reason) VALUES (?, ?, ?, ?, ?)', (username, attendancestatus, authorisation, date, reason))
            connect.commit()
            connect.close()
            return render_template('redirect template.html', username=username, attendancestatus=attendancestatus)
        
    return render_template('reasoning.html', username=username, error=error_msg)

@app.route("/presence/<username>")
def presence(username):
    username = session.get('username')

    connect = sqlite3.connect(MAINDATABASE)
    connecting = connect.cursor()

    connecting.execute("SELECT COUNT(*) FROM attendance WHERE user = ? AND attendance = 'Present'", (username,))
    present = connecting.fetchone()[0]

    connecting.execute("SELECT COUNT(*) FROM attendance WHERE user = ?", (username,))
    allentries = connecting.fetchone()[0]

    if allentries > 0:
        percentage = (present / allentries) * 100
    else:
        percentage = 'N/A'
    connect.close()
    return render_template('presence.html', username=username, percentage=percentage)


@app.route("/valid")
def valid():
    username = session.get('username')
    level = session.get('level')

    if level == 'Manager':
        return render_template("redirect template copy.html", level=level, username=username)
    else:
        return render_template("redirect copy.html", level=level, username=username)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)