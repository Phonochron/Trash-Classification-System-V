# Review kandidat kemiripan — Stage 3

## Cakupan dan keputusan

Meninjau secara visual contact sheet untuk 34 komponen kandidat yang melintasi split exact, mencakup 184 gambar yang tidak termasuk konflik SHA. Ini bukan review seluruh dataset. Penomoran grup di `review_decisions.csv` berasal dari urutan ukuran menurun dan ID grup; tiap baris memuat path relatif, label, keputusan dan alasan umum. Review berdasarkan thumbnail; kemiripan visual saja tidak membuktikan hak pakai atau asal file.

- `same`: 20 grup; tampak gambar/scene yang sama atau variannya, lalu disatukan secara konservatif.
- `different`: 10 grup; contoh dalam grup tampak objek atau konten berbeda, tanpa klaim bahwa seluruh dataset bebas duplikat.
- `uncertain`: 4 grup, 107 gambar; dua komponen besar dengan objek yang beragam dan dua grup yang belum cukup jelas. Seluruh grup dikarantina, bukan dihapus atau dilabel ulang. Ini tidak berarti semua gambar dalam grup sama atau memiliki label salah.

Selain itu, enam file pada tiga kelompok hash identik dengan label berbeda tetap berstatus `excluded_conflict`. Keputusan label material tidak dapat ditetapkan dari gambar saja dan tidak diubah.

## Manifest hasil review

`scripts/build_review_split.py` mengambil manifest exact dan keputusan review. File identik SHA dan anggota grup `same` disatukan, grup `uncertain` dikarantina, label target yang bertentangan dikecualikan, lalu split dibuat ulang secara stratified-group dengan seed 42. Hasil: train 3.700; validation 1.237; test 1.233; excluded_uncertain 107; excluded_conflict 6. Dua eksekusi menghasilkan SHA-256 manifest `78c45c3b8ce4dbbe8a56df37d8947272040440782fd25ab740312d5b344e21aa`. Semua grup same yang direview dan semua hash identik berada dalam satu status/split; seluruh uncertain dikecualikan.

## Batasan

Review manual bersifat penilaian visual dan dapat keliru. Empat kelompok uncertain belum diputuskan di tingkat pasangan; grup besar dapat dipecah melalui review lebih mendalam. Kandidat berasal dari ambang heuristik tertentu, sehingga gambar terkait di luar daftar dapat terlewat. Jangan menyatakan dataset bebas kebocoran atau aman digunakan tanpa evaluasi independen. Saat membandingkan model, simpan satu manifest yang sama; jangan gunakan test untuk memilih model. Test harus dianggap bagian dari data yang terlihat saat pemeriksaan kualitas ini, bukan evaluasi eksternal buta. Gunakan tambahan data lapangan independen untuk menilai generalisasi. Enam kelas adalah baseline, bukan taksonomi final; trash tidak boleh digunakan sebagai penanganan universal termasuk baterai.

Script membaca SHA yang tercatat, bukan memvalidasi file lagi. Sebelum training verifikasi hash file terhadap manifest; jika berubah, evaluasi ulang split dan dokumentasikan. `requirements-stage3.txt` mencatat versi yang digunakan.
