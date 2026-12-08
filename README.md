---
title: Trash Classification
colorFrom: purple
colorTo: pink
sdk: docker
app_port: 7860
pinned: false
---

# Trash Classification System

Trash Classification System adalah aplikasi web berbasis Flask untuk mengklasifikasikan gambar sampah. Aplikasi menggunakan model MobileNetV3 Small hasil eksperimen Stage 4. Model XGBoost dan fitur manual tetap didokumentasikan sebagai pembanding penelitian.

## Fitur

- Upload gambar sampah melalui web.
- Klasifikasi ke dalam kelas: cardboard, glass, metal, paper, plastic, dan trash.
- Menampilkan kelas prediksi, skor model yang belum terkalibrasi, dan tiga prediksi teratas.
- Menggunakan preprocessing yang sama dengan pipeline MobileNet dan tidak menyimpan file unggahan.
- Skor softmax belum terkalibrasi; objek di luar enam kelas tetap dapat diberi prediksi.
- Mendukung deployment menggunakan Docker.

## Struktur Project

```txt
.
|-- app.py                  # Aplikasi Flask
|-- feature_extraction.py   # Ekstraksi fitur gambar
|-- trash_classifier/      # Pipeline MobileNet: training, evaluasi, prediksi
|-- prepare_dataset.py      # Persiapan dan mapping dataset
|-- requirements.txt        # Dependency Python
|-- Dockerfile              # Konfigurasi Docker
|-- templates/              # Tampilan HTML
|-- static/                 # CSS dan JavaScript
|-- stage4_results/         # Model terpilih dan hasil eksperimen
`-- dataset/                # Dataset training lokal
```

## Alur Kerja

1. Pipeline membaca dataset mentah dan manifest yang telah direview.
2. Pipeline MobileNet melakukan preprocessing gambar sesuai konfigurasi evaluasi.
3. Pipeline `trash_classifier/` melatih dan mengevaluasi model MobileNet.
4. Aplikasi Flask memuat `stage4_results/mobilenet_v3_small.pt` untuk prediksi.
5. Hasil benchmark dan batasannya dijelaskan di `reports/stage-4-benchmark.md`.

## Dataset

Dataset mentah diletakkan di:

```txt
dataset/garbage_classification
```

Opsional: untuk membangun ulang dataset final, jalankan perintah berikut. Script ini menghapus isi `dataset/final` yang sudah ada:

```bash
python prepare_dataset.py
```

Dataset final akan dibuat di:

```txt
dataset/final
```

## Training Model

Petunjuk pelatihan, evaluasi, dan prediksi lokal ada di `reports/stage-5-ml-pipeline.md`. Training membutuhkan dataset dan dependensi `requirements-stage5.txt`; output disimpan di direktori baru agar tidak menimpa model sebelumnya.

## Menjalankan Aplikasi Lokal

Install dependency:

```bash
pip install -r requirements.txt
```

Jalankan aplikasi:

```bash
python app.py
```

Buka browser:

```txt
http://127.0.0.1:5000
```

## Deployment

Project ini dapat dideploy menggunakan Docker, misalnya ke Hugging Face Spaces atau Railway.

File yang perlu ikut deploy:

```txt
app.py
trash_classifier/
requirements.txt
Dockerfile
templates/
static/
stage4_results/mobilenet_v3_small.pt
```

File yang tidak perlu ikut deploy:

```txt
dataset/
model/*.npz
static/uploads/
__pycache__/
```

Untuk Hugging Face Spaces, project ini menggunakan SDK Docker dengan port `7860`.

## Docker

Build image:

```bash
docker build -t trash-classification .
```

Run container:

```bash
docker run -p 7860:7860 trash-classification
```

Buka browser:

```txt
http://localhost:7860
```

## Model

Model web adalah MobileNetV3 Small dengan enam kelas. Detail evaluasi dan perbandingan terhadap baseline XGBoost tersedia di `reports/stage-4-benchmark.md`. Skor model tidak terkalibrasi dan bukan jaminan jenis sampah atau panduan pembuangan.

## Catatan

- Pastikan file `stage4_results/mobilenet_v3_small.pt` tersedia sebelum menjalankan aplikasi.
- Folder `dataset/` tidak perlu dideploy karena hanya digunakan saat training.
- Gambar upload diproses dalam memori; ukuran request maksimal 4 MB.
- Pengujian pada gambar lapangan independen dan validasi deployment Vercel masih diperlukan.
