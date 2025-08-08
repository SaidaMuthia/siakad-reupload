from flask import Flask, render_template, url_for, request, jsonify, redirect, flash, session
from backend.db import db, get_all_collection
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from firebase_admin import firestore

from backend.mahasiswa import mahasiswaapp
from backend.dosen import dosenapp
from backend.jurusan import jurusanapp
from backend.auth import authapp, login_required

app = Flask(__name__, static_folder='static', static_url_path='')
app.secret_key = 'zxcvbnm1234567890'

app.register_blueprint(mahasiswaapp)
app.register_blueprint(dosenapp)
app.register_blueprint(jurusanapp)
app.register_blueprint(authapp)

@app.route('/')
@login_required
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True, port=1111)