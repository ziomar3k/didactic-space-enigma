import sqlite3
import bcrypt
import datetime
from flask import Flask, request, redirect, url_for, session, render_template, make_response

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = 'LEONARDKEYFORSECRET' #Secret key for sessions

MAINDATABASE = 'mydatabase.db'

@app.route("/", methods=["GET", "POST"])
def welcome():
    return render_template("welcome.html")

@app.route("/signup", methods=["GET", "POST"])
def signup(): #Signup Function
    error_msg = None
    if request.method == "POST":
        username = request.form["username"] #Methods to retrieve data from the HTML
        password = request.form["password"]
        level = request.form.get("level", 'Employee')
        employee_reference = request.form["employee_reference"]

        #Connecting to the database
        connect = sqlite3.connect('employeereferences.db')
        connecting = connect.cursor()

        #Executing SQL commands
        connecting.execute("SELECT * FROM ref WHERE ref=?", (employee_reference,))
        ref = connecting.fetchone()
        connect.close()

        #If the employee reference does not exist
        if not ref:
            error_msg = 'Invalid employee reference'
        #SQL commands for if the user exists
        else:
            connect = sqlite3.connect(MAINDATABASE)
            connecting = connect.cursor()

            #Executing SQL commands to find existing username
            connecting.execute("SELECT * FROM users WHERE username=?", (username,))
            user_exists = connecting.fetchone()

            #If the user exists
            if user_exists:
                error_msg = 'Username already in use'
            else:
                #Hashing the password
                hashp = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

                #Inserting credentials into the database
                connecting.execute("INSERT INTO users (username, password, level, company) VALUES (?, ?, ?, ?)", (username, hashp.decode('utf-8'), level, employee_reference))
                connect.commit()
                connect.close()

                #Redirect to the login page
                return redirect(url_for('login'))

    return render_template("signup.html", error=error_msg)

@app.route("/login", methods=["GET", "POST"])
def login(): #Login Function
    error_msg = None
    if request.method == "POST":
        username = request.form["username"] #Methods to retrieve data from the HTML
        password = request.form["password"]
        level = request.form["level"]
        remember = True if request.form.get("remember-me") else False

        #Connecting to the database
        connect = sqlite3.connect(MAINDATABASE)
        connecting = connect.cursor()

        #Executing SQL commands
        connecting.execute("SELECT * FROM users WHERE username=?", (username,))
        user = connecting.fetchone()

        #If the user exists
        if user:
            usernamee = user[1]
            passwordd = user[2]
            levell = user[3]

            #If the username and password and level match
            if usernamee == username and bcrypt.checkpw(password.encode("utf-8"), passwordd.encode("utf-8")) and levell == level:
                session["username"] = username
                session["level"] = level

                #If the user wants to be remembered
                if remember:
                    response = make_response(redirect(url_for('valid')))
                    response.set_cookie("username", username, max_age=604800)
                    response.set_cookie("level", level, max_age=604800)
                    return response
                else:
                    return redirect(url_for('valid'))
            else:
                error_msg = "Invalid username or password."
        else:
            error_msg = "Invalid username or password."

    return render_template("login.html", error=error_msg)

