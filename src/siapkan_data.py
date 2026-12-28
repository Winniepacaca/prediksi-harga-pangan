"""Bersihkan data mentah menjadi tabel harian. File mentah tidak pernah diubah.

Jalankan: python src/siapkan_data.py
"""
from pathlib import Path

import pandas as pd

AKAR = Path(__file__).resolve().parents[1]
MENTAH = AKAR / "data"
OLAHAN = MENTAH / "olahan"
TARGET = "Lombok Timur | Cabai Rawit"
HORIZON = 7  # hari data, bukan hari kalender


def periksa(df, kunci, nama):
    """Berhenti dengan pesan jelas bila data rusak, daripada diam-diam lanjut."""
    if df.empty:
        raise ValueError(f"{nama}: kosong")
    if df.isna().any().any():
        raise ValueError(f"{nama}: ada nilai kosong")
    if df.duplicated(kunci).any():
        raise ValueError(f"{nama}: ada baris ganda untuk {kunci}")


def bersihkan_harga(pangan):
    """Tabel panjang -> satu baris per tanggal, satu kolom per wilayah dan komoditas."""
    periksa(pangan, ["tanggal", "wilayah", "komoditas", "tingkat"], "pangan")
    if (pangan["harga_rp"] <= 0).any():
        raise ValueError("pangan: ada harga nol atau negatif")
    # 'kelompok' adalah rata-rata 'jenis', jadi cukup pakai salah satu.
    kelompok = pangan[pangan["tingkat"] == "kelompok"]
    lebar = kelompok.pivot(
        index="tanggal", columns=["wilayah", "komoditas"], values="harga_rp"
    ).sort_index()
    lebar.columns = [f"{wilayah} | {komoditas}" for wilayah, komoditas in lebar.columns]
    # Target tidak boleh diisi tebakan: hari tanpa harga target dibuang.
    lebar = lebar.dropna(subset=[TARGET])
    # Kolom lain diisi harga terakhir yang diketahui (hanya melihat ke belakang).
    return lebar.ffill()


def tambah_target(harga, horizon=HORIZON):
    """Pasangkan tiap hari dengan harga dan tanggal pada hari data ke-`horizon`."""
    hasil = pd.DataFrame({"harga_kini": harga[TARGET]})
    hasil["target"] = harga[TARGET].shift(-horizon)
    hasil["tanggal_target"] = hasil.index.to_series().shift(-horizon)
    return hasil


def baca_harga():
    return bersihkan_harga(pd.read_csv(MENTAH / "pangan.csv", parse_dates=["tanggal"]))


def main():
    harga = baca_harga()
    cuaca = pd.read_csv(MENTAH / "cuaca.csv", parse_dates=["tanggal"])
    kurs = pd.read_csv(MENTAH / "kurs.csv", parse_dates=["tanggal"])
    periksa(cuaca, ["tanggal", "lokasi"], "cuaca")
    periksa(kurs, ["tanggal", "mata_uang"], "kurs")
    cuaca = cuaca.pivot(index="tanggal", columns="lokasi")
    cuaca.columns = [f"{lokasi} | {ukuran}" for ukuran, lokasi in cuaca.columns]
    kurs = kurs.pivot(index="tanggal", columns="mata_uang", values="rupiah")

    OLAHAN.mkdir(exist_ok=True)
    for nama, tabel in {"harga": harga, "cuaca": cuaca, "kurs": kurs}.items():
        tabel.to_csv(OLAHAN / f"{nama}.csv")
        print(f"{nama}: {len(tabel)} baris, {tabel.shape[1]} kolom, "
              f"{tabel.index.min():%Y-%m-%d} s.d. {tabel.index.max():%Y-%m-%d}")


if __name__ == "__main__":
    main()
