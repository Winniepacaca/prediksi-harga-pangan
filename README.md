# Prediksi harga cabai rawit di Lombok Timur

Memprediksi harga cabai rawit (Rp/kg) pada **hari data ke-7** berikutnya.
Status: uji akhir 2026 selesai. Notebook dan grafik belum dibuat.

## Patokan yang harus dikalahkan

Tebakan "harga tetap sama seperti hari ini", diuji pada 2024–2025:

| Tebakan | Rata-rata meleset (MAE) | Median meleset |
|---|---|---|
| Harga tetap sama | Rp6.832 | Rp4.875 |
| Rata-rata 5 hari data terakhir | Rp7.710 | Rp5.000 |

## Cara uji

- Data dibagi berdasarkan waktu, tidak diacak. Model dilatih di masa lalu, diuji pada triwulan berikutnya, lalu digeser maju.
- Baris latih hanya dipakai bila harga targetnya sudah terjadi sebelum masa uji.
- 2024–2025 untuk memilih model. 2026 disimpan untuk satu kali uji akhir. Data 2026 sempat dilihat saat eksplorasi awal, tetapi tidak dipakai untuk memilih model.

## Fitur

Ada 29 fitur dalam 7 kelompok: harga sebelumnya, Mataram, komoditas lain, musim, kalender hari besar, hujan, dan kurs.

- Prediksi dianggap dibuat setelah harga hari itu terbit. Harga dipakai sampai hari ini; cuaca dan kurs hanya sampai kemarin.
- Tes mengacak semua data masa depan dan memastikan nilai fitur tidak berubah.
- Pada data sebelum 2024, sinyal terkuat datang dari Mataram (korelasi peringkat 0,36, searah di keempat tahun). Hujan tidak konsisten antar tahun.
- Batasan: data cuaca adalah versi arsip. Nilai yang tersedia pada hari itu bisa sedikit berbeda.

## Hasil uji akhir (2026)

Model dan cara uji dikunci dalam commit `ae94c18` sebelum hasilnya dilihat, lalu dijalankan sekali pada 250 hari data.

| Tebakan | MAE | Median meleset |
|---|---|---|
| Harga tetap sama (patokan) | Rp6.432 | Rp5.000 |
| **Ridge, harga + Mataram** | **Rp5.433** | **Rp3.994** |

- Ridge 15,5% lebih baik dan menang di 3 dari 4 triwulan. Di triwulan 4 ia kalah (Rp3.914 dibanding Rp2.941).
- Rentang 95% keunggulannya -Rp24 sampai Rp2.297. Satu tahun belum cukup untuk memastikan besarnya keunggulan.
- Saat harga bergerak lebih dari 5%, arah tebakannya benar 73%.
- Saat harga hampir tetap, patokan lebih baik (Rp952 dibanding Rp2.553).

## Hasil validasi (2024–2025)

| Tebakan | MAE | Dibanding patokan |
|---|---|---|
| Harga tetap sama (patokan) | Rp6.832 | |
| Ridge, harga saja | Rp6.897 | 0,9% lebih buruk |
| **Ridge, harga + Mataram (dipilih)** | **Rp5.981** | **12,5% lebih baik** |
| Ridge, ditambah musim | Rp5.953 | 12,9% lebih baik |
| Gradient boosting terbaik (semua fitur) | Rp6.032 | 11,7% lebih baik |

- Rentang 95% keunggulan model terpilih: Rp278 sampai Rp1.539 per kg. Menang di 7 dari 8 triwulan.
- Tambahan musim hanya berbeda Rp28 dan masih dalam batas kebetulan, jadi dipilih model yang lebih sederhana.
- Bila harga Mataram baru tersedia sehari kemudian, keunggulannya turun menjadi 8,3%.
- Model terlalu hati-hati: saat harga naik lebih dari 20%, median kenaikan sebenarnya 34% tetapi tebakannya 7%.
- Saat harga hampir tetap, patokan lebih baik (Rp322 dibanding Rp1.986).
- Ada 14 kombinasi model dan fitur yang dicoba pada masa yang sama, jadi angka ini mungkin sedikit terlalu bagus. Karena itu ada uji akhir 2026.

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
.venv/bin/pytest
```

## Data

Folder `data/` tidak ikut repo. Isinya `pangan.csv`, `cuaca.csv`, dan `kurs.csv`.

- Harga: PIHPS Bank Indonesia, hanya hari kerja, 2020–2026.
- Cuaca: Open-Meteo, hasil model cuaca dan bukan alat ukur di lokasi.
- Kurs: Frankfurter (Bank Sentral Eropa).
- Hari besar: penetapan pemerintah (Setkab, Setneg), dicatat di `src/hari_besar.py`. Awal Ramadan 2027 masih perkiraan.