@app.route("/manager", methods=["GET", "POST"])
def manager(): #Manager Signup Function
    error_msg = None
    if request.method == "POST":
        adminusername = request.form["adminusername"] #Methods to retrieve data from the HTML
        adminpassword = request.form["adminpassword"]
        username = request.form["username"]
        password = request.form["password"]
        yourcompany = request.form["yourcompany"]
        level = request.form.get("level", 'Manager')

        #Connecting to the database
        connect = sqlite3.connect('employeereferences.db')
        connecting = connect.cursor()

        #Executing SQL commands
        connecting.execute("SELECT * FROM ref WHERE ref=?", (yourcompany,))
        ref = connecting.fetchone()
        connect.close()

        #If the employee reference does not exist
        if not ref:
            error_msg = "Company doesn't exist"
        else:
            #Connecting to the database
            connect = sqlite3.connect('admindatabase.db')
            connecting = connect.cursor()

            #Executing SQL commands
            connecting.execute("SELECT * FROM users WHERE username=? AND password=?", (adminusername, adminpassword))
            user = connecting.fetchone()

            #If the admin user exists
            if user:
                connect = sqlite3.connect(MAINDATABASE)
                connecting = connect.cursor()

                #Executing SQL commands to find existing username
                connecting.execute("SELECT * FROM users WHERE username=?", (username,))
                user_exists = connecting.fetchone()

                #If the user exists
                if user_exists:
                    error_msg = 'Username already in use'
                else:
                    #Hashing the password
                    hashp = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

                    connect = sqlite3.connect(MAINDATABASE)
                    connecting = connect.cursor()

                    #Inserting credentials into the database
                    connecting.execute("INSERT INTO users (username, password, level, company) VALUES (?, ?, ?, ?)", (username, hashp.decode('utf-8'), level, yourcompany))
                    connect.commit()
                    connect.close()
                    return redirect(url_for('login'))
            else:
                error_msg = 'Incorrect admin credentials'
    return render_template('manager.html', error=error_msg)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    error_msg = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        connect = sqlite3.connect('admindatabase.db')
        connecting = connect.cursor()

        connecting.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = connecting.fetchone()

        if user:
            usernamee = user[0]
            passwordd = user[1]

            if usernamee == username and passwordd == password:
                session["username"] = username
                return redirect(url_for('admindash'))
            else:
                error_msg = 'Access Denied. ADMIN USERS ARE ONLY REGISTERED THROUGH SQLITE3 AT COMMAND LINE.'
        else:
            error_msg = 'Access Denied. ADMIN USERS ARE ONLY REGISTERED THROUGH SQLITE3 AT COMMAND LINE.'

    return render_template("admin.html", error=error_msg)

@app.route("/admindash")
def admindash():
    username = session.get('username')

    account_deleted = request.args.get("account_deleted")

    return render_template('admindash.html', username=username, account_deleted=account_deleted)

@app.route("/employeemanagement", methods=["GET", "POST"])
def employeemanagement():
    username = session.get('username')

    connect = sqlite3.connect(MAINDATABASE)
    connecting = connect.cursor()

    connecting.execute("SELECT * FROM users WHERE level='Employee'")
    employees = connecting.fetchall()

    connect.close()
    return render_template("employeemanagement.html", username=username, employees=employees)

@app.route("/managermanagement", methods=["GET", "POST"])
def managermanagement():
    username = session.get('username')

    connect = sqlite3.connect(MAINDATABASE)
    connecting = connect.cursor()

    connecting.execute("SELECT * FROM users WHERE level='Manager'")
    managers = connecting.fetchall()

    connect.close()
    return render_template("managermanagement.html", username=username, managers=managers)

@app.route("/companymanagement", methods=["GET", "POST"])
def companymanagement():
    username = session.get('username')

    connect = sqlite3.connect('employeereferences.db')
    connecting = connect.cursor()

    connecting.execute("SELECT * FROM ref")
    companies = connecting.fetchall()

    connect.close()
    return render_template("companymanagement.html", username=username, companies=companies)

@app.route("/delete_user/<int:employee_id>", methods=["POST"])
def delete_user(employee_id):

    connect = sqlite3.connect(MAINDATABASE)
    connecting = connect.cursor()

    connecting.execute("DELETE FROM users WHERE id=?", (employee_id,))
    connect.commit()

    connect.close()
    return redirect(url_for("admindash", account_deleted=True))

@app.route("/delete_user/<int:manager_id>", methods=["POST"])
def delete_manager(manager_id):

    connect = sqlite3.connect(MAINDATABASE)
    connecting = connect.cursor()

    connecting.execute("DELETE FROM users WHERE id=?", (manager_id,))
    connect.commit()

    connect.close()
    return redirect(url_for("admindash", account_deleted=True))

@app.route("/delete_user/<int:manager_id>", methods=["POST"])
def delete_company(manager_id):

    connect = sqlite3.connect(MAINDATABASE)
    connecting = connect.cursor()

    connecting.execute("DELETE FROM users WHERE id=?", (manager_id,))
    connect.commit()

    connect.close()
    return redirect(url_for("admindash", account_deleted=True))
    
@app.route('/accset')
def accset(): #Account Settings Function
    username = session.get('username') #Gets the username from the session
    level = session.get('level') #Gets the level from the session
    return render_template('employee/accset.html', username=username, level=level)

@app.route('/about')
def about():
    return render_template('employee/about.html')

