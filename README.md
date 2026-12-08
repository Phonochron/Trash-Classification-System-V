---
title: Trash Classification
sdk: docker
app_port: 7860
pinned: false
---

# Pilah AI — Trash Classification

> **A single-image waste classification prototype powered by MobileNetV3 Small.**

[Live demo](https://pilah-ai.vercel.app/) · [Project structure](#struktur-proyek) · [Local setup](#menjalankan-aplikasi) · [Training and evaluation](#training-dan-evaluasi) · [Tests](#pengujian)

Upload a photo to estimate one of six categories: cardboard, glass, metal, paper, plastic, or trash. The Flask application runs an ONNX model through ONNX Runtime.

**Evaluation and scope:** The documented MobileNet model reached 92.81% validation accuracy and 91.48% accuracy on 1,233 internal test images. The internal test was partially seen during data review and is not a blind external evaluation. Scores are not calibrated; out-of-scope images are still assigned a class. This prototype is not disposal guidance. See the [benchmark](reports/model-benchmark.md).

**Stack:** Python · PyTorch · ONNX Runtime · Flask

Aplikasi Flask yang mengklasifikasikan gambar sampah menggunakan MobileNetV3 Small. Enam kelas saat ini adalah cardboard, glass, metal, paper, plastic, dan trash. Skor model belum terkalibrasi; model tetap memilih salah satu kelas ketika gambar berada di luar cakupannya.

Demo: [pilah-ai.vercel.app](https://pilah-ai.vercel.app/). Aplikasi ini merupakan prototipe portofolio, bukan panduan pembuangan sampah. Periksa aturan pengelolaan sampah di wilayah Anda.

## Struktur proyek

```text
.
├── app/                  # Rute Flask dan template
├── public/static/        # CSS dan JavaScript, termasuk untuk Vercel
├── trash_classifier/     # Preprocessing, training, evaluasi, dan inference
├── research/             # Ekstraksi fitur untuk baseline XGBoost
├── notebooks/            # Eksplorasi dataset dan perbandingan model
├── scripts/              # Persiapan data dan script eksperimen
├── reports/              # Manifest, hasil evaluasi, dan laporan
├── model_artifacts/       # Checkpoint MobileNet dan hasil eksperimen
├── tests/                # Pengujian aplikasi dan pipeline
├── dataset/              # Dataset lokal; tidak dilacak Git
├── run.py                # Menjalankan aplikasi lokal
├── requirements.txt      # Dependensi aplikasi
├── requirements-ml.txt # Dependensi training dan evaluasi
└── Dockerfile
```

`.local_archive/` menyimpan salinan file lama dan artefak sementara dari penataan lokal; folder ini tidak dilacak Git.

## Notebook

- `notebooks/01_dataset_exploration.ipynb` memeriksa dataset dan duplikat identik.
- `notebooks/02_model_comparison.ipynb` menyajikan hasil benchmark sebelumnya.

Buka folder proyek ini di VS Code, lalu buka folder `notebooks` pada Explorer. Untuk menjalankan ulang notebook, pilih kernel Python yang memiliki dependensi yang diperlukan. Dataset tidak disertakan dalam Git; sumber dan lisensinya masih harus diverifikasi.

Kandidat sumber dataset adalah [Garbage Classification (12 classes)](https://www.kaggle.com/mostafaabla/garbage-classification). Halaman sumber menyatakan kumpulan tersebut menggabungkan beberapa dataset dan gambar dari web, dengan hak gambar tetap pada pemiliknya. Kecocokan file lokal dengan sumber dan hak penggunaan setiap gambar belum dipastikan; jangan menganggap seluruh gambar bebas untuk didistribusikan atau dipakai secara komersial.

## Menjalankan aplikasi

Gunakan Python 3.11 dan environment virtual yang sesuai:

```powershell
pip install -r requirements.txt
python run.py
```

Buka `http://127.0.0.1:5000`. Web menggunakan `model_artifacts/mobilenet_v3_small.onnx` melalui ONNX Runtime. Request dibatasi 4 MB dan gambar diproses dalam memori. Checkpoint PyTorch tetap digunakan untuk training dan evaluasi; gunakan environment terpisah sesuai `requirements-ml.txt`.

## Training dan evaluasi

Petunjuk pipeline ada di `reports/ml-pipeline.md`. Training menggunakan `dataset/garbage_classification` dan manifest `reports/reviewed_split/manifest.csv`; ia tidak memerlukan folder `dataset/final`. Script `scripts/prepare_dataset.py` bersifat opsional dan **menghapus isi `dataset/final` sebelum membangunnya kembali**.

Benchmark internal dan keterbatasannya ada di `reports/model-benchmark.md`. Data lapangan independen dan validasi kalibrasi masih diperlukan sebelum membuat klaim penggunaan nyata.

Analisis kalibrasi dan kesalahan internal tersedia di `reports/internal-calibration-evaluation.md`. Hasil tersebut bukan pengujian lapangan.

## Pengujian

```powershell
pip install -r requirements-ml.txt
python -m unittest discover -s tests -v
```

Dependensi web pada `requirements.txt` juga diperlukan untuk test Flask. Dockerfile menggunakan `gunicorn app:app`; hasil build dan pengujian container dicatat bersama batasan preview Vercel di `reports/web-deployment-verification.md`.
