"""Uji akhir 2026 untuk model yang SUDAH DIKUNCI: Ridge, fitur harga + Mataram.

Dijalankan sekali. Jangan mengubah model berdasarkan hasilnya; kalau diubah,
2026 bukan lagi ujian yang adil. Jalankan: python src/uji_akhir.py
"""
import pandas as pd

from bandingkan_model import muat
from evaluasi import lipatan_uji_akhir, rentang_selisih, ringkas, tebak_tetap, validasi
from model import buat_ridge, penebak
from siapkan_data import OLAHAN


def main():
    data, kelompok = muat()
    hasil = validasi(data, {
        "tetap": tebak_tetap,
        "ridge": penebak(buat_ridge, kelompok["harga"] + kelompok["mataram"]),
    }, bagi=lipatan_uji_akhir)
    hasil.to_csv(OLAHAN / "hasil_uji_akhir.csv")
    print(f"{hasil.index.min():%Y-%m-%d} s.d. {hasil.index.max():%Y-%m-%d}")
    print(ringkas(hasil).round(1).to_string())
    print("Rentang 95% keunggulan ridge:", [round(x) for x in rentang_selisih(hasil, "ridge")])
    print("\nMAE per triwulan")
    print(hasil.groupby(["lipatan", "model"])["meleset"].mean().unstack().round(0).to_string())

    d = hasil[hasil["model"] == "ridge"].join(data["harga_kini"])
    d["tetap"] = (d["harga_kini"] - d["target"]).abs()
    d["ubah"] = d["target"] / d["harga_kini"] - 1
    d["ubah_tebakan"] = d["prediksi"] / d["harga_kini"] - 1
    d["gerak"] = pd.cut(d["ubah"], [-1, -.2, -.05, .05, .2, 9],
                        labels=["turun >20%", "turun 5-20%", "hampir tetap", "naik 5-20%", "naik >20%"])
    print("\n" + d.groupby("gerak", observed=False).agg(
        n=("ubah", "size"), tetap=("tetap", "mean"), ridge=("meleset", "mean"),
        ubah_nyata=("ubah", "median"), ubah_tebakan=("ubah_tebakan", "median")).round(2).to_string())
    besar = d[d["ubah"].abs() > .05]
    print(f"\nArah benar saat bergerak >5%: {(besar['ubah'] * besar['ubah_tebakan'] > 0).mean():.0%} dari {len(besar)}")


if __name__ == "__main__":
    main()
