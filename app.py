
import json
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Prediksi Hasil Tangkapan Ikan",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Data & model ----------
paket = joblib.load("model_rf.pkl")
model, kolom = paket["model"], paket["kolom"]

with open("metrik.json", encoding="utf-8") as f:
    metrik = json.load(f)

data = pd.read_csv("data_tangkapan_ikan.csv")
rf = next(m for m in metrik["hasil"] if m["model"].startswith("Random"))

# Rentang input mengikuti dataset pelatihan
suhu_min = float(data["suhu_udara_c"].min())
suhu_max = float(data["suhu_udara_c"].max())
hujan_min = float(data["curah_hujan_mm"].min())
hujan_max = float(data["curah_hujan_mm"].max())
durasi_min = float(data["durasi_melaut_jam"].min())
durasi_max = float(data["durasi_melaut_jam"].max())

# ---------- Pilihan musim ----------
musim_options = {
    "Barat (Desember – Februari)": "Barat",
    "Peralihan I (Maret – Mei)": "Peralihan I",
    "Timur (Juni – Agustus)": "Timur",
    "Peralihan II (September – November)": "Peralihan II",
}

keterangan_musim = {
    "Barat": (
        "Umumnya periode lebih basah, dengan curah hujan "
        "dan angin yang relatif lebih tinggi."
    ),
    "Peralihan I": (
        "Masa peralihan dari musim Barat menuju musim Timur, "
        "dengan kondisi cuaca yang berubah-ubah."
    ),
    "Timur": (
        "Umumnya periode lebih kering, dipengaruhi "
        "pola angin muson Timur."
    ),
    "Peralihan II": (
        "Masa peralihan dari musim Timur menuju musim Barat, "
        "dengan perubahan pola cuaca."
    ),
}

