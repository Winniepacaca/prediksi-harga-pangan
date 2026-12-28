"""Kapan model terpilih (Ridge: harga + Mataram) meleset, dan seberapa tahan hasilnya.

Hanya memakai masa validasi 2024-2025. Jalankan: python src/periksa_kesalahan.py
"""
import pandas as pd

from bandingkan_model import muat
from evaluasi import rentang_selisih, ringkas, tebak_tetap, validasi
from model import buat_ridge, penebak


def main():
    data, kelompok = muat()
    dasar = kelompok["harga"] + kelompok["mataram"]
    # Bagaimana bila harga Mataram baru tersedia sehari kemudian?
    telat = data[kelompok["mataram"]].shift(1).add_suffix("_telat")
    data = data.join(telat).dropna(subset=list(telat))
    hasil = validasi(data, {
        "tetap": tebak_tetap,
        "ridge": penebak(buat_ridge, dasar),
        "ridge Mataram telat 1 hari": penebak(buat_ridge, kelompok["harga"] + list(telat)),
        "ridge + musim": penebak(buat_ridge, dasar + kelompok["musim"]),
    })
    print(ringkas(hasil).round(1).to_string())
    for m in ("ridge", "ridge Mataram telat 1 hari"):
        print(f"{m} vs tetap, rentang 95%: {[round(x) for x in rentang_selisih(hasil, m)]}")
    print("ridge + musim vs ridge, rentang 95%:",
          [round(x) for x in rentang_selisih(hasil, "ridge + musim", patokan="ridge")])

    d = hasil[hasil["model"] == "ridge"].join(data["harga_kini"])
    d["naif"] = (d["harga_kini"] - d["target"]).abs()
    d["ubah"] = d["target"] / d["harga_kini"] - 1
    d["ubah_tebakan"] = d["prediksi"] / d["harga_kini"] - 1
    batas = [-1, -.2, -.05, .05, .2, 9]
    nama = ["turun >20%", "turun 5-20%", "hampir tetap", "naik 5-20%", "naik >20%"]
    d["gerak"] = pd.cut(d["ubah"], batas, labels=nama)
    print("\nMenurut perubahan harga sebenarnya")
    print(d.groupby("gerak", observed=False).agg(
        n=("ubah", "size"), MAE_tetap=("naif", "mean"), MAE_ridge=("meleset", "mean"),
        ubah_nyata=("ubah", "median"), ubah_tebakan=("ubah_tebakan", "median")).round(2).to_string())
    besar = d[d["ubah"].abs() > .05]
    print(f"\nArah benar saat harga bergerak >5%: {(besar['ubah'] * besar['ubah_tebakan'] > 0).mean():.0%} dari {len(besar)}")
    bulan = d.groupby(d.index.to_period("M"))[["naif", "meleset"]].mean()
    print("\nBulan paling meleset")
    print(bulan.nlargest(6, "meleset").round(0).to_string())
    tanpa = d[~d["lipatan"].eq("2025-T2")]
    print(f"\nTanpa 2025-T2: tetap {tanpa['naif'].mean():.0f}, ridge {tanpa['meleset'].mean():.0f}")


if __name__ == "__main__":
    main()
