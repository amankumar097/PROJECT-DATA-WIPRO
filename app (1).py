
from flask import Flask, render_template, request, redirect, session
from flask_mysqldb import MySQL
import os
import config

app = Flask(__name__)
app.secret_key = 'secretkey'

app.config['MYSQL_HOST'] = config.MYSQL_HOST
app.config['MYSQL_USER'] = config.MYSQL_USER
app.config['MYSQL_PASSWORD'] = config.MYSQL_PASSWORD
app.config['MYSQL_DB'] = config.MYSQL_DB

mysql = MySQL(app)

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def home():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM datasets")
    data = cur.fetchall()
    return render_template('index.html', datasets=data)

@app.route('/admin', methods=['GET','POST'])
def admin():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s",
                    (username,password))
        user = cur.fetchone()

        if user:
            session['admin'] = True
            return redirect('/dashboard')

    return render_template('admin_login.html')

@app.route('/dashboard')
def dashboard():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM datasets")
    data = cur.fetchall()
    return render_template('dashboard.html', datasets=data)

@app.route('/upload', methods=['GET','POST'])
def upload():
    if request.method == 'POST':
        title = request.form['title']
        department = request.form['department']
        file = request.files['file']

        file.save(os.path.join(app.config['UPLOAD_FOLDER'], file.filename))

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO datasets(title, department, filename) VALUES(%s,%s,%s)",
                    (title, department, file.filename))
        mysql.connection.commit()

        return redirect('/dashboard')

    return render_template('upload.html')

if __name__ == '__main__':
    app.run(debug=True)