# ---------- Styling UI ----------
st.markdown("""
<style>
    :root {
        --navy: #123746;
        --teal: #087f8c;
        --muted: #647985;
    }

    .stApp {
        background-color: #eaf4f7;
        background-image:
            radial-gradient(ellipse 19% 7% at 13% 11%, rgba(255,255,255,.88) 0 38%, transparent 72%),
            radial-gradient(ellipse 15% 6% at 23% 12%, rgba(255,255,255,.72) 0 38%, transparent 72%),
            radial-gradient(ellipse 18% 7% at 83% 8%, rgba(255,255,255,.78) 0 38%, transparent 72%),
            radial-gradient(ellipse 14% 6% at 91% 10%, rgba(255,255,255,.68) 0 38%, transparent 72%),
            radial-gradient(ellipse 100% 24% at 50% 100%, rgba(35,151,166,.19) 0%, rgba(35,151,166,0) 72%),
            radial-gradient(ellipse 90% 18% at 15% 100%, rgba(68,174,184,.13) 0%, transparent 72%),
            linear-gradient(180deg, #e4f2f7 0%, #f1f7f8 48%, #e1f0f2 100%);
        background-attachment: fixed;
    }

    .block-container {
        max-width: 1240px;
        padding-top: 3.5rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg, #e1f0f4 0%, #e9f4f5 58%, #d8edf0 100%
        );
        border-right: 1px solid rgba(54,119,135,.12);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #425c67;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    .hero {
        background:
            radial-gradient(ellipse at 82% 5%, rgba(178,239,239,.22) 0%, transparent 35%),
            linear-gradient(118deg, #103b4b 0%, #087f8c 62%, #20a59d 100%);
        padding: 30px 34px;
        border-radius: 20px;
        color: white;
        box-shadow: 0 9px 26px rgba(16,59,75,.13);
        margin-bottom: 18px;
    }

    .hero-kicker {
        color: #bde9e5;
        font-size: 11px;
        letter-spacing: 1.8px;
        text-transform: uppercase;
        font-weight: 800;
        margin-bottom: 8px;
    }

    .hero h1 {
        color: white;
        font-size: clamp(25px, 3vw, 35px);
        line-height: 1.18;
        margin: 0 0 9px 0;
        font-weight: 800;
    }

    .hero p {
        color: #e2f4f3;
        font-size: 14px;
        margin: 0;
    }

    .source-note {
        background: rgba(239,249,250,.94);
        border: 1px solid #c9e3e7;
        color: #355e68;
        padding: 13px 16px;
        border-radius: 12px;
        font-size: 12px;
        line-height: 1.6;
        margin: 0 0 20px 0;
    }

    .section-heading {
        color: var(--navy);
        font-size: 19px;
        font-weight: 800;
        margin: 0 0 3px 0;
    }

    .section-description {
        color: var(--muted);
        font-size: 12px;
        margin-bottom: 15px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255,255,255,.91);
        border: 1px solid rgba(190,215,221,.88);
        border-radius: 16px;
        box-shadow: 0 5px 20px rgba(20,75,90,.055);
        backdrop-filter: blur(7px);
    }

    div.stButton > button[kind="primary"],
    div[data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(90deg, #087f8c, #16a39a);
        border: 0;
        border-radius: 10px;
        color: white;
        font-weight: 750;
        min-height: 45px;
    }

    div.stButton > button[kind="primary"]:hover,
    div[data-testid="stFormSubmitButton"] > button:hover {
        background: #066b76;
        color: white;
        border: 0;
    }

    [data-testid="stMetric"] {
        background: rgba(239,247,249,.92);
        border: 1px solid #d5e6e9;
        padding: 13px 15px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #5e7480;
        font-size: 12px;
    }

    [data-testid="stMetricValue"] {
        color: #087f8c;
        font-weight: 800;
    }

    .result-card {
        background: linear-gradient(135deg, #e7f7f5 0%, #f5fbfa 100%);
        border: 1px solid #bfe5df;
        padding: 22px;
        border-radius: 15px;
        margin: 10px 0 12px 0;
    }

    .result-label {
        color: #47736f;
        font-size: 12px;
        font-weight: 750;
    }

    .result-value {
        color: #075b62;
        font-size: clamp(34px, 4vw, 43px);
        line-height: 1.2;
        font-weight: 850;
        margin: 5px 0;
    }

    .result-footnote {
        color: #5c7775;
        font-size: 11px;
    }

    .empty-result {
        background: rgba(239,248,249,.9);
        border: 1px dashed #b9d6dc;
        padding: 24px 20px;
        border-radius: 14px;
        color: #607681;
        text-align: center;
        margin: 10px 0 12px 0;
    }

    .empty-result strong {
        color: #244b58;
    }

    .small-note {
        color: #71838b;
        font-size: 11px;
        line-height: 1.55;
    }

    .footer {
        color: #81919a;
        font-size: 11px;
        text-align: center;
        padding-top: 24px;
    }

    div[data-testid="stNumberInput"] input {
        font-variant-numeric: tabular-nums;
    }

    @media (max-width: 700px) {
        .hero {
            padding: 23px 21px;
            border-radius: 16px;
        }

        .block-container {
            padding-top: 1rem;
        }
    }
        /* ===== Tema navy ===== */
    :root { --navy: #e8f1f8; --muted: #a9bfd1; }

        .stApp {
        background-color: #081a30;
        background-image:
            /* bayangan air laut di bawah */
            url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 200' preserveAspectRatio='none'%3E%3Cpath d='M0 90 Q150 50 300 90 T600 90 T900 90 T1200 90 V200 H0Z' fill='%235fd6d0' fill-opacity='.08'/%3E%3Cpath d='M0 130 Q150 100 300 130 T600 130 T900 130 T1200 130 V200 H0Z' fill='%235fd6d0' fill-opacity='.10'/%3E%3C/svg%3E"),
            /* awan tipis */
            radial-gradient(ellipse 18% 7% at 12% 12%, rgba(255,255,255,.13), transparent 70%),
            radial-gradient(ellipse 14% 6% at 22% 14%, rgba(255,255,255,.10), transparent 70%),
            radial-gradient(ellipse 20% 8% at 82% 9%, rgba(255,255,255,.12), transparent 70%),
            radial-gradient(ellipse 13% 5% at 92% 13%, rgba(255,255,255,.09), transparent 70%),
            radial-gradient(ellipse 16% 6% at 55% 28%, rgba(255,255,255,.06), transparent 70%),
            /* langit navy */
            linear-gradient(180deg, #050f1f 0%, #0b2442 55%, #0e3a5a 100%);
        background-repeat: no-repeat;
        background-position: bottom, center, center, center, center, center, center;
        background-size: 100% 220px, cover, cover, cover, cover, cover, cover;
        background-attachment: fixed;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #071528 0%, #0d2b47 100%);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #cfe0ee; }

    .source-note, .empty-result {
        background: #122b47;
        border-color: #2b4d6e;
        color: #cfe0ee;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(18,43,71,.85);
        border-color: #2b4d6e;
    }

    [data-testid="stMetric"] { background: #122b47; border-color: #2b4d6e; }
    [data-testid="stMetricLabel"] { color: #a9bfd1; }
    [data-testid="stMetricValue"] { color: #5fd6d0; }

    .result-card {
        background: linear-gradient(135deg, #0f3b4a 0%, #12485a 100%);
        border-color: #2a7d80;
    }

    .result-label, .result-footnote { color: #bde9e5; }
    .result-value { color: #ffffff; }
    .empty-result strong { color: #ffffff; }
    .small-note { color: #a9bfd1; }
    }
</style>
""", unsafe_allow_html=True)


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## 🐟 Tentang aplikasi")
    st.write(
        "Demo prediksi hasil tangkapan ikan kembung menggunakan "
        "model Random Forest Regression."
    )

    st.divider()
    st.markdown("**Ringkasan dataset**")
    st.metric("Jumlah data", f'{metrik["n_data"]:,}'.replace(",", ".") + " baris")
    st.metric("Data latih", f'{metrik["n_latih"]:,} baris')
    st.metric("Data uji", f'{metrik["n_uji"]:,} baris')

    st.divider()
    st.caption("📍 Lokasi acuan: Pantai Jagu, Lhokseumawe")
    st.caption("🗓️ Periode cuaca: 2023–2025")
    st.caption("Metode: Random Forest Regression")


