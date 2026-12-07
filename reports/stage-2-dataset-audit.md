# Stage 2 — Audit dataset

Audit read-only pada dataset lokal. Notebook: `notebooks/01_dataset_exploration.ipynb`. Audit dilaksanakan menggunakan Python 3.11, Pillow, pandas, nbformat dan nbclient; kernel memerlukan ipykernel.

## Hasil

Dataset mentah terdiri atas 15.515 file dalam 12 kelas; dataset final terdiri atas 15.515 file dalam enam kelas. Semua file di kedua folder berhasil diverifikasi dan didekode menggunakan Pillow. Seluruh nama file memakai ekstensi `.jpg`, tetapi pada masing-masing dataset 34 file sebenarnya berformat PNG. Ukuran yang paling sering adalah 400×533, 512×384 dan 225×225 piksel.

Setiap dataset memiliki 18 kelompok duplikat SHA-256, dengan 19 salinan tambahan. Tiga kelompok memuat label berbeda: satu metal/white-glass dan dua plastic/white-glass. Hasil ini hanya mencakup file identik secara byte; near-duplicate dan label salah lain belum diperiksa. Untuk split berikutnya, kelompokkan duplikat terlebih dahulu dan tinjau konflik label; jangan hapus file otomatis.

Seluruh hash unik dalam dataset final memiliki pasangan di dataset mentah. Berdasarkan nama dan kecocokan isi, final/trash mencakup battery (945 file), biological (985), clothes (5.325), shoes (1.977), serta trash (697). Pemetaan ini berbeda dari `prepare_dataset.py` dan pilihan input mentah pada `train_model.py`. Jumlah hash unik tidak selalu sama dengan jumlah file karena terdapat duplikat. Output tabel lintas kelas pada notebook dapat memuat pasangan tambahan karena satu hash yang sama ada di beberapa label; itu bukan bukti perubahan label yang disengaja.

## Sumber dan batasan

Kandidat sumber adalah Kaggle `mostafaabla/garbage-classification`: https://www.kaggle.com/datasets/mostafaabla/garbage-classification . Nama kelas dan jumlah per kelas sesuai dengan dataset lokal (lihat juga https://github.com/Alight09004/waste-image-classification), tetapi asal dan lisensi file lokal belum diverifikasi. Halaman sumber menyatakan data digabung dari berbagai sumber, sehingga ketentuan penggunaan perlu diperiksa sebelum publikasi atau penggunaan nyata.

Tidak dilakukan analisis near-duplicate, pemeriksaan manual seluruh label, training, evaluasi model, atau perubahan pada gambar. Keputusan enam versus dua belas kelas dan arti operasional `trash` masih terbuka. Pisahkan baterai dari saran pembuangan umum sampai kategori dan panduan penanganan disepakati.

## Tindak lanjut Stage 3

1. Tetapkan taksonomi kelas berdasarkan kebutuhan pengguna dan kemampuan dataset, termasuk perlakuan baterai dan limbah biologis.
2. Selidiki tiga konflik label dan near-duplicate sebelum membuat split berdasarkan grup.
3. Simpan manifest data dan split train/validation/test dengan seed, sumber, dan versi yang jelas; jangan menggabungkan salinan mentah dan final sebagai sampel baru.
4. Gunakan split yang sama untuk semua model, terapkan augmentasi hanya pada train, dan simpan test sebagai evaluasi akhir.
5. Pisahkan data foto lapangan yang independen untuk mengukur generalisasi; jangan mengklaim kesiapan penggunaan nyata hanya dari test dataset ini.
