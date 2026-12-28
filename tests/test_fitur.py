import numpy as np
import pandas as pd
import pytest

from fitur import MATARAM, buat_fitur, fitur_kalender, sampai_kemarin
from hari_besar import AWAL_RAMADAN, IDUL_FITRI
from siapkan_data import TARGET


@pytest.fixture
def mentah():
    acak = np.random.default_rng(0)
    kerja = pd.bdate_range("2022-01-03", "2023-12-29", name="tanggal")
    harian = pd.date_range("2021-06-01", "2023-12-31", name="tanggal")
    kolom = [TARGET, MATARAM, "Lombok Timur | Cabai Merah", "Lombok Timur | Bawang Merah"]
    harga = pd.DataFrame(np.exp(10 + acak.normal(0, .05, (len(kerja), 4)).cumsum(0)), kerja, kolom)
    cuaca = pd.DataFrame({"Selong | hujan_mm": acak.gamma(1, 5, len(harian))}, harian)
    kurs = pd.DataFrame({"USD": 15000 + acak.normal(0, 50, len(kerja)).cumsum()}, kerja)
    return harga, cuaca, kurs


@pytest.mark.parametrize("posisi", [150, 263, 400])
def test_mengacak_masa_depan_tidak_mengubah_fitur(mentah, posisi):
    harga, cuaca, kurs = mentah
    t = harga.index[posisi]
    asli = buat_fitur(harga, cuaca, kurs)[0].loc[:t]
    h, c, k = harga.copy(), cuaca.copy(), kurs.copy()
    h.loc[h.index > t] *= 9
    c.loc[c.index >= t] += 999   # cuaca hari ini pun belum boleh dipakai
    k.loc[k.index >= t] *= 9     # begitu juga kurs hari ini
    pd.testing.assert_frame_equal(asli, buat_fitur(h, c, k)[0].loc[:t])


def test_harga_hari_ini_memang_dipakai(mentah):
    harga, cuaca, kurs = mentah
    t = harga.index[300]
    h = harga.copy()
    h.loc[t] *= 2
    assert buat_fitur(h, cuaca, kurs)[0].loc[t, "ubah_1"] != buat_fitur(*mentah)[0].loc[t, "ubah_1"]


def test_tidak_ada_fitur_kosong_setelah_pemanasan(mentah):
    fitur, kelompok = buat_fitur(*mentah)
    assert not fitur.iloc[60:].isna().any().any()
    assert sorted(sum(kelompok.values(), [])) == sorted(fitur.columns)


def test_sampai_kemarin_kosong_bila_belum_ada_riwayat():
    tabel = pd.DataFrame({"a": [1.0, 2.0]}, index=pd.to_datetime(["2020-01-02", "2020-01-03"]))
    hasil = sampai_kemarin(tabel, pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"]))
    assert np.isnan(hasil["a"].iloc[0]) and hasil["a"].iloc[1:].tolist() == [1, 2]


def test_kalender_melihat_perkiraan_tanggal_target():
    # 7 hari kerja setelah 1 Maret 2024 adalah 12 Maret 2024, awal Ramadan.
    f = fitur_kalender(pd.to_datetime(["2024-02-29", "2024-03-01"]))
    assert f["ramadan"].tolist() == [0, 1]
    assert f["jelang_ramadan"].tolist() == [1, 0]


def test_panjang_ramadan_masuk_akal():
    assert set((IDUL_FITRI - AWAL_RAMADAN).days) <= {29, 30}