# ---------- Header ----------
st.markdown("""
<div class="hero">
    <div class="hero-kicker">Sistem prediksi perikanan • Mini project</div>
    <h1>🐟 Prediksi Hasil Tangkapan Ikan</h1>
    <p>
        Perkirakan hasil tangkapan ikan kembung berdasarkan
        kondisi cuaca, musim, dan durasi melaut.
    </p>
</div>

<div class="source-note">
    <b>Catatan sumber data</b><br>
    Suhu udara dan curah hujan menggunakan data NASA POWER.
    Musim diturunkan dari tanggal. Durasi melaut dan hasil tangkapan
    bersifat sintetis untuk keperluan demonstrasi dan pengembangan model.
</div>
""", unsafe_allow_html=True)


# ---------- Input and result ----------
left, right = st.columns([1.08, 0.92], gap="large")

with left:
    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">⚙️ Input kondisi melaut</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-description">'
            'Pilih musim dan masukkan nilai parameter untuk melakukan prediksi.'
            '</div>',
            unsafe_allow_html=True,
        )

        # Pilihan musim berada di luar form agar keterangan berubah langsung
        pilihan_musim = st.selectbox(
            "Pilih musim",
            ["-- Pilih musim --"] + list(musim_options.keys()),
            index=0,
        )

        if pilihan_musim == "-- Pilih musim --":
            musim = None
            st.caption(
                "Pilih musim untuk melihat keterangan kondisi cuaca."
            )
        else:
            musim = musim_options[pilihan_musim]
            st.info(keterangan_musim[musim])

        # Form input parameter
        with st.form("form_prediksi"):

            st.markdown("**Parameter cuaca**")

            c1, c2 = st.columns(2)

            with c1:
                suhu = st.number_input(
                    "Suhu udara (°C)",
                    min_value=suhu_min,
                    max_value=suhu_max,
                    value=float(data["suhu_udara_c"].median()),
                    step=0.1,
                    format="%.1f",
                    help=f"Rentang dataset: {suhu_min:.1f}–{suhu_max:.1f} °C",
                )

            with c2:
                hujan = st.number_input(
                    "Curah hujan (mm/hari)",
                    min_value=hujan_min,
                    max_value=hujan_max,
                    value=float(data["curah_hujan_mm"].median()),
                    step=0.1,
                    format="%.1f",
                    help=f"Rentang dataset: {hujan_min:.1f}–{hujan_max:.1f} mm/hari",
                )

            st.markdown("**Parameter aktivitas melaut**")

            durasi = st.number_input(
                "Durasi melaut (jam)",
                min_value=durasi_min,
                max_value=durasi_max,
                value=float(data["durasi_melaut_jam"].median()),
                step=0.1,
                format="%.1f",
                help=f"Rentang dataset: {durasi_min:.1f}–{durasi_max:.1f} jam",
            )

            st.caption(
                "Batas nilai mengikuti nilai minimum dan maksimum "
                "pada dataset pelatihan."
            )

            submitted = st.form_submit_button(
                "🐟  Prediksi hasil tangkapan",
                type="primary",
                use_container_width=True,
            )


