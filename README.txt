CARA MENJALANKAN (di laptop, perlu Python 3.10+)

Pertama kali:
   pip install -r requirements.txt

A. Ambil data cuaca nyata dari NASA POWER (butuh internet)
   1. Buka fetch_nasa_power.py, ganti LAT dan LON dengan koordinat pantaimu
      (Google Maps: klik kanan di titik pantai, salin angka koordinat paling atas).
   2. python fetch_nasa_power.py        -> menghasilkan cuaca_nasa_power.csv

B. Bangun data, model, dan analisis (urutan harus begini)
   python generate_data.py              -> data_tangkapan_ikan.csv
   python train_model.py                -> model_rf.pkl, metrik.json, 2 gambar
   python analisis_tambahan.py          -> analisis.json + gambar tambahan
   python uji_blackbox.py               -> blackbox.json

C. Jalankan web demo
   streamlit run app.py                 -> terbuka otomatis di browser
   (jalankan dari dalam folder proyek; berhenti dengan Ctrl+C)

Setelah B selesai, zip seluruh folder ini dan kirim ke Claude agar naskah jurnal
dibuat ulang dengan angka yang benar.

SUMBER DATA (untuk dijelaskan saat presentasi)
- Suhu udara dan curah hujan harian : NASA POWER (nyata)
- Musim                             : diturunkan dari tanggal
- Durasi melaut dan hasil tangkapan : SINTETIS (dibangkitkan dengan rumus di generate_data.py)
