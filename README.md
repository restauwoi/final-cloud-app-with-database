# OnlineCourse — Ujian Kursus Django

Proyek akhir IBM untuk menambahkan ujian dan penilaian ke aplikasi kursus daring. Pengelola dapat menambah soal dari halaman pelajaran dan mengedit pilihan jawaban dari halaman soal di Django Admin. Peserta yang sudah terdaftar pada kursus dapat menjawab soal dan melihat skor serta tinjauan jawaban.

## Jalankan secara lokal

Gunakan Python 3.11 atau versi yang kompatibel dengan Django 5.2.

```sh
python -m venv .venv
# Aktifkan virtual environment sesuai sistem operasi.
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

- Buka `http://127.0.0.1:8000/admin/` untuk mengelola data.
- Buka `http://127.0.0.1:8000/onlinecourse/` untuk melihat katalog. Masuk, buka **Django Fundamentals**, lalu daftar ke kursus untuk mengikuti ujian.
- Satu soal mendapat poin penuh jika peserta memilih seluruh jawaban benar tanpa memilih jawaban salah. Ambang lulus ujian aplikasi adalah 80%.

Jalankan `python manage.py check` dan `python manage.py test` untuk memeriksa konfigurasi dan alur penilaian.

## URL pengumpulan

| Pertanyaan | Jenis jawaban | URL GitHub lengkap |
| --- | --- | --- |
| 1 | Salin URL | <https://github.com/restauwoi/final-cloud-app-with-database/blob/master/onlinecourse/models.py> |
| 2 | Salin URL | <https://github.com/restauwoi/final-cloud-app-with-database/blob/master/onlinecourse/admin.py> |
| 3 | Unduh PNG lalu unggah | <https://github.com/restauwoi/final-cloud-app-with-database/blob/master/evidence/03-admin-site.png> |
| 4 | Salin URL | <https://github.com/restauwoi/final-cloud-app-with-database/blob/master/onlinecourse/templates/onlinecourse/course_details_bootstrap.html> |
| 5 | Salin URL | <https://github.com/restauwoi/final-cloud-app-with-database/blob/master/onlinecourse/views.py> |
| 6 | Salin URL | <https://github.com/restauwoi/final-cloud-app-with-database/blob/master/onlinecourse/urls.py> |
| 7 | Unduh PNG lalu unggah | <https://github.com/restauwoi/final-cloud-app-with-database/blob/master/evidence/07-final.png> |

Panduan jawaban lengkap tersedia di <https://github.com/restauwoi/final-cloud-app-with-database/blob/master/JAWABAN.md>.
