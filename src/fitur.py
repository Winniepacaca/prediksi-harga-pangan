"""Buat fitur per kelompok. Jalankan: python src/fitur.py

Anggapan waktu: prediksi dibuat setelah harga hari itu terbit. Karena itu harga
boleh sampai hari ini, sedangkan cuaca dan kurs hanya sampai KEMARIN (cuaca hari
ini belum lengkap, kurs Eropa terbit malam waktu Indonesia).
"""
import numpy as np
import pandas as pd

from hari_besar import AWAL_RAMADAN, IDUL_ADHA, IDUL_FITRI, MAULID
from siapkan_data import HORIZON, OLAHAN, TARGET, baca_harga, tambah_target

MATARAM = "Mataram | Cabai Rawit"


def fitur_harga(harga):
    s = np.log(harga[TARGET])
    f = pd.DataFrame({"log_harga": s})
    for n in (1, 3, 7, 20):
        f[f"ubah_{n}"] = s - s.shift(n)
    for n in (5, 20, 60):
        f[f"thd_rata_{n}"] = s - s.rolling(n).mean()
    f["gejolak_20"] = s.diff().rolling(20).std()
    berubah = s.diff().fillna(0).ne(0).cumsum()
    f["lama_diam"] = s.groupby(berubah).cumcount()
    return f


def fitur_mataram(harga):
    m, s = np.log(harga[MATARAM]), np.log(harga[TARGET])
    return pd.DataFrame({
        "mataram_selisih": m - s,
        "mataram_selisih_thd_biasa": (m - s) - (m - s).rolling(60).mean(),
        "mataram_ubah_3": m.diff(3),
        "mataram_ubah_7": m.diff(7),
    })


def fitur_komoditas(harga):
    kolom = {"cabai_merah": "Lombok Timur | Cabai Merah",
             "bawang_merah": "Lombok Timur | Bawang Merah"}
    return pd.DataFrame({f"{n}_ubah_7": np.log(harga[k]).diff(7) for n, k in kolom.items()})


def fitur_musim(tanggal):
    sudut = 2 * np.pi * tanggal.day_of_year / 365.25
    return pd.DataFrame({"musim_sin": np.sin(sudut), "musim_cos": np.cos(sudut)}, index=tanggal)


def fitur_kalender(tanggal):
    # Tanggal target sebenarnya bergantung libur yang belum tentu diketahui,
    # jadi dipakai perkiraan: 7 hari kerja setelah hari prediksi.
    t = tanggal + pd.offsets.BDay(HORIZON)

    def dekat(hari_besar, sebelum, sesudah):
        kena = np.zeros(len(t), dtype=bool)
        for h in hari_besar:
            kena |= (t >= h - pd.Timedelta(days=sebelum)) & (t <= h + pd.Timedelta(days=sesudah))
        return kena.astype(int)

    ramadan = np.zeros(len(t), dtype=bool)
    for awal, akhir in zip(AWAL_RAMADAN, IDUL_FITRI):
        ramadan |= (t >= awal) & (t < akhir)
    return pd.DataFrame({
        "jelang_ramadan": dekat(AWAL_RAMADAN, 14, -1),
        "ramadan": ramadan.astype(int),
        "setelah_lebaran": dekat(IDUL_FITRI, 0, 14),
        "dekat_idul_adha": dekat(IDUL_ADHA, 7, 3),
        "dekat_maulid": dekat(MAULID, 7, 3),
        "natal_tahun_baru": (((t.month == 12) & (t.day >= 20)) | ((t.month == 1) & (t.day <= 3))).astype(int),
    }, index=tanggal)


def sampai_kemarin(tabel, tanggal):
    """Nilai terakhir yang tanggalnya SEBELUM hari prediksi."""
    posisi = tabel.index.searchsorted(tanggal, side="left") - 1
    hasil = tabel.iloc[np.maximum(posisi, 0)].set_axis(tanggal).astype(float)
    hasil.loc[posisi < 0] = np.nan
    return hasil


def fitur_hujan(cuaca, tanggal):
    h = cuaca["Selong | hujan_mm"]
    f = pd.DataFrame({
        "hujan_0_14": h.rolling(14).sum(),
        "hujan_14_28": h.rolling(14).sum().shift(14),
        "hujan_28_56": h.rolling(28).sum().shift(28),
        "hujan_56_84": h.rolling(28).sum().shift(56),
    })
    return sampai_kemarin(f, tanggal)


def fitur_kurs(kurs, tanggal):
    return sampai_kemarin(pd.DataFrame({"usd_ubah_20": np.log(kurs["USD"]).diff(20)}), tanggal)


def buat_fitur(harga, cuaca, kurs):
    """Hasil: (tabel fitur, {kelompok: daftar kolom}). Awal riwayat yang belum lengkap = NaN."""
    kelompok = {
        "harga": fitur_harga(harga),
        "mataram": fitur_mataram(harga),
        "komoditas": fitur_komoditas(harga),
        "musim": fitur_musim(harga.index),
        "kalender": fitur_kalender(harga.index),
        "hujan": fitur_hujan(cuaca, harga.index),
        "kurs": fitur_kurs(kurs, harga.index),
    }
    return pd.concat(kelompok.values(), axis=1), {n: list(f) for n, f in kelompok.items()}


def main():
    harga = baca_harga()
    cuaca = pd.read_csv(OLAHAN / "cuaca.csv", parse_dates=["tanggal"], index_col="tanggal")
    kurs = pd.read_csv(OLAHAN / "kurs.csv", parse_dates=["tanggal"], index_col="tanggal")
    fitur, kelompok = buat_fitur(harga, cuaca, kurs)
    lengkap = fitur.dropna()
    lengkap.join(tambah_target(harga)).to_csv(OLAHAN / "fitur.csv")
    print(f"{len(lengkap)} baris lengkap dari {len(fitur)}, mulai {lengkap.index.min():%Y-%m-%d}")
    if fitur.loc[lengkap.index.min():].isna().any().any():
        raise ValueError("Ada fitur kosong di tengah riwayat")
    for nama, kolom in kelompok.items():
        print(f"{nama} ({len(kolom)}): {', '.join(kolom)}")


if __name__ == "__main__":
    main()
