"""
Unduh data cuaca harian NYATA dari NASA POWER (gratis, tanpa akun).

CARA PAKAI:
1. Ganti LAT dan LON dengan koordinat pantai/perairan yang kamu pilih
   (klik kanan di Google Maps -> angka koordinat paling atas).
2. Pastikan laptop terhubung internet, lalu jalankan:  python fetch_nasa_power.py
3. Hasil: cuaca_nasa_power.csv  (kirim file ini ke Claude / taruh di folder proyek)

Sumber data: NASA POWER (https://power.larc.nasa.gov), parameter
T2M (suhu udara 2 m) dan PRECTOTCORR (curah hujan terkoreksi).
"""
import json
import urllib.request
import pandas as pd

LAT = 5.177209659736748
LON = 97.15399965555508
MULAI = "20230101"
SELESAI = "20251231"

url = (
    "https://power.larc.nasa.gov/api/temporal/daily/point"
    f"?parameters=T2M,PRECTOTCORR&community=RE"
    f"&longitude={LON}&latitude={LAT}&start={MULAI}&end={SELESAI}&format=JSON"
)
print("Mengunduh dari NASA POWER ...")
with urllib.request.urlopen(url, timeout=120) as r:
    data = json.load(r)

p = data["properties"]["parameter"]
df = pd.DataFrame({
    "tanggal": pd.to_datetime(list(p["T2M"].keys()), format="%Y%m%d"),
    "suhu_udara_c": list(p["T2M"].values()),
    "curah_hujan_mm": list(p["PRECTOTCORR"].values()),
})
df = df.replace(-999, pd.NA).dropna()
df["tanggal"] = df["tanggal"].dt.strftime("%Y-%m-%d")
df.to_csv("cuaca_nasa_power.csv", index=False)
print(f"Selesai: {len(df)} baris -> cuaca_nasa_power.csv")
print(df.head())
