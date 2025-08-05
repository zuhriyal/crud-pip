from flask import Flask, render_template, request, redirect, url_for, session
from database import get_db_connection, init_db


app = Flask(__name__)
app.secret_key = 'dummy-secret'

# Dummy akun
USERNAME = 'admin'
PASSWORD = 'admin123'

@app.route('/')
def index():
    return redirect(url_for('login'))
    
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form['username'] == USERNAME and request.form['password'] == PASSWORD:
            session['user'] = USERNAME
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error="Username atau password salah.")
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    user_data = conn.execute('SELECT * FROM users').fetchall()
    conn.close()

    return render_template('dashboard.html', username=session['user'], users=user_data)
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))


@app.route('/create-user', methods=['GET', 'POST'])
def create_user():
    if 'user' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        nama = request.form['nama']
        umur = request.form['umur']
        pekerjaan = request.form['pekerjaan']
        alamat = request.form['alamat']

        conn = get_db_connection()
        conn.execute(
            'INSERT INTO users (nama, umur, pekerjaan, alamat) VALUES (?, ?, ?, ?)',
            (nama, umur, pekerjaan, alamat)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('dashboard'))

    return render_template('create_user.html')

@app.route('/edit-user/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    if 'user' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()

    if not user:
        conn.close()
        return 'User tidak ditemukan.', 404

    if request.method == 'POST':
        nama = request.form['nama']
        umur = request.form['umur']
        pekerjaan = request.form['pekerjaan']
        alamat = request.form['alamat']

        conn.execute(
            'UPDATE users SET nama = ?, umur = ?, pekerjaan = ?, alamat = ? WHERE id = ?',
            (nama, umur, pekerjaan, alamat, user_id)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('dashboard'))

    conn.close()
    return render_template('edit_user.html', user=user)

@app.route('/delete-user/<int:user_id>')
def delete_user(user_id):
    if 'user' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
    conn.commit()
    conn.close()

    return redirect(url_for('dashboard'))
if __name__ == '__main__':
    init_db() 
app.run(debug=True, port=5001)
