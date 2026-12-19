import os
import sqlite3
import psycopg2
from flask import Flask, render_template, request, redirect, session

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__,
            template_folder=os.path.join(BASE_DIR, 'templates'),
            static_folder=os.path.join(BASE_DIR, 'static'))

app.secret_key = os.environ.get('SECRET_KEY', 'portfolio_secret_key_change_this')
ADMIN_USER = "admin"
ADMIN_PASS = os.environ.get('ADMIN_PASS', 'Mohit282510')

# Render से क्लाउड डेटाबेस का लिंक लें
DATABASE_URL = os.environ.get('DATABASE_URL')

def get_db():
    if DATABASE_URL:
        return psycopg2.connect(DATABASE_URL)
    return sqlite3.connect(os.path.join(BASE_DIR, 'portfolio.db'))

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    if DATABASE_URL:
        # PostgreSQL (Cloud) के लिए टेबल
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                tech TEXT NOT NULL,
                description TEXT NOT NULL,
                live_link TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id SERIAL PRIMARY KEY,
                sender_name TEXT NOT NULL,
                email TEXT NOT NULL,
                message TEXT NOT NULL
            )
        ''')
    else:
        # Local SQLite के लिए टेबल
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                tech TEXT NOT NULL,
                description TEXT NOT NULL,
                live_link TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_name TEXT NOT NULL,
                email TEXT NOT NULL,
                message TEXT NOT NULL
            )
        ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/', methods=['GET', 'POST'])
def home():
    conn = get_db()
    cursor = conn.cursor()
    placeholder = '%s' if DATABASE_URL else '?'
    
    msg_sent = False
    if request.method == 'POST':
        cursor.execute(f"INSERT INTO messages (sender_name, email, message) VALUES ({placeholder}, {placeholder}, {placeholder})",
                       (request.form['name'], request.form['email'], request.form['message']))
        conn.commit()
        msg_sent = True

    cursor.execute("SELECT * FROM projects ORDER BY id DESC")
    projects = cursor.fetchall()
    conn.close()
    return render_template('index.html', projects=projects, msg_sent=msg_sent)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form['username'].strip().lower() == ADMIN_USER and request.form['password'].strip() == ADMIN_PASS:
            session['admin'] = True
            return redirect('/admin')
        error = "गलत यूज़रनेम या पासवर्ड!"
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect('/')

@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    if not session.get('admin'):
        return redirect('/login')
        
    conn = get_db()
    cursor = conn.cursor()
    placeholder = '%s' if DATABASE_URL else '?'
    
    if request.method == 'POST':
        cursor.execute(f"INSERT INTO projects (title, tech, description, live_link) VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder})",
                       (request.form['title'], request.form['tech'], request.form['description'], request.form['live_link']))
        conn.commit()
        conn.close()
        return redirect('/admin')

    cursor.execute("SELECT * FROM projects ORDER BY id DESC")
    projects = cursor.fetchall()
    cursor.execute("SELECT * FROM messages ORDER BY id DESC")
    messages = cursor.fetchall()
    conn.close()
    return render_template('admin.html', projects=projects, messages=messages)

@app.route('/delete_project/<int:pid>')
def delete_project(pid):
    if not session.get('admin'):
        return redirect('/login')
    conn = get_db()
    cursor = conn.cursor()
    placeholder = '%s' if DATABASE_URL else '?'
    cursor.execute(f"DELETE FROM projects WHERE id = {placeholder}", (pid,))
    conn.commit()
    conn.close()
    return redirect('/admin')

if __name__ == '__main__':
    app.run(debug=True)

