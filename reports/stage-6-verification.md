# Stage 6 — Fondasi web dan persiapan Vercel

Fondasi web dan pengujian HTTP lokal telah dilaksanakan. Verifikasi interaksi browser dan deployment dari commit terbaru masih tertunda, sehingga laporan ini tidak menyatakan keduanya telah lulus.

## Implementasi

- `app/index.py` menyediakan entrypoint Flask untuk Vercel; `vercel.json` menyertakan model MobileNet dalam format ONNX. Aset CSS dan JavaScript berada di `public/static/` dan juga dilayani Flask untuk pengembangan lokal.
- `.vercelignore` mengecualikan dataset, checkpoint PyTorch, arsip lokal, notebook, laporan, pengujian, dan artefak benchmark dari pengiriman CLI. Pengecualian ini tidak menghapus file lokal. Model `stage4_results/mobilenet_v3_small.onnx` dibutuhkan saat runtime web.
- Request dibatasi 4 MiB. Gambar yang melebihi 20 juta piksel ditolak sebelum didekode penuh. Preview dibatasi 768 × 768 piksel, dikodekan ulang sebagai JPEG, dan memiliki batas byte agar respons tidak membesar seiring ukuran unggahan. Gambar diproses dalam memori.

## Verifikasi lokal

- Enam unit test lulus, termasuk entrypoint, CSS/JS lokal, unggahan valid, ekstensi dan gambar tidak valid, batas request, gambar berdimensi berlebihan, serta PNG acak lebih dari 3 MiB yang menghasilkan respons di bawah 4 MiB.
- Server Flask lokal dijalankan; `GET /`, `GET /static/style.css`, `GET /static/script.js`, dan `POST /` dengan gambar sintetis menghasilkan HTTP 200. Respons POST memuat prediksi dan preview JPEG. Server kemudian dihentikan.
- `vercel.json` diparsing sebagai JSON dan path checkpoint serta aset statis diperiksa secara lokal. Dataset mentah dan final tetap ada.

Pengujian lokal awal memakai lingkungan PyTorch Conda yang tersedia dan Flask dari instalasi Python lain. Ini bukan instalasi bersih Windows. Browser visual belum diperiksa karena kontrol browser Windows pada sesi sebelumnya tidak mendukung penegakan kebijakan URL.

## Preview Vercel

Dengan persetujuan pengguna, preview dibuat dari file lokal melalui Vercel CLI pada proyek `trash-classification-system-v`; tidak ada push GitHub maupun promosi production. URL: https://trash-classification-system-lr9vwz7xe-monarch113s-projects.vercel.app. Preview memakai Vercel Authentication dan tidak otomatis terbuka untuk publik.

Pemeriksaan CLI sebelum upload menunjukkan dataset dan isi arsip lokal dikecualikan. Build menggunakan Python 3.12 dan menyelesaikan deployment dengan status READY. Dependensi web menggunakan wheel PyTorch CPU resmi; opsi Large Functions beta diberikan khusus untuk deployment preview karena function melampaui batas standar. Pengaturan tersebut belum divalidasi untuk deployment berikutnya atau production.

Melalui autentikasi Vercel, halaman utama dan CSS merespons HTTP 200. POST dengan gambar sintetis juga merespons 200 dan menampilkan kelas prediksi, skor yang ditandai belum terkalibrasi, serta preview JPEG. Ini adalah pengujian HTTP, bukan pengujian visual browser atau penilaian akurasi model. CLI otomatis membuat satu automation bypass untuk pengujian; kunci tersebut kemudian dicabut dan SSO tetap aktif.

## Verifikasi ulang lokal

- Model ONNX diekspor dari checkpoint PyTorch yang sama. Perbandingan pada 12 gambar lokal menghasilkan preprocessing identik, kelas teratas sama, dan selisih skor maksimum sekitar 0,0000045. Ini bukan evaluasi akurasi lapangan.
- Deployment Git terakhir yang diperiksa gagal karena bundle 793,90 MB melebihi batas 500 MB. Runtime web diganti ke ONNX Runtime agar lebih kecil, tetapi ukuran bundle dan deployment Vercel untuk perubahan ini belum diverifikasi.
- Tujuh tes aplikasi dan pipeline lulus, termasuk perbandingan output ONNX dan PyTorch pada tiga ukuran gambar sintetis. Build Docker ONNX berhasil, dan GET serta POST gambar pada container menghasilkan HTTP 200. Direktori dependensi dalam image berukuran sekitar 196 MiB; ukuran ini bukan ukuran bundle Vercel.

- `python -m unittest discover -s tests -v` lulus enam tes aplikasi dan pipeline menggunakan lingkungan Conda yang tersedia dan Flask dari direktori lokal proyek. Beberapa `ResourceWarning` muncul saat pengujian; hasil tes tetap lulus.
- Server lokal merespons HTTP 200 untuk permintaan halaman dan POST gambar plastik dari dataset. Ini membuktikan respons HTTP, bukan ketepatan klasifikasi atau interaksi browser.
- Docker build berhasil menggunakan dependensi dari `requirements.txt`. Setelah konfigurasi `CMD` diperbaiki, build ulang berhasil tanpa peringatan tersebut. Container sementara menggunakan `PORT=7861`, merespons HTTP 200 untuk GET halaman dan POST gambar dataset, lalu dihentikan.
- Kontrol browser otomatis tidak tersedia pada sesi verifikasi ini. Drag-and-drop, paste gambar, tampilan desktop dan mobile, serta aksesibilitas browser masih memerlukan pengujian langsung.

## Hal yang belum terbukti

Instalasi bersih lokal di Windows, tampilan browser, ukuran bundle Vercel, cold start, dan konsumsi memori belum divalidasi. Preview sebelumnya belum membuktikan deployment dari commit terkini dan belum dipromosikan ke production. Sumber dan lisensi dataset, kalibrasi skor, gambar di luar kelas, dan evaluasi lapangan independen masih perlu ditangani sebelum penggunaan nyata.

Referensi: https://vercel.com/docs/frameworks/backend/flask dan https://vercel.com/docs/functions/limitations.
