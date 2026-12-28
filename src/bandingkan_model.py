"""Bandingkan model pada 2024-2025, fitur ditambah per kelompok.

Jalankan setelah fitur.py: python src/bandingkan_model.py
"""
import pandas as pd

from evaluasi import rentang_selisih, ringkas, tebak_tetap, validasi
from fitur import buat_fitur
from model import buat_boosting, buat_ridge, penebak
from siapkan_data import OLAHAN, baca_harga, tambah_target

URUTAN = ["harga", "mataram", "musim", "kalender", "komoditas", "hujan", "kurs"]


def muat():
    harga = baca_harga()
    cuaca, kurs = (pd.read_csv(OLAHAN / f"{n}.csv", parse_dates=["tanggal"], index_col="tanggal")
                   for n in ("cuaca", "kurs"))
    fitur, kelompok = buat_fitur(harga, cuaca, kurs)
    return fitur.dropna().join(tambah_target(harga)), kelompok


def daftar_model(kelompok):
    model, kolom = {"tetap": tebak_tetap}, []
    for i, nama in enumerate(URUTAN, 1):
        kolom = kolom + kelompok[nama]
        for jenis, buat in (("ridge", buat_ridge), ("boosting", buat_boosting)):
            model[f"{jenis} {i} {'+' if i > 1 else ''}{nama}"] = penebak(buat, kolom)
    return model


def main():
    data, kelompok = muat()
    hasil = validasi(data, daftar_model(kelompok))
    hasil.to_csv(OLAHAN / "hasil_validasi.csv")
    tabel = ringkas(hasil)
    rentang = {m: rentang_selisih(hasil, m) for m in tabel.index if m != "tetap"}
    tabel["selisih_bawah"] = {m: r[0] for m, r in rentang.items()}
    tabel["selisih_atas"] = {m: r[1] for m, r in rentang.items()}
    print(tabel.round(1).to_string())
    print("\nMAE per triwulan (Rp/kg)")
    print(hasil.groupby(["model", "lipatan"])["meleset"].mean().unstack().loc[tabel.index].round(0).to_string())


if __name__ == "__main__":
    main()
