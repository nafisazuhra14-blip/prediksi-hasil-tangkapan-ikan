"""Uji black box otomatis untuk app.py versi tampilan baru. Hasil: blackbox.json"""
import json
import pandas as pd
from streamlit.testing.v1 import AppTest

# Gunakan nilai uji di dalam rentang slider yang berasal dari dataset.
data = pd.read_csv("data_tangkapan_ikan.csv")

def batas(kolom):
    return float(data[kolom].min()), float(data[kolom].max())

smin, smax = batas("suhu_udara_c")
hmin, hmax = batas("curah_hujan_mm")
dmin, dmax = batas("durasi_melaut_jam")

def nilai(fraksi, minimum, maksimum):
    return round(minimum + fraksi * (maksimum - minimum), 1)

kasus = [
    ("U1", "Barat", nilai(0.25, smin, smax), nilai(0.20, hmin, hmax), nilai(0.25, dmin, dmax)),
    ("U2", "Peralihan I", nilai(0.50, smin, smax), nilai(0.40, hmin, hmax), nilai(0.50, dmin, dmax)),
    ("U3", "Timur", nilai(0.75, smin, smax), nilai(0.00, hmin, hmax), nilai(0.75, dmin, dmax)),
    ("U4", "Peralihan II", nilai(1.00, smin, smax), nilai(0.60, hmin, hmax), nilai(1.00, dmin, dmax)),
    ("U5", "Timur", nilai(0.00, smin, smax), nilai(1.00, hmin, hmax), nilai(0.00, dmin, dmax)),
    ("U6", "Barat", nilai(0.50, smin, smax), nilai(0.80, hmin, hmax), nilai(0.40, dmin, dmax)),
]

hasil = []
for cid, musim, suhu, hujan, durasi in kasus:
    app = AppTest.from_file("app.py").run(timeout=60)
    app.selectbox[0].set_value(musim)
    slider = {item.label: item for item in app.slider}
    slider["Suhu udara (°C)"].set_value(suhu)
    slider["Curah hujan (mm/hari)"].set_value(hujan)
    slider["Durasi melaut (jam)"].set_value(durasi)
    app.button[0].click().run(timeout=60)
    hasil.append({
        "id": cid, "musim": musim, "suhu": suhu, "hujan": hujan,
        "durasi": durasi, "status": "LULUS" if len(app.exception) == 0 else "GAGAL",
        "error": len(app.exception)
    })

# Uji aplikasi pada kondisi awal tanpa menekan tombol prediksi.
app = AppTest.from_file("app.py").run(timeout=60)
hasil.append({
    "id": "U7", "musim": "(default)", "suhu": "-", "hujan": "-",
    "durasi": "-", "status": "LULUS" if len(app.exception) == 0 else "GAGAL",
    "error": len(app.exception)
})

with open("blackbox.json", "w", encoding="utf-8") as f:
    json.dump(hasil, f, indent=2, ensure_ascii=False)

for item in hasil:
    print(item)
print("\nHasil pengujian tersimpan di blackbox.json")
