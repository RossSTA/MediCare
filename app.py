from flask import Flask, render_template, request, redirect, url_for, session
from flask_mysqldb import MySQL


app = Flask(__name__)


app.config['MYSQL_HOST'] = 'localhost'       # MySQL server
app.config['MYSQL_USER'] = 'root'            # MySQL username
app.config['MYSQL_PASSWORD'] = ''  # MySQL password
app.config['MYSQL_DB'] = 'MediCare'        # Database name
app.config['SECRET_KEY'] = 'asdfghjkl'  # Needed for sessions

mysql = MySQL(app)

@app.route('/')
def home():
    return render_template('home.html')


@app.route('/login', methods = ['POST','GET'])
def login():
    if request.method=='POST':
        email = request.form['email']
        password = request.form['password']

        db = mysql.connection.cursor()
        db.execute('SELECT name,password,role FROM USER WHERE email=%s',(email,))
        db_info = db.fetchone()
        db.close()
        if db_info is None:
            return "No user found"
        else:
            if password==db_info[1]:
                session['username'] = db_info[0]
                session['role'] = db_info[2]
                return redirect(url_for('dashboard'))
            
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('username',None)
    return redirect(url_for('login'))

@app.route('/register',methods=['POST','GET'])
def register():
    if request.method=='POST':
        username = request.form['name']
        password = request.form['password']
        email = request.form['email']

        db = mysql.connection.cursor()
        db.execute('INSERT INTO USER(name,email,password,role) VALUES (%s,%s,%s,%s)',(username,email,password,'patient'))
        mysql.connection.commit()
        db.close()
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/search_page',methods=['POST','GET'])
def search_page():
    return render_template('search_page.html')

# @app.route('/doctor_profile',methods=['POST','GET'])
# def doctor_profile():
#     return render_template('doctor_profile.html')

@app.route('/dashboard')
def dashboard():
    db = mysql.connection.cursor()
    db.execute("SELECT user_id, name, email, role FROM user")
    users = db.fetchall()
    db.close()

    # Pass the list of users to the template
    return render_template('dashboard.html', users=users)

@app.route('/add_user', methods=['POST'])
def add_user():
    name = request.form['name']
    email = request.form['email']
    password = request.form['password']
    role = request.form['role']
    db = mysql.connection.cursor()
    db.execute('INSERT INTO USER(name,email,password,role) VALUES (%s,%s,%s,%s)', (name, email, password, role))
    mysql.connection.commit()
    db.close()
    return redirect(url_for('dashboard'))


@app.route('/edit_user/<int:user_id>', methods=['POST'])
def edit_user(user_id):
    name = request.form['name']
    email = request.form['email']
    role = request.form['role']
    db = mysql.connection.cursor()
    db.execute('UPDATE USER SET name=%s, email=%s, role=%s WHERE user_id=%s', (name, email, role, user_id))
    mysql.connection.commit()
    db.close()
    return redirect(url_for('dashboard'))


@app.route('/delete_user/<int:user_id>')
def delete_user(user_id):
    db = mysql.connection.cursor()
    db.execute('DELETE FROM USER WHERE user_id=%s', (user_id,))
    mysql.connection.commit()
    db.close()
    return redirect(url_for('dashboard')) 

@app.route('/appoint', methods=['GET', 'POST'])
def appoint():
    db = mysql.connection.cursor()
    db.execute("SELECT name FROM USER WHERE role='doctor'")
    doctors = db.fetchall()
    db.close()

    if request.method == 'POST':
        patient_name = session['username']
        doctor_name = request.form['doctor_name']
        date = request.form['date']
        reason = request.form['reason']
        db = mysql.connection.cursor()
        db.execute('INSERT INTO APPOINTMENT(patient_name, doctor_name, date, reason) VALUES (%s,%s,%s,%s)',
                   (patient_name, doctor_name, date, reason))
        mysql.connection.commit()
        db.close()
        return redirect(url_for('my_appointments'))

    return render_template('appoint.html', doctors=doctors)


@app.route('/my_appointments')
def my_appointments():
    patient_name = session['username']
    db = mysql.connection.cursor()
    db.execute("SELECT doctor_name, date, reason FROM APPOINTMENT WHERE patient_name=%s", (patient_name,))
    appointments = db.fetchall()
    db.close()
    return render_template('my_appointments.html', appointments=appointments)



if __name__ == "__main__":
    app.run(debug=True)