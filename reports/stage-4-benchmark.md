# Stage 4 — Benchmark awal

## Protokol

Manifest `reports/stage3_review/manifest.csv` SHA-256 `78c45c3b8ce4dbbe8a56df37d8947272040440782fd25ab740312d5b344e21aa`. Sebelum training, SHA-256 seluruh 6.283 file diverifikasi; tidak ada file hilang atau berbeda. Train 3.700, validation 1.237, test internal 1.233; 107 gambar uncertain dan 6 konflik label dikeluarkan. Keenam kelas adalah baseline sementara. Test internal telah sebagian dilihat saat review data dan bukan uji eksternal buta.

Model A memakai pipeline fitur proyek (HOG, warna, LBP, bentuk) dan XGBoost berbobot kelas, tanpa augmentasi atau test-time augmentation. Dipakai 80 estimator dan max_bin 128; konfigurasi awal proyek 450 dan 256 dihentikan sebelum selesai karena waktu, sehingga model ini bukan reproduksi penuh model lama. Waktu ekstraksi train sekitar 31 detik dan validation 10,5 detik; training XGBoost 115,26 detik pada CPU.

Model B memakai MobileNetV3 Small pretrained ImageNet resmi torchvision, fitur dibekukan, classifier dilatih enam epoch pada GPU RTX 4060 dengan horizontal flip dan weighted cross-entropy. Epoch terbaik dipilih berdasarkan macro F1 validation. Total waktu pelatihan termasuk validasi sekitar 199,9 detik. Training menggunakan perangkat dan konfigurasi yang berbeda, sehingga waktu tidak menunjukkan perbandingan algoritme yang setara.

## Hasil

| Model | Akurasi validation | Macro F1 validation | Ukuran artefak |
|---|---:|---:|---:|
| XGBoost ringan | 75,51% | 74,56% | 1,16 MB |
| MobileNetV3 Small | 92,81% | 92,63% | 6,23 MB |

MobileNet dipilih untuk satu evaluasi test internal berdasarkan macro F1 validation. Pada 1.233 gambar test internal: akurasi 91,48%, macro F1 91,06%. F1 per kelas: cardboard 92,95%; glass 93,26%; metal 89,46%; paper 92,78%; plastic 85,63%; trash 92,31%. Metrik lengkap dan confusion matrix ada di `stage4_results/mobilenet_test.json`.

Pengukuran lokal pada CPU hangat, 50 gambar validation satu per satu termasuk membaca file dan preprocessing: XGBoost median 14,25 ms, p95 15,92 ms; MobileNet median 10,16 ms, p95 12,49 ms (empat thread). XGBoost memakai satu variasi, berbeda dengan 14 variasi pada aplikasi lama. Angka tidak termasuk jaringan, cold start, atau lingkungan Vercel dan bukan pengujian beban; kondisi proses, decoder dan versi library berbeda.

## Reproduksi dan batas

Script eksperimen di `scripts/stage4/`; untuk dijalankan dari root proyek set `TRASH_PROJECT_ROOT` ke root proyek dan `TORCH_HOME` ke folder cache bobot. Script menulis ulang `stage4_results/`, jadi simpan artefak lain sebelum menjalankan ulang. Bobot MobileNet memerlukan akses ke distribusi resmi PyTorch jika belum tersedia. Lingkungan baseline: Python 3.11, numpy 1.26.4, scikit-learn 1.4.2, OpenCV 4.11.0, scikit-image 0.26.0, XGBoost 2.0.3, joblib 1.3.2, Pillow 10.4.0. Lingkungan deep learning: PyTorch 2.11.0+cu128, torchvision 0.26.0+cu128. Hasil dapat berbeda antar perangkat dan versi; manifest memuat path relatif dan hash sumber.

Eksperimen ini membandingkan satu konfigurasi tiap model, bukan pencarian hyperparameter yang menyeluruh. Model pretrained dapat memiliki paparan ke sumber gambar publik yang belum diketahui. Near-duplicate dan asal dataset belum sepenuhnya diverifikasi; 107 gambar dikarantina. Akurasi dari dataset ini tidak membuktikan kesiapan penggunaan nyata. Perlu evaluasi data lapangan independen, kalibrasi confidence, penanganan objek di luar kelas, serta uji runtime Vercel sebelum digunakan untuk saran pembuangan. Model lama dan aplikasi belum diganti.
