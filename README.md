# Prediksi harga cabai rawit di Lombok Timur

Bisakah harga cabai rawit 7 hari data ke depan ditebak lebih baik daripada menganggap harganya tidak berubah?

**Ya, dengan keunggulan sedang.** Pada uji akhir 2026, model linear sederhana meleset rata-rata **Rp5.433 per kg**, 15,5% lebih baik dari patokan Rp6.432. Petunjuk terpentingnya adalah harga di Mataram. Rentang ketidakpastiannya masih menyentuh nol, dan besarnya lonjakan tetap sulit ditebak.

Cerita lengkapnya ada di [notebook](notebooks/cerita_proyek.ipynb).

![Riwayat harga](docs/gambar/1_riwayat_harga.png)

## Hasil uji akhir (2026)

Model dan cara uji dikunci dalam commit `ae94c18` sebelum hasilnya dilihat, lalu dijalankan sekali pada 250 hari data.

| Tebakan | Rata-rata meleset (MAE) | Median meleset |
|---|---|---|
| Harga tetap sama (patokan) | Rp6.432 | Rp5.000 |
| **Ridge, harga + Mataram** | **Rp5.433** | **Rp3.994** |

- Menang di 3 dari 4 triwulan. Di triwulan 4 model kalah (Rp3.914 dibanding Rp2.941).
- Rentang 95% keunggulannya -Rp24 sampai Rp2.297, jadi satu tahun belum cukup sebagai bukti kuat.

![Hasil per triwulan](docs/gambar/3_per_triwulan.png)

![Tebakan 2026](docs/gambar/4_tebakan_2026.png)

## Apa yang membantu, dan apa yang tidak

![Pengaruh fitur](docs/gambar/2_pengaruh_fitur.png)

- **Membantu:** harga Mataram. Pada 2024–2025, kesalahan Ridge turun dari Rp6.897 menjadi Rp5.981.
- **Tidak memberi perbaikan yang jelas:** musim, kalender hari besar, komoditas lain, hujan, dan kurs. Hujan adalah ide awal proyek ini, tetapi hubungannya berubah-ubah antar tahun.
- **Gradient boosting** terbaik (Rp6.032) setara dengan Ridge, jadi dipilih yang lebih sederhana.

## Cara uji

- Data dibagi berdasarkan waktu, tidak diacak. Model dilatih di masa lalu, diuji pada triwulan berikutnya, lalu digeser maju.
- Baris latih hanya dipakai bila harga targetnya sudah terjadi sebelum masa uji.
- Fitur hanya memakai data yang tersedia pada hari prediksi: harga sampai hari ini, cuaca dan kurs sampai kemarin. Tes otomatis mengacak data masa depan dan memastikan nilai fitur tidak berubah.
- 2024–2025 untuk memilih model dari 14 kombinasi. 2026 hanya untuk satu kali uji akhir.

## Keterbatasan

- Untuk kenaikan di atas 20%, arah tebakan benar pada 86% kasus, tetapi median tebakannya 12% sementara kenyataannya 31%.
- Untuk kenaikan 5–20%, arahnya benar hanya 48%.
- Saat harga hampir tetap, patokan lebih baik (Rp952 dibanding Rp2.553).
- Prediksi dianggap dibuat setelah harga hari itu terbit. Bila harga Mataram terlambat sehari, keunggulan pada 2024–2025 turun dari 12,5% menjadi 8,3%.
- Target adalah hari data ke-7, sehingga jaraknya bisa lebih dari 7 hari kerja saat ada libur.
- Data 2026 sempat dilihat saat eksplorasi awal, tetapi tidak dipakai untuk memilih model.

## Menjalankan

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/siapkan_data.py
.venv/bin/python src/hitung_patokan.py
.venv/bin/python src/fitur.py
.venv/bin/python src/periksa_sinyal.py
.venv/bin/python src/bandingkan_model.py
.venv/bin/python src/periksa_kesalahan.py
.venv/bin/python src/uji_akhir.py
.venv/bin/python src/grafik.py
.venv/bin/pytest
```

## Data

Folder `data/` tidak ikut repo, jadi skrip di atas memerlukan data yang disiapkan sendiri: `pangan.csv`, `cuaca.csv`, dan `kurs.csv`. Situs PIHPS menulis "Semua Hak Dilindungi" dan tidak mencantumkan lisensi penggunaan ulang, sehingga data mentahnya tidak dibagikan di sini. Repo ini hanya memuat grafik dan hasil analisis.

| File | Kolom |
|---|---|
| `pangan.csv` | `tanggal, wilayah, komoditas, tingkat, harga_rp` |
| `cuaca.csv` | `tanggal, lokasi, suhu_rata, suhu_maks, suhu_min, hujan_mm, kelembapan, angin_maks_kmh` |
| `kurs.csv` | `tanggal, mata_uang, rupiah` |

- Harga: [PIHPS Nasional, Bank Indonesia](https://www.bi.go.id/hargapangan), hanya hari kerja, 2020–2026.
- Cuaca: Open-Meteo, hasil model cuaca dan bukan alat ukur di lokasi.
- Kurs: Frankfurter (Bank Sentral Eropa).
- Hari besar: penetapan pemerintah (Setkab, Setneg), dicatat di `src/hari_besar.py`. Awal Ramadan 2027 masih perkiraan.
