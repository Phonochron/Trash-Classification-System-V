> **Pembaruan:** Aplikasi Flask sekarang telah menggunakan MobileNet; uraian di bawah mencatat status pada akhir Stage 5. Pengujian Vercel tetap belum dilakukan.

# Stage 5 — Pipeline machine learning

Pipeline baru di `trash_classifier/` memakai preprocessing bersama untuk data latih, evaluasi, dan prediksi: EXIF transpose, RGB, resize 256, center crop 224, konversi tensor, dan normalisasi ImageNet. Random horizontal flip hanya berlaku pada training. Model adalah MobileNetV3 Small dengan enam kelas dan urutan yang sama dengan checkpoint Stage 4.

Pipeline ini berdiri terpisah: aplikasi Flask dan model XGBoost lama belum diganti. Checkpoint yang dipakai untuk demonstrasi adalah `stage4_results/mobilenet_v3_small.pt`; tidak ada model baru hasil full training pada Stage 5.

## Persiapan

Gunakan Python 3.11 dan dependensi pada `requirements-stage5.txt`. Pengujian menggunakan PyTorch 2.11.0+cu128 dan torchvision 0.26.0+cu128 di Windows; pemilihan wheel CPU atau CUDA harus sesuai sistem. Dataset lokal mengikuti path relatif di `reports/stage3_review/manifest.csv`. Jalankan perintah dari root proyek.

## Prediksi lokal

```powershell
python -m trash_classifier.predict --checkpoint stage4_results/mobilenet_v3_small.pt --image path/to/image.jpg
```

Output menunjukkan semua kelas dan skor softmax. Skor tersebut belum terkalibrasi dan tidak membuktikan bahwa objek termasuk salah satu kelas. File gambar tidak disimpan oleh pipeline ini.

## Evaluasi dan pelatihan

```powershell
python -m trash_classifier.evaluate --root . --manifest reports/stage3_review/manifest.csv --checkpoint stage4_results/mobilenet_v3_small.pt --split validation --output runs/validation.json
python -m trash_classifier.train --root . --manifest reports/stage3_review/manifest.csv --output-dir runs/train-001 --epochs 6 --device cpu
```

Untuk perangkat yang mendukungnya, `--device cuda` dapat digunakan. Training normal membutuhkan bobot pretrained resmi torchvision apabila belum tersedia dalam cache. Output training harus berupa direktori yang belum ada; laporan evaluasi juga tidak boleh menimpa file yang sudah ada. Hash manifest dan checkpoint serta konfigurasi dicatat pada metadata. Perintah memverifikasi hash seluruh file dalam manifest sebelum menjalankan model, termasuk gambar yang dikecualikan. Jika file hilang atau berubah, proses berhenti.

`--smoke --epochs 1` hanya memproses maksimal 32 gambar train dan 32 validation, memakai bobot acak, dan ditujukan untuk uji alur, bukan pengukuran kinerja atau model siap pakai. Split test internal tersedia untuk evaluasi eksplisit, tetapi tidak dipakai untuk pemilihan model. Hasil test internal sebelumnya bukan uji lapangan independen.

## Verifikasi

- Tiga unit test lulus untuk kesetaraan preprocessing Stage 4, penolakan hash yang berubah atau grup yang melintasi split, serta validasi checkpoint dan prediksi.
- Evaluasi ulang checkpoint Stage 4 pada 1.237 gambar validation menghasilkan confusion matrix, akurasi 0,9280517381, dan macro F1 0,9262703065 yang identik dengan laporan Stage 4. Hasil disimpan di `reports/stage5-validation.json`.
- Smoke test training satu epoch pada GPU dan prediksi CLI pada satu gambar validation berhasil. Smoke test bukan full training.

## Batasan

Manifest dan review duplikat masih memiliki keterbatasan yang dijelaskan dalam laporan Stage 3. Dataset lapangan independen, kalibrasi confidence, penanganan objek di luar kelas, integrasi web, dan pengujian Vercel belum dilaksanakan pada Stage 5. Kategori `trash` tidak boleh ditafsirkan sebagai aturan pembuangan universal.
