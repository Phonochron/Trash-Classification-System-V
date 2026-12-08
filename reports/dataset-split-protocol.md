> **Koreksi:** Split heuristik pada laporan ini tidak final dan tidak direkomendasikan untuk benchmark. Lihat [review dan koreksi](duplicate-review-corrections.md).

# Rancangan split dan persiapan evaluasi

## Cakupan sementara

Baseline menggunakan hanya `dataset/garbage_classification`. Enam kelas mengikuti pemetaan model lama: cardboard, glass (brown/green/white-glass), metal, paper, plastic dan trash. Battery, biological, clothes dan shoes dikecualikan, bukan dipetakan ke trash. Ini keputusan baseline sementara untuk perbandingan terkontrol, bukan keputusan taksonomi produk. `trash` adalah label sumber dan bukan petunjuk aman untuk membuang semua objek lain; baterai dan objek di luar cakupan tidak boleh dipastikan sebagai trash.

## Prosedur

`scripts/prepare_dataset_split.py` membangun manifest dari file sumber tanpa mengubah gambar. Ia menghitung SHA-256 dan dHash 64-bit dari gambar grayscale setelah EXIF transpose. File dengan SHA identik atau jarak Hamming dHash <= 3 dihubungkan menjadi komponen. Semua anggota komponen yang memiliki lebih dari satu label target dikecualikan sementara sebagai `excluded_conflict` untuk review; tidak ada penghapusan atau relabeling. Heuristik ini tidak menjamin kemiripan visual atau ketidakmiripan: false positive, false negative, dan rantai koneksi dapat terjadi. Komponen konflik terbesar berisi 85 dan 72 gambar; tinjau sebelum menjadikannya dasar final.

Sisanya dibagi berdasarkan grup dengan StratifiedGroupKFold, seed 42, lima fold untuk test, lalu empat fold pada sisanya untuk validation. Proporsi mendekati 60/20/20; stratifikasi grup tidak menjamin persentase tepat. Manifest berisi path relatif, label sumber dan target, SHA-256, dHash, group_id dan split. Jangan melihat atau menggunakan test untuk memilih model, fitur, threshold, atau hyperparameter. Train/validation digunakan selama pengembangan dan test untuk evaluasi akhir. Data lapangan independen tetap dibutuhkan.

| Split | Cardboard | Glass | Metal | Paper | Plastic | Trash | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Train | 526 | 1120 | 455 | 616 | 507 | 367 | 3591 |
| Validation | 167 | 409 | 148 | 212 | 154 | 116 | 1206 |
| Test | 183 | 358 | 157 | 194 | 167 | 141 | 1200 |
| Excluded conflict | 15 | 124 | 9 | 28 | 37 | 73 | 286 |

Total 6.283 file, termasuk 286 file dalam 27 komponen konflik. Tidak ada grup atau SHA-256 yang tersebar di lebih dari satu split. Dua eksekusi menghasilkan manifest SHA-256 `ba67e67bf77b3979b3855a1d0ca115e8ba11aa67e3a67764e4aec1a5c4f75e53`. Hasil diverifikasi dengan Python 3.11, numpy 1.26.4, Pillow 10.4.0 dan scikit-learn 1.4.2; perubahan library atau dataset dapat mengubah hasil.

## Penggunaan

Dari root project dengan dependensi pada `requirements-data.txt`:

```powershell
python scripts/prepare_dataset_split.py
```

Script menulis ulang `reports/initial_split/manifest.csv` dan `summary.json`. Simpan manifest yang sudah dipakai untuk eksperimen sebagai acuan; jangan regenerasi sesudah model dibandingkan tanpa mencatat perubahan data atau versi. Pemilihan threshold kemiripan ini belum divalidasi manual, sehingga split berstatus provisional. Lihat `excluded_conflict` dalam manifest dan review komponen besar serta label konflik sebelum membekukan split. Hindari augmentasi sebelum split; augmentasi dan class weighting dihitung dari train saja. Sumber dan lisensi dataset serta pengujian pada kondisi nyata masih perlu diverifikasi.
