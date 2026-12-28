# Prediksi harga cabai rawit di Lombok Timur

Harga cabai rawit bisa diam berhari-hari, lalu melompat puluhan persen. Di Lombok Timur harganya pernah serendah Rp9.500 dan setinggi Rp135.000 per kg. Proyek ini menguji apakah harga **7 hari data ke depan** bisa ditebak lebih baik daripada menganggap harganya tidak berubah.

**Jawabannya: ya, dengan keunggulan sedang.** Pada uji akhir 2026, model linear sederhana meleset rata-rata **Rp5.433 per kg**, 15,5% lebih baik dari patokan Rp6.432. Petunjuk terpentingnya adalah harga di Mataram. Namun rentang ketidakpastiannya masih sedikit menyentuh nol, dan besarnya lonjakan tetap sulit ditebak.

![Tebakan model dan harga sebenarnya selama 2026](docs/gambar/4_tebakan_2026.png)

Ingin melihat angka dan kodenya bersamaan? Buka [notebook cerita proyek](notebooks/cerita_proyek.ipynb).

**Isi:** [Masalah](#masalah) · [Data](#data) · [Cara menguji](#cara-menguji) · [Fitur](#fitur) · [Model](#model) · [Yang tidak membantu](#yang-tidak-membantu) · [Uji akhir](#uji-akhir-2026) · [Kapan model gagal](#kapan-model-gagal) · [Keterbatasan](#keterbatasan) · [Pelajaran](#pelajaran) · [Menjalankan](#menjalankan)

## Masalah

Perkiraan harga satu sampai dua minggu ke depan bisa berguna bagi pedagang, warung makan, dan petani, misalnya untuk menentukan kapan membeli atau menjual. Masalahnya, menebak harga pangan mudah terlihat berhasil padahal tidak: harga hari ini saja sudah menjadi tebakan yang lumayan untuk minggu depan.

Karena itu, setiap model dibandingkan dengan tebakan "harga nanti sama dengan hari ini". Model yang tidak mengalahkannya tidak berguna.

## Data

| | |
|---|---|
| Hari data (hanya hari kerja) | 1.774 |
| Rentang | 2 Januari 2020 sampai 25 Desember 2026 |
| Harga terendah, median, tertinggi | Rp9.500, Rp32.500, Rp135.000 |
| Hari tanpa perubahan harga | 64% |
| Perubahan harian di atas 30% | 26 kali |

![Riwayat harga cabai rawit di Lombok Timur](docs/gambar/1_riwayat_harga.png)

**Lompatan besar tidak dihapus.** Dari 26 lompatan di atas 30%, 23 searah dengan pergerakan harga di Mataram pada waktu yang berdekatan. Jadi kemungkinan besar itu gejolak pasar sungguhan, bukan salah catat. Menghapusnya akan membuat hasil tampak lebih bagus dari kenyataan.

Selain harga, dicoba juga data cuaca, kurs, dan kalender hari besar.

## Cara menguji

- **Dibagi menurut waktu, tidak diacak.** Model dilatih di masa lalu, diuji pada triwulan berikutnya, lalu digeser maju. Kalau diacak, model bisa belajar dari hari esok untuk menebak hari ini.
- **Tidak mengintip masa depan.** Fitur hanya memakai harga sampai hari ini, serta cuaca dan kurs sampai kemarin. Tes otomatis mengacak data masa depan dan memastikan nilai fitur tidak berubah.
- **Jarak antara latih dan uji dijaga.** Baris latih hanya dipakai bila harga targetnya sudah terjadi sebelum masa uji.
- **2024-2025 untuk memilih model, 2026 untuk satu kali uji akhir.**

Ukuran utamanya MAE, yaitu rata-rata meleset dalam rupiah per kg.

## Fitur

Ada 29 fitur dalam 7 kelompok. Kelompoknya ditambah satu per satu supaya terlihat mana yang benar-benar membantu.

| Kelompok | Isi | Dipakai |
|---|---|---|
| Harga sebelumnya (10) | Perubahan 1-20 hari, posisi terhadap rata-rata 5-60 hari, besar gejolak, lama harga diam | ya |
| Harga Mataram (4) | Selisih dengan Lombok Timur, perubahan 3 dan 7 hari | ya |
| Musim (2) | Posisi hari dalam setahun | tidak |
| Kalender (6) | Ramadan, Lebaran, Idul Adha, Maulid, Natal dan tahun baru | tidak |
| Komoditas lain (2) | Cabai merah dan bawang merah | tidak |
| Hujan (4) | Jumlah hujan sampai 12 minggu terakhir | tidak |
| Kurs (1) | Perubahan dolar 20 hari | tidak |

![Pengaruh tiap kelompok fitur terhadap kesalahan model](docs/gambar/2_pengaruh_fitur.png)

**Hanya dengan harga Lombok Timur sendiri, Ridge tidak mengalahkan patokan** (Rp6.897 dibanding Rp6.832). Begitu harga Mataram ditambahkan, kesalahannya turun menjadi Rp5.981. Selisih harga kedua tempat memberi petunjuk ke mana harga Lombok Timur akan bergerak.

## Model

Model menebak *perubahan* harga, bukan harganya langsung. Dengan begitu, menebak nol sama dengan patokan, dan model hanya perlu belajar kapan harga akan bergerak.

Dua jenis model dibandingkan pada 14 kombinasi fitur:
- **Ridge**: regresi linear yang ditahan supaya tidak terlalu mengikuti data latih.
- **Gradient boosting**: ratusan pohon keputusan yang saling memperbaiki.

| Validasi 2024-2025 | Rata-rata meleset | Dibanding patokan |
|---|---|---|
| Harga tetap sama (patokan) | Rp6.832 | |
| Ridge, harga + Mataram + musim | Rp5.953 | 12,9% lebih baik |
| **Ridge, harga + Mataram** | **Rp5.981** | **12,5% lebih baik** |
| Gradient boosting terbaik (semua fitur) | Rp6.032 | 11,7% lebih baik |

Tambahan musim sedikit lebih baik, tetapi selisihnya masih dalam batas kebetulan. Karena hasilnya setara, dipilih model yang paling sederhana.

## Yang tidak membantu

- **Hujan.** Ini ide awal proyek: hujan merusak panen, lalu harga naik. Ternyata hubungannya berubah-ubah antar tahun dan tidak memperbaiki tebakan.
- **Kalender hari besar, komoditas lain, dan kurs** juga tidak memberi perbaikan yang jelas.
- **Model yang lebih rumit** tidak lebih baik pada data sekecil ini.

"Tidak membantu" berarti belum terbukti pada data ini, bukan berarti hujan atau hari besar tidak pernah memengaruhi harga cabai.

## Uji akhir 2026

Model dan cara uji dikunci dalam commit `ae94c18` sebelum hasilnya dilihat, lalu dijalankan sekali pada 250 hari data.

| Tebakan | Rata-rata meleset (MAE) | Median meleset |
|---|---|---|
| Harga tetap sama (patokan) | Rp6.432 | Rp5.000 |
| **Ridge, harga + Mataram** | **Rp5.433** | **Rp3.994** |

- Menang di 3 dari 4 triwulan. Di triwulan 4 model kalah (Rp3.914 dibanding Rp2.941).
- Rentang 95% keunggulannya -Rp24 sampai Rp2.297. Hasilnya sejalan dengan validasi, tetapi satu tahun belum cukup sebagai bukti kuat.

![Hasil per triwulan](docs/gambar/3_per_triwulan.png)

## Kapan model gagal

Hari uji 2026 dikelompokkan menurut apa yang benar-benar terjadi pada harga:

| Harga ternyata | Hari | Meleset: patokan | Meleset: model | Arah benar |
|---|---|---|---|---|
| Turun lebih dari 20% | 18 | Rp13.667 | **Rp8.143** | 83% |
| Turun 5-20% | 78 | Rp6.686 | **Rp4.602** | 82% |
| Hampir tetap | 73 | **Rp952** | Rp2.553 | - |
| Naik 5-20% | 52 | **Rp5.591** | Rp5.878 | 48% |
| Naik lebih dari 20% | 29 | Rp16.560 | **Rp12.436** | 86% |

- **Lonjakan ditebak terlalu kecil.** Saat harga naik lebih dari 20%, arahnya biasanya benar, tetapi median tebakannya 12% sementara kenyataannya 31%.
- **Kenaikan sedang sulit dikenali.** Arahnya benar hanya 48%, setara lempar koin.
- **Saat harga hampir tetap, patokan lebih baik.** Model kadang menebak perubahan yang tidak terjadi.

## Keterbatasan

- Prediksi dianggap dibuat setelah harga hari itu terbit. Bila harga Mataram terlambat sehari, keunggulan pada 2024-2025 turun dari 12,5% menjadi 8,3%.
- Target adalah hari data ke-7, sehingga jaraknya bisa lebih dari 7 hari kerja saat ada libur.
- Data 2026 sempat dilihat saat eksplorasi awal, tetapi tidak dipakai untuk memilih model.
- Hanya satu komoditas di satu kabupaten. Hasilnya belum tentu berlaku di tempat lain.
- Cuaca berasal dari model cuaca, bukan alat ukur di lokasi.

## Pelajaran

1. **Informasi yang tepat lebih penting dari model yang rumit.** Empat fitur harga Mataram lebih berguna daripada mengganti jenis model.
2. **Ide awal bisa salah, dan itu tetap hasil.** Hujan terdengar masuk akal, tetapi datanya tidak mendukung.
3. **Patokan sederhana wajib ada.** Tanpanya, model yang hanya memakai riwayat harga akan tampak berguna padahal tidak.

Proyek lanjutannya memakai data yang jauh lebih besar: [peringatan dini lonjakan harga pangan](https://github.com/Winniepacaca/peringatan-harga-pangan), 4,7 juta harga dari 99 negara.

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
.venv/bin/python src/grafik.py
.venv/bin/pytest                          # 22 tes
```

Uji akhir (`src/uji_akhir.py`) sudah dijalankan satu kali. `src/grafik.py` membaca hasilnya, jadi di komputer baru skrip itu perlu dijalankan dulu. Hasilnya tidak boleh dipakai untuk memilih model; perubahan berikutnya perlu diuji dengan data 2027.

## Sumber dan data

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