@app.route("/tend", methods=["GET", "POST"])
def tend(): #Attendance Function
    error_msg = None
    username = session.get('username') #Gets the username from the session
    reason = 'N/A' #Default reason

    if request.method == 'POST':
        date = datetime.date.today() #Gets the current date

        #Connecting to the database
        connect = sqlite3.connect(MAINDATABASE)
        connecting = connect.cursor()

        #Executing SQL commands
        connecting.execute("SELECT * FROM attendance WHERE user = ? AND date = ?", (username, date))
        already_done = connecting.fetchone()

        #If the user has already submitted their attendance for today
        if already_done:
            error_msg = 'You have already submitted your attendance for today.'
        else:
            attendancestatus = request.form.get('attendancestatus') #Gets the attendance status
            reason = request.form.get('reason', 'N/A') #Gets the reason
            authorisation = request.form.get('authorisation', 'Authorised') #Gets the authorisation

            #If the attendance status is present
            if attendancestatus == 'Present':
                connect = sqlite3.connect(MAINDATABASE)
                connecting = connect.cursor()

                #Inserting the attendance into the database
                connecting.execute('INSERT INTO attendance (user, attendance, authorisation, date, reason) VALUES (?, ?, ?, ?, ?)', (username, attendancestatus, authorisation, date, reason))
                connect.commit()
                connect.close()
                return render_template('employee/redirect template.html', username=username, attendancestatus=attendancestatus)
            
            #If the attendance status is absent
            elif attendancestatus == 'Absent':
                return render_template('employee/absent.html', attendancestatus=attendancestatus)
            else:
                error_msg = 'Invalid input entered'
    
    return render_template('employee/attendance.html', username=username, error=error_msg)

@app.route("/absent", methods=["GET", "POST"])
def absent(): #Absent Function
    error_msg = None
    username = session.get('username') #Gets the username from the session

    if request.method == 'POST':
        reason = request.form['reason'] #Gets the reason
        date = datetime.date.today() #Gets the current date
        attendancestatus = request.form.get('attendancestatus', 'Absent') #Gets the attendance status
        authorisation = request.form.get('authorisation', 'Authorised') #Gets the authorisation

        #If the reason is the default
        if reason == '--':
            error_msg = 'Invalid input entered'
        #If the reason is other
        elif reason == 'Other':
            return render_template('employee/reasoning.html', attendancestatus=attendancestatus)
        else:
            #Connecting to the database
            connect = sqlite3.connect(MAINDATABASE)
            connecting = connect.cursor()

            #Inserting the attendance into the database
            connecting.execute('INSERT INTO attendance (user, attendance, authorisation, date, reason) VALUES (?, ?, ?, ?, ?)', (username, attendancestatus, authorisation, date, reason))
            connect.commit()
            connect.close()
            return render_template('employee/redirect template.html', username=username, attendancestatus=attendancestatus)
        
    return render_template('employee/absent.html', username=username, error=error_msg)

@app.route("/reasoning", methods=["GET", "POST"])
def reasoning(): #Reasoning Function
    error_msg = None
    username = session.get('username') #Gets the username from the session

    if request.method == 'POST':
        reason = request.form['reason'] #Gets the reason
        date = datetime.date.today() #Gets the current date
        attendancestatus = request.form.get('attendancestatus', 'Absent') #Gets the attendance status
        authorisation = request.form.get('authorisation', 'Unauthorised') #Gets the authorisation

        #If the reason is empty
        if reason == '':
            error_msg = 'Please enter a reason.'
        #If the reason is not empty
        else:
            #Connecting to the database
            connect = sqlite3.connect(MAINDATABASE)
            connecting = connect.cursor()

            #Inserting the attendance into the database
            connecting.execute('INSERT INTO attendance (user, attendance, authorisation, date, reason) VALUES (?, ?, ?, ?, ?)', (username, attendancestatus, authorisation, date, reason))
            connect.commit()
            connect.close()
            return render_template('employee/redirect template.html', username=username, attendancestatus=attendancestatus)
        
    return render_template('employee/reasoning.html', username=username, error=error_msg)

