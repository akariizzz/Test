from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import uuid

app = Flask(__name__)
app.secret_key = "pink_magic_key"

# Admin Credentials
ADMIN_USER = "admin"
ADMIN_PASS = "pink123"

# --- DATABASE SETUP ---
def init_db():
    # This creates the database.db file automatically
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS tickets 
                      (id TEXT, email TEXT, topic TEXT, message TEXT)''')
    conn.commit()
    conn.close()

init_db()

# --- USER SIDE ---
@app.route('/')
def index():
    return render_template('user.html')

@app.route('/submit', methods=['POST'])
def submit_ticket():
    ticket_id = str(uuid.uuid4())[:8].upper()
    email = request.form.get('email')
    topic = request.form.get('topic')
    message = request.form.get('message')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO tickets (id, email, topic, message) VALUES (?, ?, ?, ?)", 
                   (ticket_id, email, topic, message))
    conn.commit()
    conn.close()
    
    return f"<body style='background:#FFF0F5;font-family:cursive;text-align:center;padding-top:50px;'><h2>✨ Sent! Ticket #{ticket_id} 🌸</h2><a href='/'>Go Back</a></body>"

# --- ADMIN LOGIN ---
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        user = request.form.get('username')
        pw = request.form.get('password')
        if user == ADMIN_USER and pw == ADMIN_PASS:
            session['logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Wrong password! 🎀")
    return render_template('login.html')

# --- ADMIN DASHBOARD ---
@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('admin_login'))
    
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tickets")
    rows = cursor.fetchall()
    conn.close()
    
    tickets = [{'id': r[0], 'email': r[1], 'topic': r[2], 'message': r[3]} for r in rows]
    return render_template('dashboard.html', tickets=tickets)

# --- DELETE TICKETS ---
@app.route('/delete/<ticket_id>')
def delete_ticket(ticket_id):
    if not session.get('logged_in'):
        return redirect(url_for('admin_login'))
        
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('admin_login'))

if __name__ == '__main__':
    print("\n--- 🌸 PINK SERVER IS STARTING! 🌸 ---")
    print("User Page: http://127.0.0.1:5000")
    print("Admin Page: http://127.0.0.1:5000/admin/login")
    app.run(debug=True)