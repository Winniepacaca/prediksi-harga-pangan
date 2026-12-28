# Prediksi harga cabai rawit di Lombok Timur

Memprediksi harga cabai rawit (Rp/kg) pada **hari data ke-7** berikutnya.
Status: data, cara uji, dan fitur siap. Model belum dibuat.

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

## Menjalankan

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/siapkan_data.py
.venv/bin/python src/hitung_patokan.py
.venv/bin/python src/fitur.py
.venv/bin/python src/periksa_sinyal.py
.venv/bin/pytest
```

## Data

Folder `data/` tidak ikut repo. Isinya `pangan.csv`, `cuaca.csv`, dan `kurs.csv`.

- Harga: PIHPS Bank Indonesia, hanya hari kerja, 2020–2026.
- Cuaca: Open-Meteo, hasil model cuaca dan bukan alat ukur di lokasi.
- Kurs: Frankfurter (Bank Sentral Eropa).
- Hari besar: penetapan pemerintah (Setkab, Setneg), dicatat di `src/hari_besar.py`. Awal Ramadan 2027 masih perkiraan.
