# Finalisasi portofolio

Pilah tersedia sebagai prototipe klasifikasi gambar di [pilah-ai.vercel.app](https://pilah-ai.vercel.app/). Hasil model adalah perkiraan bahan, bukan instruksi pembuangan atau jaminan identifikasi objek.

## Pemeriksaan

- GitHub `main` pada pemeriksaan terakhir menggunakan commit `21875f7`. Checkpoint ONNX dan PyTorch ada di repository; dataset lokal dikecualikan dari Git.
- Halaman Vercel, CSS, dan JavaScript merespons HTTP 200. Pengujian deployment juga menerima POST gambar sintetis dan mengembalikan hasil. Pemeriksaan ini bukan uji beban atau penilaian akurasi.
- Delapan tes aplikasi dan pipeline lulus pada lingkungan lokal yang tersedia. Tes mengeluarkan beberapa `ResourceWarning` saat membaca aset dan menggunakan PyTorch.
- Review kode menemukan label input, status berbasis `role=status`, fokus terlihat, alternatif pemilihan file, dan dukungan `prefers-reduced-motion`. Review kode bukan audit aksesibilitas penuh. Pengujian langsung lintas browser, pembaca layar, dan perangkat mobile belum dilakukan oleh pemeriksa otomatis.
- Pengguna melaporkan drag-and-drop dan paste berfungsi secara lokal. Laporan tersebut bukan hasil uji otomatis lintas browser.

## Hak penggunaan

Asal dataset lokal belum dapat dipastikan dari file yang ada. [Kandidat sumber Kaggle](https://www.kaggle.com/mostafaabla/garbage-classification) menjelaskan bahwa datanya merupakan gabungan sumber dan gambar yang dikumpulkan dari web, dan bahwa gambar yang dikumpulkan dari web dimiliki pemilik aslinya. Lisensi database tidak dengan sendirinya membuktikan izin penggunaan setiap gambar atau model turunannya. Periksa hak dan sumber sebelum redistribusi, penggunaan komersial, atau klaim bahwa seluruh dataset berlisensi bebas.

Tidak ada file lisensi kode proyek yang terlacak di repository. Pemilik proyek perlu memilih dan menambahkan lisensi jika ingin memberikan izin penggunaan kode secara eksplisit. Jangan menganggap izin tersebut sudah ada.

## Batasan yang tersisa

Skor belum terkalibrasi dalam aplikasi. Objek di luar enam kelas tetap menerima salah satu prediksi. Performa lapangan independen, risiko kesalahan menurut konteks, dan kesesuaian saran pemilahan setempat belum divalidasi. Lihat laporan sebelumnya untuk analisis internal tanpa menganggapnya sebagai pengujian lapangan.
