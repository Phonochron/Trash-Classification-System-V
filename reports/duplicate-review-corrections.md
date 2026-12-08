> **Pembaruan:** Review 34 kelompok dan manifest lanjutan tersedia di [review keputusan](duplicate-review-decisions.md).

# Koreksi review duplikat dan split

## Kesimpulan

Split sebelumnya belum boleh dibekukan. dHash saja membentuk kelompok yang menyatukan objek berbeda. Contoh yang ditinjau secara visual pada kelompok 85 gambar mencakup kardus dan botol hijau berbeda. Penambahan syarat RGB MAE <= 12 pada thumbnail 32x32 mengurangi jumlah konflik, tetapi review dua kelompok terbesar (69 dan 32 gambar) menunjukkan benda yang jelas berbeda tetap tergabung; latar putih dan koneksi berantai memengaruhi hasil. Kedua heuristik adalah kandidat pencarian, bukan penentu identitas, kebenaran label, atau alasan final menghapus gambar.

## Split exact sebagai pembanding, bukan final

`scripts/prepare_exact_split.py` membaca manifest sebelumnya, menggunakan SHA-256 untuk mengelompokkan file dengan byte identik, mengecualikan kelompok exact dengan label berbeda, lalu membuat split berdasarkan kelompok (seed 42). Hasil: train 3.766, validation 1.253, test 1.258 dan 6 file dikecualikan dalam 3 kelompok konflik. Jumlah total 6.283. Manifest di `reports/exact_duplicate_split/` berisi label dan path relatif; grup exact tidak tersebar antar-split. Ketiga konflik exact tetap perlu adjudikasi, jangan relabel otomatis. SHA membuktikan kesamaan byte saja; tidak mendeteksi crop, resize, kompresi ulang, foto lain dari objek yang sama, atau identitas sumber.

Heuristik yang lebih ketat (dHash <= 3 dan RGB MAE <= 12) menghasilkan 10 komponen konflik, 123 file; dua komponen besar masih jelas berisi objek berbeda. Pada split exact, 34 komponen kandidat kemiripan heuristik melintasi split. Ini bukan hitungan kebocoran yang terbukti; setiap kandidat perlu direview sebelum klaim bebas leakage. Daftar kandidat dan komponen tersedia di `reports/near_duplicate_candidates/manifest.csv`.

## Status dan tindak lanjut

Tidak ada split yang dinyatakan final. Review pasangan kandidat atau gunakan pendekatan lain yang divalidasi manual, pisahkan grup yang benar-benar berhubungan dan buat ulang split sebelum benchmark komparatif final. Simpan catatan keputusan; jangan memilih model dari test. Data lapangan independen dan verifikasi sumber/lisensi tetap diperlukan. Enam kelas hanya baseline sementara; `trash` bukan label universal untuk semua benda, khususnya baterai. Hasil benchmark hanya berlaku untuk taksonomi dan populasi yang diteliti.

Manifest exact diturunkan dari SHA pada manifest sebelumnya, bukan menghitung ulang file. Jika file dataset berubah, validasi seluruh SHA terhadap file atau buat ulang manifest sumber sebelum digunakan. Script menulis ulang output exact. Jangan gabungkan dataset raw dan final sebagai sampel terpisah.