# ---------- Prediction result ----------
with right:
    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">📌 Hasil prediksi</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-description">'
            'Estimasi hasil tangkapan berdasarkan parameter yang dimasukkan.'
            '</div>',
            unsafe_allow_html=True,
        )

        if submitted and musim is None:

            st.warning("Silakan pilih musim terlebih dahulu sebelum melakukan prediksi.")

        elif submitted:

            x = pd.DataFrame([{
                "suhu_udara_c": suhu,
                "curah_hujan_mm": hujan,
                "durasi_melaut_jam": durasi,
                **{
                    f"musim_{m}": (m == musim)
                    for m in [
                        "Barat",
                        "Peralihan I",
                        "Timur",
                        "Peralihan II",
                    ]
                },
            }]).reindex(columns=kolom, fill_value=0)

            pred = max(0.0, float(model.predict(x)[0]))

            st.markdown(f"""
            <div class="result-card">
                <div class="result-label">
                    Perkiraan hasil tangkapan ikan kembung
                </div>
                <div class="result-value">{pred:,.1f} kg</div>
                <div class="result-footnote">
                    Estimasi model • MAE pengujian ±{rf["MAE"]:.2f} kg
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("**Parameter yang digunakan**")
            st.write(f"Musim: **{musim}**")
            st.write(f"Suhu udara: **{suhu:.1f} °C**")
            st.write(f"Curah hujan: **{hujan:.1f} mm/hari**")
            st.write(f"Durasi melaut: **{durasi:.1f} jam**")

        else:

            st.markdown("""
            <div class="empty-result">
                <div style="font-size:30px; margin-bottom:8px;">🐟</div>
                <strong>Hasil prediksi akan tampil di sini</strong><br>
                <span class="small-note">
                    Isi parameter di panel sebelah kiri,
                    lalu tekan tombol prediksi.
                </span>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("**Alur penggunaan**")
            st.markdown(
                "1. Pilih musim.<br>"
                "2. Masukkan suhu, curah hujan, dan durasi melaut.<br>"
                "3. Tekan tombol prediksi untuk melihat estimasi.",
                unsafe_allow_html=True,
            )

        st.caption(
            "Hasil merupakan estimasi model berdasarkan data sintetis "
            "untuk hasil tangkapan, bukan jaminan hasil tangkapan aktual."
        )

# ---------- Fitur tambahan ----------
if submitted and musim is not None:

    def hitung(m, d):
        baris = {
            "suhu_udara_c": suhu,
            "curah_hujan_mm": hujan,
            "durasi_melaut_jam": d,
            f"musim_{m}": 1,
        }
        xx = pd.DataFrame([baris]).reindex(columns=kolom, fill_value=0)
        return float(model.predict(xx)[0])

    # 1. Rentang tebakan pohon
    xa = x.to_numpy(dtype=float)
    tebakan = pd.Series([p.predict(xa)[0] for p in model.estimators_])
    st.info(
        f"Sebagian besar (80%) pohon menebak antara "
        f"{tebakan.quantile(0.10):.1f} dan {tebakan.quantile(0.90):.1f} kg."
    )

    g1, g2 = st.columns(2)

    # 2. Perbandingan 4 musim
    with g1:
        st.markdown("**Perbandingan 4 musim (kg)**")
        semua = ["Barat", "Peralihan I", "Timur", "Peralihan II"]
        st.bar_chart(pd.Series({m: hitung(m, durasi) for m in semua}))

    # 3. Pengaruh lama melaut
    with g2:
        st.markdown(f"**Lama melaut (jam), musim {musim}**")
        st.line_chart(pd.Series({d: hitung(musim, d) for d in range(2, 16)}))

    # 4. Riwayat prediksi
    st.session_state.setdefault("riwayat", [])
    st.session_state["riwayat"].append({
        "Musim": musim,
        "Suhu (°C)": round(suhu, 1),
        "Hujan (mm)": round(hujan, 1),
        "Durasi (jam)": round(durasi, 1),
        "Hasil (kg)": round(pred, 1),
    })
    st.markdown("**Riwayat prediksi**")
    st.dataframe(pd.DataFrame(st.session_state["riwayat"]), use_container_width=True)


# ---------- Model performance ----------
st.markdown("---")

st.markdown(
    '<div class="section-heading">📊 Performa model</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Ringkasan evaluasi Random Forest Regression pada data pengujian '
    'dan cross-validation.'
    '</div>',
    unsafe_allow_html=True,
)

m1, m2, m3, m4 = st.columns(4)

m1.metric("R²", f'{rf["R2"]:.4f}')
m2.metric("MAE", f'{rf["MAE"]:.2f} kg')
m3.metric("RMSE", f'{rf["RMSE"]:.2f} kg')
m4.metric("Cross-validation R²", f'{metrik["cv5_r2_mean"]:.4f}')

st.caption(
    "Random Forest Regression dipilih sebagai model utama berdasarkan "
    "hasil evaluasi. Nilai metrik menunjukkan kinerja pada data pengujian, "
    "bukan jaminan akurasi untuk kondisi nyata."
)


# ---------- Analysis ----------
with st.expander("🔎 Lihat informasi dan analisis model", expanded=False):

    tab1, tab2 = st.tabs([
        "Kepentingan fitur",
        "Perbandingan model"
    ])

    with tab1:
        st.markdown("**Kepentingan fitur pada Random Forest**")

        fi = pd.Series(
            metrik["feature_importance"]
        ).sort_values(ascending=True)

        st.bar_chart(
            fi,
            horizontal=True,
            height=300
        )

        st.caption(
            "Nilai menunjukkan kontribusi relatif fitur dalam model "
            "Random Forest; bukan hubungan sebab-akibat."
        )

    with tab2:
        st.markdown("**Hasil evaluasi model**")

        tabel = pd.DataFrame(
            metrik["hasil"]
        ).set_index("model")

        st.dataframe(
            tabel.style.format({
                "MAE": "{:.2f}",
                "RMSE": "{:.2f}",
                "R2": "{:.4f}",
            }),
            use_container_width=True,
        )


# ---------- Footer ----------
st.markdown(
    '<div class="footer">'
    'Mini Project Prediksi Hasil Tangkapan Ikan • '
    'Data cuaca NASA POWER • Model Random Forest'
    '</div>',
    unsafe_allow_html=True,
)
