"""Hitung patokan pada masa validasi 2024-2025. Jalankan: python src/hitung_patokan.py"""
from evaluasi import ringkas, tebak_tetap, validasi
from siapkan_data import TARGET, baca_harga, tambah_target


def main():
    harga = baca_harga()
    data = tambah_target(harga)
    # Pembanding kedua, sekaligus bukti bahwa cara uji bisa membandingkan model.
    data["rata_5_hari"] = harga[TARGET].rolling(5).mean()
    hasil = validasi(data, {
        "tetap": tebak_tetap,
        "rata_5_hari": lambda latih, uji: uji["rata_5_hari"],
    })
    print(ringkas(hasil).round(1).to_string())
    print("\nMAE per triwulan (Rp/kg)")
    print(hasil.groupby(["lipatan", "model"])["meleset"].mean().unstack().round(0).to_string())


if __name__ == "__main__":
    main()
