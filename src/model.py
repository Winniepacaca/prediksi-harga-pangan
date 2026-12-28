"""Dua model. Keduanya menebak PERUBAHAN harga (log), lalu diubah kembali ke rupiah.

Menebak nol berarti sama dengan patokan "harga tetap", jadi model hanya perlu
belajar kapan harga akan bergerak.
"""
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from siapkan_data import HORIZON


def buat_ridge():
    # Kekuatan alpha dipilih di dalam data latih saja, dengan jarak 7 hari antar bagian.
    return GridSearchCV(
        make_pipeline(StandardScaler(), Ridge()),
        {"ridge__alpha": [1, 10, 100, 1000, 10000]},
        cv=TimeSeriesSplit(n_splits=5, gap=HORIZON),
        scoring="neg_mean_absolute_error",
    )


def buat_boosting():
    # Pengaturan sengaja sederhana dan ditetapkan di awal: datanya kecil.
    return HistGradientBoostingRegressor(
        loss="absolute_error", learning_rate=0.03, max_iter=200, max_leaf_nodes=8,
        min_samples_leaf=40, l2_regularization=1.0, early_stopping=False, random_state=0,
    )


def penebak(buat, kolom):
    """Ubah model scikit-learn menjadi fungsi(latih, uji) untuk evaluasi.validasi."""
    def tebak(latih, uji):
        model = buat().fit(latih[kolom], np.log(latih["target"] / latih["harga_kini"]))
        return uji["harga_kini"] * np.exp(model.predict(uji[kolom]))
    return tebak
