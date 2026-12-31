"""
Pembuat dataset hasil tangkapan ikan.

SUMBER DATA:
- Cuaca (suhu udara dan curah hujan): NYATA dari NASA POWER
  bila file cuaca_nasa_power.csv ada (jalankan fetch_nasa_power.py dulu).
  Jika file tidak ada, cuaca juga disimulasikan (hanya untuk uji coba).
- Musim: diturunkan dari bulan pada tanggal. Pengali musim (Barat rendah,
  Peralihan I dan Timur tinggi) diasumsikan mengikuti pola kembung di PPP
  Lempasing (Sari dkk., 2021): musim Maret-September, rendah pada Desember.
- Durasi melaut dan hasil tangkapan: SINTETIS (data tangkapan per trip yang
  terbuka untuk umum tidak tersedia). Pola dibuat mengikuti temuan umum
  literatur: musim, hujan, suhu, dan durasi memengaruhi hasil.
Di jurnal, bagian ini HARUS dinyatakan sebagai data sintetis.
"""
import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)


def musim(b):
    if b in (12, 1, 2):
        return "Barat"
    if b in (3, 4, 5):
        return "Peralihan I"
    if b in (6, 7, 8):
        return "Timur"
    return "Peralihan II"


if os.path.exists("cuaca_nasa_power.csv"):
    cuaca = pd.read_csv("cuaca_nasa_power.csv", parse_dates=["tanggal"])
    sumber_cuaca = "NASA POWER (nyata)"
else:
    tgl = pd.date_range("2023-01-01", "2025-12-31")
    mus = np.array([musim(b) for b in tgl.month])
    cuaca = pd.DataFrame({
        "tanggal": tgl,
        "suhu_udara_c": np.clip(rng.normal(27.5, 1.2, len(tgl)), 24, 32),
        "curah_hujan_mm": np.clip(rng.gamma(1.2, 6, len(tgl))
                                  * np.where(mus == "Barat", 2.2, 0.8), 0, 120),
    })
    sumber_cuaca = "simulasi (uji coba)"

cuaca = cuaca.sort_values("tanggal").reset_index(drop=True)
n = len(cuaca)
musim_arr = np.array([musim(b) for b in cuaca["tanggal"].dt.month])
suhu = cuaca["suhu_udara_c"].values
hujan = cuaca["curah_hujan_mm"].values
durasi = np.clip(rng.normal(8, 2.5, n), 2, 16)

f_musim = pd.Series(musim_arr).map(
    {"Barat": 0.45, "Peralihan I": 1.25, "Timur": 1.20, "Peralihan II": 0.85}
).values
e_suhu = np.exp(-0.5 * ((suhu - np.median(suhu)) / 2.0) ** 2)
e_hujan = 1 - np.clip(hujan / 150, 0, 0.45)
e_durasi = 1 - np.exp(-durasi / 5.0)

hasil = 55 * f_musim * e_suhu * e_hujan * e_durasi \
    * rng.lognormal(0, 0.2, n)
hasil = np.clip(hasil, 3, None)

df = pd.DataFrame({
    "tanggal": cuaca["tanggal"].dt.strftime("%Y-%m-%d"),
    "musim": musim_arr,
    "suhu_udara_c": np.round(suhu, 1),
    "curah_hujan_mm": np.round(hujan, 1),
    "durasi_melaut_jam": durasi.round(1),
    "hasil_tangkapan_kg": hasil.round(1),
})
df.to_csv("data_tangkapan_ikan.csv", index=False)
print("Sumber cuaca:", sumber_cuaca, "| jumlah baris:", len(df))
print(df.describe().round(2).to_string())
