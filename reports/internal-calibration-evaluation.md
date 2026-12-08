# Evaluasi internal dan kalibrasi

Evaluasi ini memakai validation dan test internal dari dataset yang sama dengan eksperimen terdahulu. Hasilnya bukan evaluasi lapangan independen. Sebagian gambar test pernah dilihat ketika review data, dan sumber serta near-duplicate belum sepenuhnya diverifikasi.

## Hasil

| Pengukuran | Validation, 1.237 gambar | Test internal, 1.233 gambar |
|---|---:|---:|
| Akurasi ONNX | 92,81% | 91,40% |
| ECE 10 kelompok, skor asli | 1,97% | 3,72% |
| ECE 10 kelompok, temperature scaling | 1,30% | 2,10% |
| NLL, skor asli | 0,2327 | 0,2804 |
| NLL, temperature scaling | 0,2242 | 0,2629 |
| Prediksi salah dengan skor minimal 90%, skor asli | 17 | 27 |
| Prediksi salah dengan skor minimal 90%, temperature scaling | 11 | 19 |

ECE adalah rata-rata selisih tertimbang antara skor tertinggi dan proporsi prediksi benar di sepuluh kelompok skor. NLL mengukur kualitas probabilitas dan memberi penalti besar pada prediksi yang yakin tetapi salah. Nilai keduanya bergantung pada data dan metode; ECE tidak menjamin kalibrasi untuk setiap kelas atau kelompok pengguna.

Temperature scaling menggunakan nilai 1,27305 yang dipilih dengan meminimalkan NLL pada validation melalui grid tetap. Akurasi dan urutan kelas tidak berubah. Hasil test memberikan pemeriksaan internal tambahan, tetapi test bukan sampel independen dari sumber baru. Kalibrasi ini **belum diterapkan di aplikasi** dan tidak membuat model mampu mendeteksi objek di luar kelas.

Pada test internal, evaluasi ulang PyTorch pada lingkungan saat ini juga menghasilkan akurasi 91,40% dan macro F1 91,00%. Laporan benchmark mencatat akurasi 91,48%, selisih satu prediksi dari 1.233 gambar. Penyebab pastinya belum dipastikan; hasil lama menggunakan lingkungan dan perangkat yang berbeda. Kesamaan agregat evaluasi ulang tidak membuktikan seluruh prediksi ONNX dan PyTorch identik.

## Reproduksi

Pasang dependensi web dan machine learning sesuai README. Dari root proyek, jalankan `python -m scripts.evaluate_calibration`. Script memeriksa SHA-256 gambar validation dan test terhadap manifest, lalu menulis `reports/calibration-metrics.json`. Hapus atau pindahkan laporan keluaran hanya jika ingin menjalankan ulang; script menolak menimpanya.

Hash model, hash manifest, kelompok skor, dan hasil lengkap tersedia di JSON. Pengujian otomatis mencakup perhitungan metrik pada kasus sintetis.

## Yang masih diperlukan

- Kumpulkan foto lapangan baru dengan label yang diperiksa, kondisi pengambilan beragam, serta pemisahan dari gambar training, validation, dan test. Catat asal dan izin penggunaan.
- Uji objek di luar enam kelas secara terpisah. Model tetap memaksakan salah satu kelas dan skor tinggi tidak membuktikan objek termasuk kelas tersebut.
- Evaluasi kalibrasi pada data lapangan sebelum memutuskan apakah temperature scaling layak diterapkan. Jangan memakai batas skor sebagai jaminan keamanan atau akurasi tanpa validasi terpisah.
- Periksa kesalahan per kelas, terutama plastik, dan tetapkan konteks penggunaan sebelum menyajikan saran pemilahan nyata.