@app.route("/addc", methods=["GET", "POST"])
def addc():
    error_msg = None

    if request.method == 'POST':
        company = request.form['company']

        connect = sqlite3.connect('employeereferences.db')
        connecting = connect.cursor()

        connecting.execute("SELECT * FROM ref WHERE ref=?", (company,))
        ref = connecting.fetchone()

        if ref:
            error_msg = 'Employee reference already in use'
        else:
            connecting.execute("INSERT INTO ref (ref) VALUES (?)", (company,))
            connect.commit()
            connect.close()
            return render_template('manager/redirectgeneralmanager.html', company=company)
    return render_template('manager/addcompany.html', error=error_msg)

@app.route("/presence/<username>")
def presence(username): #Presence Function
    username = session.get('username') #Gets the username from the session

    #Connecting to the database
    connect = sqlite3.connect(MAINDATABASE)
    connecting = connect.cursor()

    #Executing SQL commands
    connecting.execute("SELECT COUNT(*) FROM attendance WHERE user = ? AND attendance = 'Present'", (username,))
    present = connecting.fetchone()[0]

    #Executing SQL commands
    connecting.execute("SELECT COUNT(*) FROM attendance WHERE user = ?", (username,))
    allentries = connecting.fetchone()[0]

    #If the user has submitted attendance
    if allentries > 0:
        percentage = (present / allentries) * 100 #Calculates the percentage
    else:
        percentage = 'N/A'
    connect.close()
    return render_template('employee/presence.html', username=username, percentage=percentage)

@app.route("/display")
def display(): #Display Function
    username = session.get('username', None) #Gets the username from the session

    #Connecting to the database
    connect = sqlite3.connect(MAINDATABASE)
    connecting = connect.cursor()

    #Executing SQL commands
    connecting.execute("SELECT COUNT(*) FROM attendance WHERE user = ? AND attendance = 'Present'", (username,))
    present = connecting.fetchone()[0]

    #Executing SQL commands
    connecting.execute("SELECT COUNT(*) FROM attendance WHERE user = ?", (username,))
    allentries = connecting.fetchone()[0]

    #If the user has submitted attendance
    if allentries > 0:
        percentage = (present / allentries) * 100 #Calculates the percentage
    else:
        percentage = -1 
    connect.close()

    #Connecting to the database
    connect = sqlite3.connect(MAINDATABASE)
    connecting = connect.cursor()

    #Executing SQL commands
    connecting.execute("SELECT * FROM attendance WHERE user = ?", (username,))
    entries = connecting.fetchall()
    connect.close()
    return render_template('employee/tracking.html', username=username, entries=entries, percentage=percentage)

@app.route("/changeuser", methods=["GET", "POST"])
def changeuser(): #Change Username Function
    error_msg = None
    username = session.get('username') #Gets the username from the session

    if request.method == 'POST': 
        newusername = request.form['newusername'] #Gets the new username

        #Connecting to the database
        connect = sqlite3.connect(MAINDATABASE)
        connecting = connect.cursor()

        #Executing SQL commands
        connecting.execute("SELECT * FROM users WHERE username=?", (newusername,))
        user_exists = connecting.fetchone()

        #If the user exists
        if user_exists:
            error_msg = 'Username already in use'
        else:
            #Executing SQL commands
            connecting.execute("UPDATE users SET username=? WHERE username=?", (newusername, username))
            
            connecting.execute("UPDATE attendance SET user=? WHERE user=?", (newusername, username))

            connect.commit()
            connect.close()
            return render_template('employee/redirectgeneraltemplate.html', username=username)
    return render_template('employee/changeusername.html', username=username, error=error_msg)

@app.route("/changepass", methods=["GET", "POST"])
def changepass(): #Change Password Function
    error_msg = None
    username = session.get('username') #Gets the username from the session

    if request.method == 'POST':
        password = request.form['password'] #Gets the current password
        newpassword = request.form['newpassword'] #Gets the new password

        #Connecting to the database
        connect = sqlite3.connect(MAINDATABASE)
        connecting = connect.cursor()

        #Executing SQL commands
        connecting.execute("SELECT password FROM users WHERE username=?", (username,))
        validpassword = connecting.fetchone()

        #If the password exists
        if validpassword:
            hashp = validpassword[0]

            #If the password matches
            if bcrypt.checkpw(password.encode('utf-8'), hashp.encode('utf-8')):
                newhashpassword = bcrypt.hashpw(newpassword.encode('utf-8'), bcrypt.gensalt()) #Hashes the new password
                connecting.execute("UPDATE users SET password=? WHERE username=?", (newhashpassword.decode('utf-8'), username)) #Updates the password
                connect.commit() 
                connect.close()
                return render_template('employee/redirectgeneraltemplate.html', username=username) #Redirects to the dashboard
            else:
                error_msg = 'Incorrect current password'
        else:
            error_msg = 'User not found'
    return render_template('employee/changepassword.html', username=username, error=error_msg)

