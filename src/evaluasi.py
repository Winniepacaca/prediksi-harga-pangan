"""Uji berdasarkan waktu: latih di masa lalu, uji di masa berikutnya, lalu geser maju."""
import numpy as np
import pandas as pd

AWAL_VALIDASI = pd.Timestamp("2024-01-01")
AWAL_UJI = pd.Timestamp("2026-01-01")
AKHIR_UJI = pd.Timestamp("2027-01-01")


def lipatan(data, awal_masa, akhir_masa):
    """Satu triwulan uji per lipatan, dengan data latih sebelum triwulan itu.

    Baris latih dipakai hanya bila harga targetnya sudah terjadi SEBELUM masa uji.
    Baris uji yang targetnya jatuh di luar masa ini (atau belum terjadi) dibuang.
    """
    awal = pd.date_range(awal_masa, akhir_masa, freq="QS")
    for mulai, selesai in zip(awal[:-1], awal[1:]):
        latih = data[data["tanggal_target"] < mulai]
        uji = data[(data.index >= mulai) & (data.index < selesai)
                   & (data["tanggal_target"] < akhir_masa)]
        yield f"{mulai.year}-T{mulai.quarter}", latih, uji


def lipatan_validasi(data):
    """Delapan triwulan 2024-2025. Tahun 2026 tidak tersentuh."""
    return lipatan(data, AWAL_VALIDASI, AWAL_UJI)


def lipatan_uji_akhir(data):
    """Empat triwulan 2026. Hanya untuk satu kali uji model yang sudah dikunci."""
    return lipatan(data, AWAL_UJI, AKHIR_UJI)


def tebak_tetap(latih, uji):
    """Patokan utama: harga nanti sama dengan harga hari ini."""
    return uji["harga_kini"]


def validasi(data, model, bagi=lipatan_validasi):
    """`model` = {nama: fungsi(latih, uji) -> prediksi}. Hasil: satu baris per prediksi."""
    semua = []
    for nama_lipatan, latih, uji in bagi(data):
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


def rentang_selisih(hasil, model, patokan="tetap", blok=20, ulang=2000, benih=0):
    """Rentang 95% untuk MAE patokan dikurangi MAE model (positif = model lebih baik).

    Hari berdekatan saling mirip, jadi yang diambil ulang adalah blok 20 hari data,
    bukan hari satuan. Mengambil hari satuan membuat rentang terlihat terlalu yakin.
    """
    meleset = hasil.set_index("model", append=True)["meleset"].unstack()
    d = (meleset[patokan] - meleset[model]).to_numpy()
    acak = np.random.default_rng(benih)
    awal = acak.integers(0, len(d) - blok + 1, (ulang, int(np.ceil(len(d) / blok))))
    contoh = d[(awal[:, :, None] + np.arange(blok)).reshape(ulang, -1)[:, :len(d)]]
    return tuple(np.percentile(contoh.mean(axis=1), [2.5, 97.5]))
