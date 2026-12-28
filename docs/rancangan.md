# Rancangan (disetujui 28 Desember 2026)

**Tujuan:** proyek portofolio ML yang jujur: hasil dilaporkan walaupun model kalah dari tebakan sederhana.

**Target:** harga kelompok Cabai Rawit di Lombok Timur pada hari data ke-7 berikutnya. Saat ada libur, jaraknya bisa lebih dari 7 hari kerja.

**Ukuran utama:** MAE dalam rupiah.

## Tahap
1. Proyek dan pembersih data.
2. Patokan dan cara uji berdasarkan waktu.
3. Fitur: harga sebelumnya, Mataram, cabai merah dan bawang merah, musim, kalender hari besar, hujan, kurs. Hanya data yang tersedia pada hari prediksi.
4. Ridge dan gradient boosting scikit-learn; fitur ditambah per kelompok.
5. Notebook, grafik, README. Tanpa aplikasi web.

## Pilihan
- Tanpa deep learning: datanya kecil dan target 7 hari saling tumpang tindih.
- Lompatan harga tidak dihapus: 23 dari 26 lompatan di atas 30% searah dengan Mataram.
- Data tambahan (daerah lain, sebelum 2020) diputuskan setelah melihat kapan model paling banyak meleset.
- Model terpilih dari validasi 2024–2025: Ridge dengan fitur harga dan Mataram. Paling sederhana di antara yang hasilnya setara. Uji 2026 hanya dijalankan sekali untuk model ini.
- Uji akhir 2026 sudah dijalankan (28 Desember 2026): Ridge Rp5.433, patokan Rp6.432. Perubahan model setelah ini perlu data baru dari 2027 untuk ujian yang adil.