@app.route("/logout")
def logout(): #Logout Function
    session.pop('username', None) #Removes the username from the session
    return render_template('employee/logoutredirect.html')

@app.route("/redirect")
def redirection():
    session.pop('username', None)
    return render_template('employee/rendergeneraltemplate.html')

@app.route("/promote", methods=["GET", "POST"])
def promote(): #Promote Function
    error_msg = None
    username = session.get('username') #Gets the username from the session

    if request.method == 'POST':
        adminusername = request.form['adminusername'] #Gets the admin username
        adminpassword = request.form['adminpassword'] #Gets the admin password
        newlevel = request.form.get('newlevel', 'Manager') #Gets the new level

        #Connecting to the database
        connect = sqlite3.connect('admindatabase.db')
        connecting = connect.cursor()

        #Executing SQL commands
        connecting.execute("SELECT * FROM users WHERE username=? AND password=?", (adminusername, adminpassword))
        user = connecting.fetchone()

        #If the admin user exists
        if user:
            connect = sqlite3.connect(MAINDATABASE)
            connecting = connect.cursor()

            #Executing SQL commands
            connecting.execute("UPDATE users SET level=? WHERE username=?", (newlevel, username))

            connect.commit()
            connect.close()
            return render_template('employee/promotionredirect.html', username=username)
        else:
            error_msg = 'Incorrect admin credentials'
    return render_template('employee/promote.html', username=username, error=error_msg)

@app.route("/mtend", methods=["GET", "POST"])
def mtend():
    error_msg = None
    username = session.get('username')
    reason = 'N/A'

    if request.method == 'POST':
        date = datetime.date.today()

        connect = sqlite3.connect(MAINDATABASE)
        connecting = connect.cursor()

        connecting.execute("SELECT * FROM attendance WHERE user = ? AND date = ?", (username, date))
        already_done = connecting.fetchone()

        if already_done:
            error_msg = 'You have already submitted your attendance for today.'
        else:
            attendancestatus = request.form.get('attendancestatus')
            reason = request.form.get('reason', 'N/A')
            authorisation = request.form.get('authorisation', 'Authorised')

            if attendancestatus == 'Present':
                connect = sqlite3.connect(MAINDATABASE)
                connecting = connect.cursor()

                connecting.execute('INSERT INTO attendance (user, attendance, authorisation, date, reason) VALUES (?, ?, ?, ?, ?)', (username, attendancestatus, authorisation, date, reason))
                connect.commit()
                connect.close()
                return render_template('manager/redirect manager.html', username=username, attendancestatus=attendancestatus)
            
            elif attendancestatus == 'Absent':
                return render_template('manager/mabsent.html', attendancestatus=attendancestatus)
            else:
                error_msg = 'Invalid input entered'
    
    return render_template('manager/mattendance.html', username=username, error=error_msg)

@app.route("/mabsent", methods=["GET", "POST"])
def mabsent():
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
            return render_template('manager/mreasoning.html', attendancestatus=attendancestatus, error=error_msg)
        else:
            connect = sqlite3.connect(MAINDATABASE)
            connecting = connect.cursor()

            connecting.execute('INSERT INTO attendance (user, attendance, authorisation, date, reason) VALUES (?, ?, ?, ?, ?)', (username, attendancestatus, authorisation, date, reason))
            connect.commit()
            connect.close()
            return render_template('manager/redirect manager.html', username=username, attendancestatus=attendancestatus)
        
    return render_template('manager/mabsent.html', username=username, error=error_msg)

@app.route("/mreasoning", methods=["GET", "POST"])
def mreasoning():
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
            return render_template('manager/redirect manager.html', username=username, attendancestatus=attendancestatus)
        
    return render_template('manager/mreasoning.html', username=username, error=error_msg)

