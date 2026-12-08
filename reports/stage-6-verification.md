# Stage 6 — Fondasi web dan persiapan Vercel

## Implementasi

- `app/index.py` menyediakan entrypoint Flask untuk Vercel; `vercel.json` meminta checkpoint MobileNet disertakan dalam function. Aset CSS dan JavaScript berada di `public/static/`, mengikuti struktur aset statis Vercel, dan juga dilayani Flask untuk pengembangan lokal.
- `.vercelignore` mengecualikan dataset, arsip lokal, notebook, laporan, pengujian, dan artefak benchmark dari pengiriman CLI. Pengecualian ini tidak menghapus file lokal. Checkpoint `stage4_results/mobilenet_v3_small.pt` tetap dibutuhkan saat runtime.
- Request dibatasi 4 MiB. Gambar yang melebihi 20 juta piksel ditolak sebelum didekode penuh. Preview dibatasi 768 × 768 piksel, dikodekan ulang sebagai JPEG, dan memiliki batas byte agar respons tidak membesar seiring ukuran unggahan. Gambar diproses dalam memori.

## Verifikasi lokal

- Enam unit test lulus, termasuk entrypoint, CSS/JS lokal, unggahan valid, ekstensi dan gambar tidak valid, batas request, gambar berdimensi berlebihan, serta PNG acak lebih dari 3 MiB yang menghasilkan respons di bawah 4 MiB.
- Server Flask lokal dijalankan; `GET /`, `GET /static/style.css`, `GET /static/script.js`, dan `POST /` dengan gambar sintetis menghasilkan HTTP 200. Respons POST memuat prediksi dan preview JPEG. Server kemudian dihentikan.
- `vercel.json` diparsing sebagai JSON dan path checkpoint serta aset statis diperiksa secara lokal. Dataset mentah dan final tetap ada.

Pengujian lokal memakai lingkungan PyTorch Conda yang tersedia dan Flask dari instalasi Python lain. Ini bukan instalasi bersih. Docker build belum dijalankan karena Docker daemon tidak tersedia. Browser visual belum diperiksa karena kontrol browser Windows pada sesi sebelumnya tidak mendukung penegakan kebijakan URL.

## Hal yang belum terbukti

## Preview Vercel

Dengan persetujuan pengguna, preview dibuat dari file lokal melalui Vercel CLI pada proyek `trash-classification-system-v`; tidak ada push GitHub maupun promosi production. URL: https://trash-classification-system-lr9vwz7xe-monarch113s-projects.vercel.app. Preview memakai Vercel Authentication dan tidak otomatis terbuka untuk publik.

Pemeriksaan CLI sebelum upload menunjukkan dataset dan isi arsip lokal dikecualikan. Build menggunakan Python 3.12 dan menyelesaikan deployment dengan status READY. Dependensi web menggunakan wheel PyTorch CPU resmi; opsi Large Functions beta diberikan khusus untuk deployment preview karena function melampaui batas standar. Pengaturan tersebut belum divalidasi untuk deployment berikutnya atau production.

Melalui autentikasi Vercel, halaman utama dan CSS merespons HTTP 200. POST dengan gambar sintetis juga merespons 200 dan menampilkan kelas prediksi, skor yang ditandai belum terkalibrasi, serta preview JPEG. Ini adalah pengujian HTTP, bukan pengujian visual browser atau penilaian akurasi model. CLI otomatis membuat satu automation bypass untuk pengujian; kunci tersebut kemudian dicabut dan SSO tetap aktif.

## Hal yang belum terbukti

Instalasi bersih lokal, Docker build, tampilan browser, ukuran bundle terukur, cold start, dan konsumsi memori belum divalidasi. Preview belum dipromosikan ke production. Sumber dan lisensi dataset, kalibrasi skor, gambar di luar kelas, dan evaluasi lapangan independen masih perlu ditangani sebelum penggunaan nyata.

Referensi: https://vercel.com/docs/frameworks/backend/flask dan https://vercel.com/docs/functions/limitations.
