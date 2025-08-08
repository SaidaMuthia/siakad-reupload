from flask import Blueprint,render_template, url_for, request, jsonify, redirect, flash, session
from backend.db import db, get_all_collection
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from firebase_admin import firestore

authapp = Blueprint('authapp', __name__)

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user' in session:
            return f(*args, **kwargs)
        else:
            flash('Anda harus login', 'danger')
            return redirect(url_for('authapp.login'))
    return wrapper

@authapp.route('/login/', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        flash('Anda telah login', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        # tangkap data dari form
        data = {
            'username' : request.form['username'].strip().lower(),
            'password' : request.form['password']
        }

        # ambil data user dari database
        user  = db.collection('users').document(data['username']).get().to_dict()

        # cek user ada atau tidak
        if user:
            # cek password sama atau tidak
            if check_password_hash(user['password'], data['password']):
                # Simpan data user ke dalam session
                session['user'] = user
                flash('Berhasil Login','success')
                # ke halaman mahasiswa
                return redirect(url_for('index'))
            
            # kembali ke halaman login
            else:
                flash('Password Anda Salah','danger')
                return redirect(url_for('authapp.login'))
        else:
            flash('Username Anda Salah','danger')
            return redirect(url_for('authapp.login'))

        # kembali ke halaman login
    return render_template('login.html')

@authapp.route('/logout/')
@login_required
def logout():
    session.clear()
    flash('Berhasil logout', 'success')
    return redirect(url_for('authapp.login'))

@authapp.route('/register/', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # simpan ke dalam dict data
        data = {
            'nama_lengkap' : request.form['nama_lengkap'],
            'username' : request.form['username'].strip().lower(),
            'is_active' : True
        }
        
        password = request.form['password']
        konf_password = request.form['konf_password']

        # panggil user di database
        user  = db.collection('users').document(data['username']).get().to_dict()

        # Cek password dan konfirmasi password sama atau tidak
        if password != konf_password:
            flash('Password Yang anda masukkan tidak sama', 'danger')
            # kembali ke halaman register
            return redirect(url_for('authapp.register'))
        elif len(password) <= 3:
            flash('Password Harus Lebih dari 3 karakter', 'danger')
            return redirect(url_for('authapp.register'))
        # cek apakah user di database ada atau tidak
        elif user:
            flash('Username Sudah Terdaftar', 'danger')
            return redirect(url_for('authapp.register'))
        else:
            # enskripsi password
            data['password'] = generate_password_hash(password)
            # masukkan data ke dalam database
            db.collection('users').document(data['username']).set(data, merge=True)
            # redirect ke login
            flash('Berhasil Mendaftarkan User', 'success')
            return redirect(url_for('authapp.login'))
    
    return render_template('register.html')