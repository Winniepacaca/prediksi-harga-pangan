"""Uji berdasarkan waktu: latih di masa lalu, uji di masa berikutnya, lalu geser maju."""
import pandas as pd

AWAL_VALIDASI = pd.Timestamp("2024-01-01")
AWAL_UJI = pd.Timestamp("2026-01-01")


def lipatan_validasi(data):
    """Delapan triwulan 2024-2025, masing-masing dengan data latih sebelum triwulan itu.

    Baris latih dipakai hanya bila harga targetnya sudah terjadi SEBELUM masa uji.
    Baris uji yang targetnya jatuh di 2026 dibuang agar uji akhir tetap tersimpan.
    """
    awal = pd.date_range(AWAL_VALIDASI, AWAL_UJI, freq="QS")
    for mulai, selesai in zip(awal[:-1], awal[1:]):
        latih = data[data["tanggal_target"] < mulai]
        uji = data[(data.index >= mulai) & (data.index < selesai)
                   & (data["tanggal_target"] < AWAL_UJI)]
        yield f"{mulai.year}-T{mulai.quarter}", latih, uji


def tebak_tetap(latih, uji):
    """Patokan utama: harga nanti sama dengan harga hari ini."""
    return uji["harga_kini"]


def validasi(data, model):
    """`model` = {nama: fungsi(latih, uji) -> prediksi}. Hasil: satu baris per prediksi."""
    semua = []
    for nama_lipatan, latih, uji in lipatan_validasi(data):
        # Jawaban uji tidak diberikan ke model, supaya tidak bisa terpakai tak sengaja.
        soal = uji.drop(columns=["target", "tanggal_target"])
        for nama, fungsi in model.items():
            prediksi = pd.Series(fungsi(latih, soal), index=uji.index, dtype=float)
            if prediksi.isna().any():
                raise ValueError(f"{nama}: ada prediksi kosong di {nama_lipatan}")
            semua.append(pd.DataFrame({
                "lipatan": nama_lipatan, "model": nama, "target": uji["target"],
                "prediksi": prediksi, "meleset": (prediksi - uji["target"]).abs(),
            }))
    return pd.concat(semua)


def ringkas(hasil, patokan="tetap"):
    """MAE per model. `lebih_baik_persen` positif berarti mengalahkan patokan."""
    tabel = hasil.groupby("model")["meleset"].agg(MAE="mean", median="median", n="size")
    tabel["lebih_baik_persen"] = (1 - tabel["MAE"] / tabel.loc[patokan, "MAE"]) * 100
    per_lipatan = hasil.groupby(["lipatan", "model"])["meleset"].mean().unstack()
    tabel["menang_triwulan"] = per_lipatan.lt(per_lipatan[patokan], axis=0).sum()
    return tabel.sort_values("MAE")
