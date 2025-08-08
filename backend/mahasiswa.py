from flask import Blueprint, render_template, url_for, request, jsonify, redirect, flash, session
from backend.db import db, get_all_collection
from firebase_admin import firestore
from backend.auth import login_required

mahasiswaapp = Blueprint('mahasiswaapp', __name__)

@mahasiswaapp.route('/mahasiswa/')
@login_required
def mahasiswa():
    # docs = db.collection('mahasiswa').get()
    # data = []
    # for doc in docs:
        # Konversi data snapshot ke dictionary dengan menggunakan method .to_dict()
        # Data yg diberikan dari firebase itu selalu snapshot makanya jgn lupa utk convert dlu
        # use = doc.to_dict()
        # use['id'] = doc.id
        # data.append(use)
    # return jsonify(data)
    # data = get_all_collection('mahasiswa')
    # data = get_all_collection('mahasiswa', orderBy='nama_lengkap', direction=firestore.Query.ASCENDING)
    data = get_all_collection('mahasiswa', orderBy='created_at', direction=firestore.Query.DESCENDING)
    return render_template('mahasiswa/mahasiswa.html', data=data)

@mahasiswaapp.route('/mahasiswa/tambah/', methods=['GET', 'POST'])
@login_required
def tambah_mahasiswa():
    if request.method == 'POST':
        # simpan data dari form ke dalam variable "data"
        data = {
            'created_at' : firestore.SERVER_TIMESTAMP,
            'nama_lengkap' : request.form['nama_lengkap'],
            'nim' : request.form['nim'],
            'tanggal_lahir' : request.form['tanggal_lahir'],
            'jenis_kelamin' : request.form['jenis_kelamin'],
            'jurusan' : request.form['jurusan'],
            'is_active' : True
        }

        # kirim data ke dalam database
        # proses mengirim data ke firestore
        # db.collection('mahasiswa').add(data)

        # Bedanya add dan set itu terletak pada kemampuan utk custom ID (set) dan tidak (add)

        # Set digunakan utk menambah/menggabungkan/menimpa data di firestore
        # klo .document kosong itu berarti auto genereate ID di firebase
        # klo .document diisi berarti pakai custom ID; misalnya (['nim'])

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
                return redirect(url_for('mahasiswaapp.mahasiswa'))

        # Di sini setnya utk menambah/menggabungkan/menimpa data di firestore
        db.collection('mahasiswa').document().set(data, merge=True)

        flash('Berhasil menambahkan data', 'success')

        # kembali ke halaman mahasiswa
        return redirect(url_for('mahasiswaapp.mahasiswa'))

        # return jsonify(request.form)

    # docs = db.collection('jurusan').get()
    # jurusan = []
    # for doc in docs:
    #     use = doc.to_dict()
    #     use['id'] = doc.id
    #     jurusan.append(use)
    jurusan = get_all_collection('jurusan')
    return render_template('mahasiswa/tambah_mahasiswa.html', jurusan=jurusan)

# GETnya mirip dgn lihat, POSTnya mirip dgn tambah???
@mahasiswaapp.route('/mahasiswa/lihat/<uid>/')
@login_required
def lihat_mahasiswa(uid):
    # mengambil data di database
    data = db.collection('mahasiswa').document(uid).get().to_dict()
    # return jsonify(data)
    return render_template('mahasiswa/lihat_mahasiswa.html', data=data)

@mahasiswaapp.route('/mahasiswa/edit/<uid>/', methods=['GET', 'POST'])
@login_required
def edit_mahasiswa(uid):
    if request.method == 'POST':
        # simpan data dari form ke dalam variable "data"
        data = {
            'nama_lengkap' : request.form['nama_lengkap'],
            'nim' : request.form['nim'],
            'tanggal_lahir' : request.form['tanggal_lahir'],
            'jenis_kelamin' : request.form['jenis_kelamin'],
            'jurusan' : request.form['jurusan'],
            'is_active' : True
        }
    
        # Di sini setnya utk menggabungkan/menimpa data di firestore
        db.collection('mahasiswa').document(uid).set(data, merge=True)

        flash('Berhasil mengedit data', 'success')

        # kembali ke halaman mahasiswa
        return redirect(url_for('mahasiswaapp.mahasiswa'))
    
    # docs = db.collection('jurusan').get()
    # jurusan = []
    # for doc in docs:
    #     use = doc.to_dict()
    #     use['id'] = doc.id
    #     jurusan.append(use)
    jurusan = get_all_collection('jurusan')
        
    data = db.collection('mahasiswa').document(uid).get().to_dict()
    return render_template('mahasiswa/edit_mahasiswa.html', data=data, jurusan=jurusan)

# Mirip dgn konsepnya lihat data
@mahasiswaapp.route('/mahasiswa/hapus/<uid>/')
@login_required
def hapus_mahasiswa(uid):
    db.collection('mahasiswa').document(uid).delete()
    flash('Berhasil menghapus data', 'success')
    return redirect(url_for('mahasiswaapp.mahasiswa'))