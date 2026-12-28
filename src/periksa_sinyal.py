"""Hubungan tiap fitur dengan perubahan harga 7 hari data berikutnya.

Hanya memakai data dengan target sebelum 2024, supaya masa validasi tidak ikut
menentukan fitur. Jalankan setelah fitur.py: python src/periksa_sinyal.py
"""
import numpy as np
import pandas as pd

from evaluasi import AWAL_VALIDASI
from siapkan_data import OLAHAN


def main():
    d = pd.read_csv(OLAHAN / "fitur.csv", parse_dates=["tanggal", "tanggal_target"], index_col="tanggal")
    d = d[d["tanggal_target"] < AWAL_VALIDASI]
    y = np.log(d["target"] / d["harga_kini"])
    x = d.drop(columns=["target", "tanggal_target", "harga_kini"])
    # Peringkat lalu korelasi biasa = korelasi Spearman, tahan terhadap nilai ekstrem.
    total = x.rank().corrwith(y.rank())
    tahunan = pd.DataFrame({t: g.rank().corrwith(y.loc[g.index].rank())
                            for t, g in x.groupby(x.index.year)})
    tabel = tahunan.assign(semua=total)
    tabel["tahun_searah"] = np.sign(tahunan).eq(np.sign(total), axis=0).sum(axis=1)
    print(f"{len(d)} baris, {d.index.min():%Y-%m-%d} s.d. {d.index.max():%Y-%m-%d}")
    print(tabel.sort_values("semua", key=abs, ascending=False).round(2).to_string())


if __name__ == "__main__":
    main()
