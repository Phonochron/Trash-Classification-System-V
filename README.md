---
title: Trash Classification
sdk: docker
app_port: 7860
pinned: false
---

# Trash Classification System

Aplikasi Flask yang mengklasifikasikan gambar sampah menggunakan MobileNetV3 Small. Enam kelas saat ini adalah cardboard, glass, metal, paper, plastic, dan trash. Skor model belum terkalibrasi; model tetap memilih salah satu kelas ketika gambar berada di luar cakupannya.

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
├── stage4_results/       # Checkpoint MobileNet dan hasil eksperimen
├── tests/                # Pengujian aplikasi dan pipeline
├── dataset/              # Dataset lokal; tidak dilacak Git
├── run.py                # Menjalankan aplikasi lokal
├── requirements.txt      # Dependensi aplikasi
├── requirements-stage5.txt # Dependensi training dan evaluasi
└── Dockerfile
```

`.local_archive/` menyimpan salinan file lama dan artefak sementara dari penataan lokal; folder ini tidak dilacak Git.

## Notebook

- `notebooks/01_dataset_exploration.ipynb` memeriksa dataset dan duplikat identik.
- `notebooks/02_model_comparison.ipynb` menyajikan hasil benchmark Stage 4.

Buka folder proyek ini di VS Code, lalu buka folder `notebooks` pada Explorer. Untuk menjalankan ulang notebook, pilih kernel Python yang memiliki dependensi yang diperlukan. Dataset tidak disertakan dalam Git; sumber dan lisensinya masih harus diverifikasi.

## Menjalankan aplikasi

Gunakan Python 3.11 dan environment virtual yang sesuai:

```powershell
pip install -r requirements.txt
python run.py
```

Buka `http://127.0.0.1:5000`. Model dimuat dari `stage4_results/mobilenet_v3_small.pt`. Request dibatasi 4 MB dan gambar diproses dalam memori.
Dependensi web memakai wheel PyTorch CPU resmi. Untuk training GPU gunakan environment terpisah dengan versi PyTorch dan CUDA yang sesuai; lihat `requirements-stage5.txt` dan laporan Stage 5.

## Training dan evaluasi

Petunjuk pipeline ada di `reports/stage-5-ml-pipeline.md`. Training menggunakan `dataset/garbage_classification` dan manifest `reports/stage3_review/manifest.csv`; ia tidak memerlukan folder `dataset/final`. Script `scripts/prepare_dataset.py` bersifat opsional dan **menghapus isi `dataset/final` sebelum membangunnya kembali**.

Benchmark internal dan keterbatasannya ada di `reports/stage-4-benchmark.md`. Data lapangan independen, kalibrasi skor, serta pengujian deployment Vercel masih diperlukan sebelum membuat klaim penggunaan nyata.

## Pengujian

```powershell
pip install -r requirements-stage5.txt
python -m unittest discover -s tests -v
```

Dependensi web pada `requirements.txt` juga diperlukan untuk test Flask. Dockerfile menggunakan `gunicorn app:app`; build Docker belum diverifikasi. Hasil pengujian preview Vercel dan batasannya dicatat di `reports/stage-6-verification.md`.
