"""Grafik untuk README dan notebook. Jalankan: python src/grafik.py

Membaca hasil yang sudah tersimpan di data/olahan; tidak melatih atau menguji ulang model.
"""
import matplotlib.pyplot as plt
import pandas as pd

from evaluasi import AWAL_UJI, AWAL_VALIDASI
from siapkan_data import AKAR, OLAHAN, TARGET, baca_harga, tambah_target

GAMBAR = AKAR / "docs" / "gambar"
BIRU, ABU, TINTA, REDUP, GARIS = "#257de0", "#b5b5b5", "#191919", "#666666", "#e6e6e6"
MODEL_TERPILIH = "ridge 2 +mataram"
SUMBER = "Sumber: PIHPS Nasional, Bank Indonesia (diolah)"

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
    "font.size": 11, "text.color": TINTA, "axes.labelcolor": REDUP,
    "xtick.color": REDUP, "ytick.color": REDUP, "axes.edgecolor": GARIS,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.axisbelow": True, "grid.color": GARIS, "grid.linewidth": 1,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "lines.linewidth": 2, "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
    "figure.facecolor": "white", "savefig.dpi": 160,
})


def rp(nilai, _=None):
    return f"Rp{nilai:,.0f}".replace(",", ".")


def judul(ax, utama, sub):
    ax.set_title(utama, loc="left", fontsize=14, fontweight="bold", pad=30)
    ax.text(0, 1.035, sub, transform=ax.transAxes, color=REDUP, fontsize=10.5)
    ax.figure.supxlabel(SUMBER, x=0.01, ha="left", color=REDUP, fontsize=9)


def baca_hasil(nama):
    return pd.read_csv(OLAHAN / f"{nama}.csv", parse_dates=["tanggal"], index_col="tanggal")


def riwayat_harga():
    s = baca_harga()[TARGET]
    fig, ax = plt.subplots(figsize=(10, 4.8), layout="constrained")
    ax.plot(s.index, s, color=BIRU, linewidth=1.6)
    ax.set_ylim(0, 150000)
    for awal, nama in ((s.index[0], "Data latih awal"), (AWAL_VALIDASI, "Pemilihan model"), (AWAL_UJI, "Uji akhir")):
        if awal != s.index[0]:
            ax.axvline(awal, color=REDUP, linewidth=1)
        ax.text(awal + pd.Timedelta(days=15), 146000, nama, color=REDUP, va="top", fontsize=10)
    puncak = s.idxmax()
    ax.annotate(f"{rp(s.max())}\nMaret 2025", (puncak, s.max()), xytext=(-10, -2),
                textcoords="offset points", ha="right", va="top", fontsize=10)
    ax.yaxis.set_major_formatter(rp)
    ax.grid(axis="y")
    judul(ax, "Harga cabai rawit bisa berlipat dalam hitungan minggu",
          "Harga per kg di Lombok Timur, 2020–2026")
    return fig


def pengaruh_fitur():
    mae = baca_hasil("hasil_validasi").groupby("model")["meleset"].mean()
    ridge = mae[mae.index.str.startswith("ridge")].sort_index()
    label = ["Harga sebelumnya", "+ harga Mataram", "+ musim", "+ kalender hari besar",
             "+ komoditas lain", "+ hujan", "+ kurs"]
    fig, ax = plt.subplots(figsize=(10, 4.8), layout="constrained")
    warna = [BIRU if m == MODEL_TERPILIH else ABU for m in ridge.index]
    ax.barh(label, ridge, color=warna, height=0.55)
    for i, v in enumerate(ridge):
        ax.text(min(v, 6700) - 80, i, rp(v), va="center", ha="right", fontsize=10,
                color="white" if ridge.index[i] == MODEL_TERPILIH else TINTA)
    ax.axvline(mae["tetap"], color=REDUP, linewidth=1.5, linestyle=(0, (4, 2.7)))
    ax.text(mae["tetap"] + 90, 3, f"Patokan\n\"harga tetap\"\n{rp(mae['tetap'])}", color=REDUP, va="center", fontsize=10)
    ax.set_xlim(0, 8100)
    ax.invert_yaxis()
    ax.tick_params(axis="y", labelcolor=TINTA)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    judul(ax, "Harga Mataram memberi perbaikan terbesar",
          "Rata-rata meleset per kg, model Ridge, 2024–2025. Fitur ditambah satu per satu; biru = model terpilih")
    return fig


def per_triwulan():
    v = baca_hasil("hasil_validasi")
    v = v[v["model"].isin(["tetap", MODEL_TERPILIH])].replace({"model": {MODEL_TERPILIH: "ridge"}})
    t = pd.concat([v, baca_hasil("hasil_uji_akhir")]).groupby(["lipatan", "model"])["meleset"].mean().unstack()
    fig, ax = plt.subplots(figsize=(10, 4.8), layout="constrained")
    x = range(len(t))
    ax.bar([i - .2 for i in x], t["tetap"], width=.36, color=ABU, label="Patokan \"harga tetap\"")
    ax.bar([i + .2 for i in x], t["ridge"], width=.36, color=BIRU, label="Model (Ridge)")
    ax.axvline(7.5, color=REDUP, linewidth=1)
    ax.text(7.6, 17600, "Uji akhir", color=REDUP, va="top", fontsize=10)
    ax.text(7.4, 17600, "Pemilihan model", color=REDUP, va="top", ha="right", fontsize=10)
    ax.set_xticks(list(x), [f"T{n[-1]}\n{n[:4]}" if n.endswith("1") else f"T{n[-1]}" for n in t.index])
    ax.set_ylim(0, 18000)
    ax.yaxis.set_major_formatter(rp)
    ax.grid(axis="y")
    ax.legend(facecolor="white", edgecolor="none", framealpha=1, loc="upper left", fontsize=10)
    menang = int((t["ridge"] < t["tetap"]).sum())
    judul(ax, f"Model lebih baik di {menang} dari {len(t)} triwulan",
          "Rata-rata meleset per kg; makin rendah makin baik")
    return fig


def tebakan_2026():
    h = baca_hasil("hasil_uji_akhir")
    tujuan = tambah_target(baca_harga())["tanggal_target"]
    d = h[h["model"] == "ridge"].join(tujuan).set_index("tanggal_target")
    fig, ax = plt.subplots(figsize=(10, 4.8), layout="constrained")
    ax.plot(d.index, d["target"], color=TINTA, label="Harga sebenarnya")
    ax.plot(d.index, d["prediksi"], color=BIRU, label="Tebakan model, dibuat 7 hari data sebelumnya")
    ax.set_ylim(0, 110000)
    ax.yaxis.set_major_formatter(rp)
    ax.set_xticks(pd.date_range("2026-01-01", "2026-12-01", freq="MS"),
                  ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"])
    ax.grid(axis="y")
    ax.legend(facecolor="white", edgecolor="none", framealpha=1, loc="upper right", fontsize=10)
    judul(ax, "Model mengikuti arah, tetapi terlambat saat harga melonjak",
          "Harga per kg di Lombok Timur pada uji akhir 2026")
    return fig


SEMUA = {"1_riwayat_harga": riwayat_harga, "2_pengaruh_fitur": pengaruh_fitur,
         "3_per_triwulan": per_triwulan, "4_tebakan_2026": tebakan_2026}


def main():
    GAMBAR.mkdir(parents=True, exist_ok=True)
    for nama, buat in SEMUA.items():
        fig = buat()
        fig.savefig(GAMBAR / f"{nama}.png")
        plt.close(fig)
        print(nama)


if __name__ == "__main__":
    main()
