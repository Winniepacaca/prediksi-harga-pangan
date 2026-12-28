import numpy as np
import pandas as pd
import pytest

from evaluasi import AWAL_UJI, lipatan_uji_akhir, lipatan_validasi, ringkas, tebak_tetap, validasi
from siapkan_data import TARGET, bersihkan_harga, tambah_target


@pytest.fixture
def data():
    hari = pd.bdate_range("2023-01-02", "2026-06-30", name="tanggal")
    return tambah_target(pd.DataFrame({TARGET: np.arange(len(hari)) * 100.0 + 1000}, index=hari))


def baris(tanggal, wilayah, harga, tingkat="kelompok"):
    return dict(tanggal=pd.Timestamp(tanggal), wilayah=wilayah,
                komoditas="Cabai Rawit", tingkat=tingkat, harga_rp=harga)


def test_target_adalah_hari_data_ketujuh(data):
    assert data["target"].iloc[0] == data["harga_kini"].iloc[7]
    assert data["tanggal_target"].iloc[0] == data.index[7]
    assert data["target"].tail(7).isna().all()


def test_latih_tidak_melihat_masa_uji(data):
    lipatan = list(lipatan_validasi(data))
    assert len(lipatan) == 8
    for _, latih, uji in lipatan:
        assert latih["tanggal_target"].max() < uji.index.min()
        assert latih["target"].notna().all()


def test_tahun_2026_tidak_tersentuh_saat_validasi(data):
    for _, latih, uji in lipatan_validasi(data):
        assert latih["tanggal_target"].max() < AWAL_UJI
        assert uji["tanggal_target"].max() < AWAL_UJI


def test_model_tidak_menerima_jawaban(data):
    def model(latih, uji):
        assert "target" not in uji and "tanggal_target" not in uji
        return uji["harga_kini"]
    validasi(data, {"tetap": model})


def test_mae_patokan_benar(data):
    # Harga naik 100 per hari, jadi tebakan tetap selalu meleset 700.
    tabel = ringkas(validasi(data, {"tetap": tebak_tetap}))
    assert tabel.loc["tetap", "MAE"] == 700
    assert tabel.loc["tetap", "lebih_baik_persen"] == 0


def test_celah_diisi_dari_masa_lalu_saja():
    hasil = bersihkan_harga(pd.DataFrame([
        baris("2020-01-01", "Lombok Timur", 10), baris("2020-01-01", "Mataram", 11),
        baris("2020-01-02", "Lombok Timur", 20),
        baris("2020-01-03", "Lombok Timur", 30), baris("2020-01-03", "Mataram", 33),
        baris("2020-01-03", "Mataram", 99, "jenis"),
    ]))
    assert hasil["Mataram | Cabai Rawit"].tolist() == [11, 11, 33]


@pytest.mark.parametrize("rusak", [
    [baris("2020-01-01", "Lombok Timur", 0)],
    [baris("2020-01-01", "Lombok Timur", None)],
    [baris("2020-01-01", "Lombok Timur", 10)] * 2,
])
def test_data_rusak_ditolak(rusak):
    with pytest.raises(ValueError):
        bersihkan_harga(pd.DataFrame(rusak))


def test_uji_akhir_hanya_2026_dan_tanpa_kebocoran(data):
    lipatan = [x for x in lipatan_uji_akhir(data) if len(x[2])]
    assert [n for n, _, _ in lipatan] == ["2026-T1", "2026-T2"]
    for _, latih, uji in lipatan:
        assert uji.index.min() >= AWAL_UJI
        assert latih["tanggal_target"].max() < uji.index.min()
        assert uji["target"].notna().all()