@app.route("/mpresence/<username>")
def mpresence(username):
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
    return render_template('manager/mpresence.html', username=username, percentage=percentage)

@app.route("/mdisplay")
def mdisplay():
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
        percentage = -1
    connect.close()

    connect = sqlite3.connect(MAINDATABASE)
    connecting = connect.cursor()

    connecting.execute("SELECT * FROM attendance WHERE user = ?", (username,))
    entries = connecting.fetchall()
    connect.close()
    return render_template('manager/mtracking.html', username=username, entries=entries, percentage=percentage)

@app.route('/maccset')
def maccset():
    username = session.get('username')
    level = session.get('level')
    return render_template('manager/maccset.html', username=username, level=level)

@app.route("/changemanager", methods=["GET", "POST"])
def changemanager():
    error_msg = None
    username = session.get('username')

    if request.method == 'POST':
        newusername = request.form['newusername']

        connect = sqlite3.connect(MAINDATABASE)
        connecting = connect.cursor()

        connecting.execute("SELECT * FROM users WHERE username=?", (newusername,))
        user_exists = connecting.fetchone()

        if user_exists:
            error_msg = 'Username already in use'
        else:
            connecting.execute("UPDATE users SET username=? WHERE username=?", (newusername, username))
            
            connecting.execute("UPDATE attendance SET user=? WHERE user=?", (newusername, username))

            connect.commit()
            connect.close()
            return render_template('manager/changedmanager.html', username=username)
    return render_template('manager/changemanager.html', username=username, error=error_msg)

@app.route("/changemanagerpass", methods=["GET", "POST"])
def changemanagerpass(): #Change Password Function
    error_msg = None
    username = session.get('username') #Gets the username from the session

    if request.method == 'POST':
        password = request.form['password'] #Gets the current password
        newpassword = request.form['newpassword'] #Gets the new password

        #Connecting to the database
        connect = sqlite3.connect(MAINDATABASE)
        connecting = connect.cursor()

        #Executing SQL commands
        connecting.execute("SELECT password FROM users WHERE username=?", (username,))
        validpassword = connecting.fetchone()

        #If the password exists
        if validpassword:
            hashp = validpassword[0]

            #If the password matches
            if bcrypt.checkpw(password.encode('utf-8'), hashp.encode('utf-8')):
                newhashpassword = bcrypt.hashpw(newpassword.encode('utf-8'), bcrypt.gensalt()) #Hashes the new password
                connecting.execute("UPDATE users SET password=? WHERE username=?", (newhashpassword.decode('utf-8'), username)) #Updates the password
                connect.commit() 
                connect.close()
                return render_template('manager/redirectgeneralmanager.html', username=username) #Redirects to the dashboard
            else:
                error_msg = 'Incorrect current password'
        else:
            error_msg = 'User not found'
    return render_template('manager/changemanagerpass.html', username=username, error=error_msg)

@app.route("/employeetracking")
def employeetracking():
    username = session.get('username')

    connect = sqlite3.connect(MAINDATABASE)
    connecting = connect.cursor()

    connecting.execute("SELECT company FROM users WHERE username = ?", (username,))
    usercompany = connecting.fetchone()[0]

    connecting.execute("SELECT id, username FROM users WHERE level = 'Employee' AND company = ?", (usercompany,))
    companyworkers = connecting.fetchall()

    employeeattendance = []

    for employee in companyworkers:
        connecting.execute("SELECT COUNT(*) FROM attendance WHERE user = ? AND attendance = 'Present'", (employee[1],))
        present = connecting.fetchone()[0]

        connecting.execute("SELECT COUNT(*) FROM attendance WHERE user = ?", (employee[1],))
        allentries = connecting.fetchone()[0]

        if allentries > 0:
            percentage = (present / allentries) * 100
        else:
            percentage = 'N/A'

        employeeattendance.append((employee[0], employee[1], percentage))

    connect.close()

    return render_template('manager/employeetracking.html', username=username, employees=employeeattendance, usercompany=usercompany)

@app.route("/valid")
def valid(): #Defines the valid login function
    username = session.get('username')
    level = session.get('level')

    if level == 'Manager':
        return render_template("manager/managerdash.html", level=level, username=username)
    else:
        return render_template("employee/dashboard.html", level=level, username=username)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)