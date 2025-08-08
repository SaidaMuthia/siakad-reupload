from flask import Blueprint, render_template, url_for, request, jsonify, redirect, flash, session
from backend.db import db, get_all_collection
from firebase_admin import firestore
from backend.auth import login_required

dosenapp = Blueprint('dosenapp', __name__)

@dosenapp.route('/dosen/')
@login_required
def dosen():
    # docs = db.collection('dosen').get()
    # data = []
    # for doc in docs:
    #     use = doc.to_dict()
    #     use['id'] = doc.id
    #     data.append(use)
    # return jsonify(data)
    # data = get_all_collection('dosen')
    # data = get_all_collection('dosen', orderBy='nama_lengkap', direction=firestore.Query.ASCENDING)
    data = get_all_collection('dosen', orderBy='created_at',direction=firestore.Query.DESCENDING)
    return render_template('dosen/dosen.html', data=data)

@dosenapp.route('/dosen/tambah/', methods=['GET', 'POST'])
@login_required
def tambah_dosen():
    if request.method == 'POST':
        data = {
            'created_at' : firestore.SERVER_TIMESTAMP,
            'nama_lengkap' : request.form['nama_lengkap'],
            'nip_nidn' : request.form['nip_nidn'],
            'tanggal_lahir' : request.form['tanggal_lahir'],
            'jenis_kelamin' : request.form['jenis_kelamin'],
            'jurusan' : request.form['jurusan'],
            'is_active': True
        }

        if 'foto_profil' in request.files and request.files['foto_profil']:
            image = request.files['foto_profil']
            filename = image.filename

            ALLOWED_EXTENSIONS = ['jpg', 'png', 'jpeg', 'webp']
            ext = filename.rsplit('.', 1)[1].lower()

            if ext in ALLOWED_EXTENSIONS:
                image.save(f'static/uploads/{filename}')
                data['foto_profil'] = filename 
                data['url_foto'] = f'/uploads/{filename}'
            else:
                flash('Format file tidak diperbolehkan', 'danger')
                return redirect(url_for('dosenapp.dosen'))
            
        db.collection('dosen').document().set(data, merge=True)

        flash('Berhasilkan menambahkan data', 'success')

        return redirect(url_for('dosenapp.dosen'))
    
    # docs = db.collection('jurusan').get()
    # jurusan = []
    # for doc in docs:
    #     use = doc.to_dict()
    #     use['id'] = doc.id
    #     jurusan.append(use)
    jurusan = get_all_collection('jurusan')
    return render_template('dosen/tambah_dosen.html', jurusan=jurusan)

@dosenapp.route('/dosen/lihat/<uid>/')
@login_required
def lihat_dosen(uid):
    data = db.collection('dosen').document(uid).get().to_dict()
    return render_template('dosen/lihat_dosen.html', data=data)

@dosenapp.route('/dosen/edit/<uid>/', methods=['GET', 'POST'])
@login_required
def edit_dosen(uid):
    if request.method == 'POST':
        data = {
            'nama_lengkap' : request.form['nama_lengkap'],
            'nip_nidn' : request.form['nip_nidn'],
            'tanggal_lahir' : request.form['tanggal_lahir'],
            'jenis_kelamin' : request.form['jenis_kelamin'],
            'jurusan' : request.form['jurusan'],
            'is_active': True
        }

        db.collection('dosen').document(uid).set(data, merge=True)

        flash('Berhasilkan mengedit data', 'success')

        return redirect(url_for('dosenapp.dosen'))
    
    # docs = db.collection('jurusan').get()
    # jurusan = []
    # for doc in docs:
    #     use = doc.to_dict()
    #     use['id'] = doc.id
    #     jurusan.append(use)
    jurusan = get_all_collection('jurusan')

    data = db.collection('dosen').document(uid).get().to_dict()
    return render_template('dosen/edit_dosen.html', data=data, jurusan=jurusan)

@dosenapp.route('/dosen/hapus/<uid>/')
@login_required
def hapus_dosen(uid): 
    data = db.collection('dosen').document(uid).delete()
    flash('Berhasil menghapus data', 'success')
    return redirect(url_for('dosenapp.dosen'))