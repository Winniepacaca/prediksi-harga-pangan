import numpy as np
import pandas as pd
import pytest

from evaluasi import rentang_selisih, tebak_tetap, validasi
from model import buat_boosting, buat_ridge, penebak
from siapkan_data import TARGET, tambah_target


def buat_data(sinyal):
    """Harga acak; `petunjuk` membocorkan perubahan nyata hanya bila sinyal=True."""
    acak = np.random.default_rng(1)
    hari = pd.bdate_range("2021-01-01", "2026-03-31", name="tanggal")
    s = pd.Series(np.exp(10 + acak.normal(0, .03, len(hari)).cumsum()), hari)
    data = tambah_target(s.to_frame(TARGET))
    data["petunjuk"] = np.log(data["target"] / data["harga_kini"]).fillna(0) if sinyal else acak.normal(size=len(hari))
    return data


@pytest.mark.parametrize("buat", [buat_ridge, buat_boosting])
def test_model_menemukan_sinyal_yang_jelas(buat):
    hasil = validasi(buat_data(True), {"tetap": tebak_tetap, "m": penebak(buat, ["petunjuk"])})
    mae = hasil.groupby("model")["meleset"].mean()
    assert mae["m"] < 0.5 * mae["tetap"]
    assert rentang_selisih(hasil, "m")[0] > 0


@pytest.mark.parametrize("buat", [buat_ridge, buat_boosting])
def test_model_tidak_menang_dari_derau(buat):
    hasil = validasi(buat_data(False), {"tetap": tebak_tetap, "m": penebak(buat, ["petunjuk"])})
    assert rentang_selisih(hasil, "m")[0] <= 0
