"""Tanggal hari besar menurut penetapan pemerintah Indonesia, 2020-2027.

Awal Ramadan 2027 adalah perkiraan (30 hari sebelum Idul Fitri di SKB 2027);
penetapan resminya menunggu sidang isbat.
"""
import pandas as pd

AWAL_RAMADAN = pd.to_datetime([
    "2020-04-24", "2021-04-13", "2022-04-03", "2023-03-23",
    "2024-03-12", "2025-03-01", "2026-02-19", "2027-02-08"])
IDUL_FITRI = pd.to_datetime([
    "2020-05-24", "2021-05-13", "2022-05-02", "2023-04-22",
    "2024-04-10", "2025-03-31", "2026-03-21", "2027-03-10"])
IDUL_ADHA = pd.to_datetime([
    "2020-07-31", "2021-07-20", "2022-07-10", "2023-06-29",
    "2024-06-17", "2025-06-06", "2026-05-27", "2027-05-17"])
# 2021: Maulid jatuh 19 Oktober; hari liburnya yang digeser ke 20 Oktober.
MAULID = pd.to_datetime([
    "2020-10-29", "2021-10-19", "2022-10-08", "2023-09-28",
    "2024-09-16", "2025-09-05", "2026-08-25", "2027-08-15"])
