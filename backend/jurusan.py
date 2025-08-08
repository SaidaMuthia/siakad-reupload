from flask import Blueprint, render_template, url_for, request, jsonify, redirect, flash, session
from backend.db import db, get_all_collection
from firebase_admin import firestore
from backend.auth import login_required

jurusanapp = Blueprint('jurusanapp', __name__)

@jurusanapp.route('/jurusan/', methods=['GET', 'POST'])
@login_required
def jurusan():
    if request.method == 'POST':
        data = {
            'nama_jurusan' : request.form['nama_jurusan']
        }

        db.collection('jurusan').document().set(data, merge=True)
        flash('Berhasilkan menambahkan data', 'success')
        return redirect(url_for('jurusanapp.jurusan'))
    
    # docs = db.collection('jurusan').get()
    # data = []
    # for doc in docs:
    #     use = doc.to_dict()
    #     use['id'] = doc.id
    #     data.append(use)
    data = get_all_collection('jurusan', orderBy='nama_jurusan', direction=firestore.Query.ASCENDING)

    return render_template('jurusan.html', data=data)

@jurusanapp.route('/jurusan/hapus/<uid>')
@login_required
def hapus_jurusan(uid):
    data = db.collection('jurusan').document(uid).delete()
    flash('Berhasil menghapus data', 'success')
    return redirect(url_for('jurusanapp.jurusan'))