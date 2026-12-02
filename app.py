import datetime
import html
import math
import os
import time

import altair as alt
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Celestial Hotel",
    layout="wide",
    initial_sidebar_state="expanded",
)

URUTAN_BULAN = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
SINGKAT = [b[:3] for b in URUTAN_BULAN]
BULAN_ID = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
            "Juli", "Agustus", "September", "Oktober", "November", "Desember"]

INK = "#1f2a44"
SLATE = "#6b7694"
ORANGE = "#ea6a1f"
TEAL = "#2aa7c9"
GREEN = "#3bb273"
RED = "#d64545"
VIOLET = "#8b7bd8"
AMBER = "#e9a23b"
TRACK = "#ece9f3"

# Bulan sabit + bintang: logo Celestial Hotel
LOGO_PATHS = """
<path class="ln" pathLength="1" d="M58 12 A36 36 0 1 0 84 60 A29 29 0 0 1 58 12 Z"/>
<path class="st" d="M72 20 L74.6 28.4 L83 31 L74.6 33.6 L72 42 L69.4 33.6 L61 31 L69.4 28.4 Z"/>
"""

# =====================================================================
# CSS
# =====================================================================
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

        html, body, [class*="css"], .stApp, button, input, select, textarea {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }
        .stApp {
            background:
                radial-gradient(900px 420px at 100% 0%, #fbe6ee 0%, rgba(251,230,238,0) 70%),
                #f5f3f9;
            color: #1f2a44;
        }
        header[data-testid="stHeader"] { background: transparent; }
        #MainMenu, footer { visibility: hidden; }
        .block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1240px; }
        h1, h2, h3, h4 { color: #1f2a44; letter-spacing: -0.01em; }
        h3 { font-size: 1.05rem !important; font-weight: 600 !important; }

        /* ---------- sidebar ---------- */
        section[data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #ece9f3; }
        .brand { display: flex; align-items: center; gap: 10px; padding: 4px 4px 18px 4px; }
        .brand svg { width: 34px; height: 34px; }
        .brand svg .ln { fill: none; stroke: #1f2a44; stroke-width: 5; stroke-linejoin: round; }
        .brand svg .st { fill: #ea6a1f; }
        .brand-name { font-weight: 700; font-size: 1.02rem; color: #1f2a44; line-height: 1.1; }
        .brand-sub { font-size: .7rem; color: #6b7694; letter-spacing: .08em; }

        section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px; }
        section[data-testid="stSidebar"] div[role="radiogroup"] label {
            width: 100%; padding: 10px 12px; border-radius: 10px; cursor: pointer;
            transition: background .15s;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child { display: none; }
        section[data-testid="stSidebar"] div[role="radiogroup"] label p { font-size: .9rem; color: #4c5775; font-weight: 500; }
        section[data-testid="stSidebar"] div[role="radiogroup"] label:hover { background: #f5f3f9; }
        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) { background: #fdeadf; }
        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p { color: #b4470f; font-weight: 600; }
        section[data-testid="stSidebar"] details { border: 1px solid #ece9f3; border-radius: 12px; }

        /* ---------- bar atas ---------- */
        .hello { font-size: 1.7rem; font-weight: 700; color: #1f2a44; margin: 0; line-height: 1.2; }
        .hello-sub { font-size: .85rem; color: #6b7694; margin: 6px 0 20px 0; max-width: 540px; line-height: 1.5; }
        .topright { display: flex; justify-content: flex-end; align-items: center; gap: 12px; padding-top: 4px; }
        .datechip { background: #fff; border-radius: 999px; padding: 8px 16px; font-size: .78rem; color: #4c5775; font-weight: 500;
                    box-shadow: 0 1px 2px rgba(31,42,68,.04), 0 6px 16px rgba(31,42,68,.05); }
        .avatar { width: 38px; height: 38px; border-radius: 50%; background: #1f2a44; color: #fff; display: grid; place-items: center;
                  font-weight: 600; font-size: .85rem; }
        .page-section { font-size: 1.15rem; font-weight: 600; color: #3a4668; margin: 0 0 12px 0; }

        /* ---------- kartu ---------- */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: #fff; border: none !important; border-radius: 16px !important;
            box-shadow: 0 1px 2px rgba(31,42,68,.04), 0 8px 24px rgba(31,42,68,.05);
        }
        .stat { background: #fff; border-radius: 16px; padding: 16px; display: flex; align-items: center; gap: 14px;
                box-shadow: 0 1px 2px rgba(31,42,68,.04), 0 8px 24px rgba(31,42,68,.05); }
        .ring { width: 52px; height: 52px; min-width: 52px; border-radius: 50%; display: grid; place-items: center; }
        .ring-in { width: 38px; height: 38px; border-radius: 50%; background: #fff; display: grid; place-items: center; }
        .ring-in svg { width: 16px; height: 16px; stroke-width: 2.2; fill: none; stroke-linecap: round; stroke-linejoin: round; }
        .stat-num { font-size: 1.4rem; font-weight: 700; color: #1f2a44; line-height: 1.1; font-variant-numeric: tabular-nums; }
        .stat-lbl { font-size: .74rem; color: #6b7694; margin-top: 3px; }

        div[data-testid="stMetric"] { background: #fff; border: 1px solid #ebe8f2; border-radius: 12px; padding: 12px 14px; }
        div[data-testid="stMetricLabel"] p { color: #6b7694; font-size: .78rem; }
        div[data-testid="stMetricValue"] { color: #1f2a44; font-weight: 700; font-variant-numeric: tabular-nums; }

        .stButton > button[kind="primary"] { background: #ea6a1f; border: none; border-radius: 10px; padding: 10px 22px; font-weight: 600; color: #fff; }
        .stButton > button[kind="primary"]:hover { background: #d85f17; }

        /* ---------- callout, chip ---------- */
        .note { background: #fff; border-radius: 16px; padding: 16px 18px;
                box-shadow: 0 1px 2px rgba(31,42,68,.04), 0 8px 24px rgba(31,42,68,.05); }
        .note-h { display: flex; align-items: center; gap: 9px; font-weight: 600; color: #1f2a44; font-size: .98rem; }
        .dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
        .note p { margin: 6px 0 0 0; color: #4c5775; font-size: .88rem; line-height: 1.55; }
        .chip { display: inline-block; font-size: .74rem; font-weight: 600; padding: 3px 10px; border-radius: 999px; }
        .c-orange { background: #fdeadf; color: #b4470f; }
        .c-slate { background: #e8eef7; color: #3a4c73; }
        .c-teal { background: #dff3f9; color: #12718d; }
        .c-green { background: #e0f4ea; color: #1f7a4d; }
        .c-red { background: #fbe4e4; color: #a32d2d; }

        /* ---------- gauge & bar staf ---------- */
        .gauge-wrap { text-align: center; padding: 4px 0 2px 0; }
        .gauge-cap { font-size: .78rem; color: #6b7694; text-align: center; }
        .bar-row { display: grid; grid-template-columns: 110px 1fr 34px; align-items: center; gap: 12px; margin: 14px 0; }
        .bar-name { font-size: .84rem; color: #4c5775; }
        .bar-track { height: 9px; background: #ece9f3; border-radius: 999px; overflow: hidden; }
        .bar-fill { height: 100%; background: #ea6a1f; border-radius: 999px; }
        .bar-val { font-weight: 700; color: #1f2a44; text-align: right; font-variant-numeric: tabular-nums; }

        /* ---------- tabel ---------- */
        .tbl-wrap { max-height: 440px; overflow: auto; border: 1px solid #ebe8f2; border-radius: 12px; background: #fff; }
        table.tbl { width: 100%; border-collapse: collapse; font-size: .82rem; }
        table.tbl th { position: sticky; top: 0; background: #faf9fc; color: #6b7694; font-weight: 600; text-align: left;
                       padding: 10px 14px; border-bottom: 1px solid #ebe8f2; white-space: nowrap; }
        table.tbl td { padding: 10px 14px; border-bottom: 1px solid #f2f0f7; color: #1f2a44; white-space: nowrap;
                       font-variant-numeric: tabular-nums; }
        table.tbl tr:last-child td { border-bottom: none; }
        table.tbl tr:hover td { background: #fbfaff; }
        .mini { display: inline-flex; align-items: center; gap: 8px; }
        .mini-track { width: 70px; height: 6px; background: #ece9f3; border-radius: 999px; overflow: hidden; }
        .mini-fill { height: 100%; border-radius: 999px; }

        /* ---------- intro ---------- */
        .intro { position: fixed; inset: 0; z-index: 999999; display: grid; place-items: center; background: #f5f3f9;
                 animation: out .6s ease 3.0s forwards; }
        .intro-in { text-align: center; }
        .intro svg { width: 110px; height: 110px; display: block; margin: 0 auto 18px auto; overflow: visible; }
        .intro .ln { fill: none; stroke: #1f2a44; stroke-width: 3.5; stroke-linejoin: round;
                     stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 1.4s cubic-bezier(.6,0,.2,1) forwards; }
        .intro .st { fill: #ea6a1f; opacity: 0; transform-box: fill-box; transform-origin: center;
                     animation: pop .6s cubic-bezier(.2,1.5,.4,1) 1.2s forwards; }
        .intro-name { font-size: 1.7rem; font-weight: 700; color: #1f2a44; opacity: 0; animation: show .6s ease 1.3s forwards; }
        .intro-hotel { font-size: .78rem; color: #6b7694; letter-spacing: .5em; margin-top: 2px; padding-left: .5em;
                       opacity: 0; animation: show .6s ease 1.6s forwards; }
        @keyframes draw { to { stroke-dashoffset: 0; } }
        @keyframes show { to { opacity: 1; } }
        @keyframes pop { from { opacity: 0; transform: scale(0) rotate(-45deg); } to { opacity: 1; transform: scale(1) rotate(0); } }
        @keyframes out { to { opacity: 0; visibility: hidden; } }
        @media (prefers-reduced-motion: reduce) {
            .intro, .intro * { animation-duration: .01s !important; animation-delay: 0s !important; }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# =====================================================================
# Intro logo (sekali per sesi)
# =====================================================================
if "intro_selesai" not in st.session_state:
    slot = st.empty()
    slot.markdown(
        f"""
        <div class="intro"><div class="intro-in">
            <svg viewBox="0 0 96 96" xmlns="http://www.w3.org/2000/svg">{LOGO_PATHS}</svg>
            <div class="intro-name">Celestial</div>
            <div class="intro-hotel">HOTEL</div>
        </div></div>
        """,
        unsafe_allow_html=True,
    )
    time.sleep(3.6)
    slot.empty()
    st.session_state["intro_selesai"] = True


# =====================================================================
# Data & model
# =====================================================================
@st.cache_resource
def load_model():
    return joblib.load("model/hotel_model.joblib")


@st.cache_data
def load_ringkasan_bulanan():
    csv_path = "data/hotel_bookings.csv"
    if not os.path.exists(csv_path):
        return None

    df = pd.read_csv(
        csv_path,
        usecols=["hotel", "arrival_date_month", "is_canceled", "adults", "children", "adr"],
    )
    df["children"] = df["children"].fillna(0)
    df["tamu"] = df["adults"] + df["children"]
    df["terisi"] = (df["is_canceled"] == 0).astype(int)

    rekap = (
        df.groupby("arrival_date_month", as_index=False)
        .agg(
            total_booking=("is_canceled", "count"),
            kamar_terisi=("terisi", "sum"),
            total_tamu_checkin=("tamu", lambda s: s[df.loc[s.index, "is_canceled"] == 0].sum()),
            rata_rata_adr=("adr", "mean"),
        )
    )
    rekap["tingkat_checkin (%)"] = (rekap["kamar_terisi"] / rekap["total_booking"]) * 100
    rekap["bulan_idx"] = rekap["arrival_date_month"].apply(
        lambda b: URUTAN_BULAN.index(b) if b in URUTAN_BULAN else 99
    )
    rekap = rekap.sort_values("bulan_idx").drop(columns=["bulan_idx"]).reset_index(drop=True)

    batas_ramai = rekap["kamar_terisi"].quantile(0.70)
    batas_sepi = rekap["kamar_terisi"].quantile(0.30)

    def label_musim(nilai):
        if nilai >= batas_ramai:
            return "Puncak Ramai (Peak Season)"
        if nilai <= batas_sepi:
            return "Sepi (Low Season)"
        return "Normal (Regular Season)"

    rekap["Kategori_Musim"] = rekap["kamar_terisi"].apply(label_musim)
    rekap["Peringkat_Ramai"] = rekap["kamar_terisi"].rank(ascending=False, method="min").astype(int)
    return rekap


model = load_model()
rekap_bulanan = load_ringkasan_bulanan()


# =====================================================================
# Logika bisnis (tidak diubah)
# =====================================================================
def hitung_kamar_dan_staf(
    jumlah_kamar_terisi: int,
    jumlah_tamu_checkin: int,
    total_kapasitas_kamar: int,
    ambang_okupansi: float,
    ambang_tamu_ramai: int,
):
    okupansi_persen = (
        (jumlah_kamar_terisi / total_kapasitas_kamar) * 100
        if total_kapasitas_kamar > 0
        else 0.0
    )
    ramai = (okupansi_persen >= ambang_okupansi) or (jumlah_tamu_checkin >= ambang_tamu_ramai)

    if jumlah_tamu_checkin == 0 and jumlah_kamar_terisi == 0:
        fo, hk, bell = 0, 0, 0
    else:
        fo = max(2, math.ceil(jumlah_tamu_checkin / 12))
        hk = max(2, math.ceil(jumlah_kamar_terisi / 10))
        bell = max(1, math.ceil(jumlah_tamu_checkin / 20))
        if ramai:
            fo += 2
            hk += 2
            bell += 1

    return {
        "okupansi_persen": okupansi_persen,
        "ramai": ramai,
        "fo": fo,
        "hk": hk,
        "bell": bell,
        "total_staf": fo + hk + bell,
    }


# =====================================================================
# Komponen tampilan
# =====================================================================
ARAH_NAIK = '<path d="M7 17 17 7M8 7h9v9"/>'
ARAH_TURUN = '<path d="M17 7 7 17M16 17H7V8"/>'


def kartu_stat(angka, label, persen, warna, arah):
    persen = max(0.0, min(100.0, persen))
    return f"""
    <div class="stat">
        <div class="ring" style="background: conic-gradient({warna} {persen}%, {TRACK} 0);">
            <div class="ring-in"><svg viewBox="0 0 24 24" stroke="{warna}">{arah}</svg></div>
        </div>
        <div><div class="stat-num">{angka}</div><div class="stat-lbl">{label}</div></div>
    </div>
    """


def gauge_svg(persen: float, warna: str = ORANGE) -> str:
    persen = max(0.0, min(100.0, persen))
    f = "Plus Jakarta Sans, sans-serif"
    return f"""
    <div class="gauge-wrap">
        <svg viewBox="0 0 200 118" width="100%" style="max-width:300px">
            <path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="{TRACK}" stroke-width="20" stroke-linecap="round" pathLength="100"/>
            <path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="{warna}" stroke-width="20" stroke-linecap="round"
                  pathLength="100" stroke-dasharray="{persen} 100"/>
            <text x="100" y="92" text-anchor="middle" font-size="30" font-weight="700" fill="{INK}" font-family="{f}">{persen:.0f}%</text>
            <text x="18" y="116" font-size="9" fill="{SLATE}" font-family="{f}">0%</text>
            <text x="165" y="116" font-size="9" fill="{SLATE}" font-family="{f}">100%</text>
        </svg>
    </div>
    """


def grafik_bulanan(df: pd.DataFrame, tinggi: int = 260):
    d = df.copy()
    d["Bulan"] = d["arrival_date_month"].str[:3]
    chart = (
        alt.Chart(d)
        .mark_bar(color=ORANGE, cornerRadiusTopLeft=5, cornerRadiusTopRight=5, size=22)
        .encode(
            x=alt.X("Bulan:N", sort=SINGKAT, title=None, axis=alt.Axis(labelAngle=0, domain=False, ticks=False)),
            y=alt.Y("kamar_terisi:Q", title=None, axis=alt.Axis(domain=False, ticks=False, gridColor="#efecf5")),
            tooltip=[alt.Tooltip("arrival_date_month:N", title="Bulan"),
                     alt.Tooltip("kamar_terisi:Q", title="Check-in", format=",")],
        )
        .properties(height=tinggi)
        .configure_view(strokeWidth=0)
        .configure_axis(labelColor=SLATE, labelFont="Plus Jakarta Sans", labelFontSize=11)
    )
    st.altair_chart(chart, use_container_width=True)


def callout(judul: str, isi: str, warna: str):
    st.markdown(
        f"""
        <div class="note">
            <div class="note-h"><span class="dot" style="background:{warna}"></span>{judul}</div>
            <p>{isi}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def chip(teks: str, kelas: str) -> str:
    return f'<span class="chip {kelas}">{html.escape(str(teks))}</span>'


def mini_bar(nilai: float, maks: float, warna: str, label: str) -> str:
    lebar = 0 if maks <= 0 else max(0.0, min(100.0, nilai / maks * 100))
    return (f'<span class="mini"><span class="mini-track"><span class="mini-fill" '
            f'style="width:{lebar:.0f}%;background:{warna};display:block"></span></span>{label}</span>')


def tabel_html(kepala: list, baris: list) -> str:
    th = "".join(f"<th>{html.escape(k)}</th>" for k in kepala)
    tr = "".join("<tr>" + "".join(f"<td>{sel}</td>" for sel in b) + "</tr>" for b in baris)
    return f'<div class="tbl-wrap"><table class="tbl"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def tabel_reservasi(df: pd.DataFrame) -> str:
    baris = []
    for _, r in df.iterrows():
        risiko = float(r["Risiko_Batal (%)"])
        warna = GREEN if risiko < 35 else (AMBER if risiko < 65 else RED)
        status = chip("Check-in", "c-green") if r["Status_Prediksi"] == "Terisi (Check-in)" else chip("Berisiko batal", "c-red")
        baris.append([
            html.escape(str(r["hotel"])),
            html.escape(str(r["arrival_date_month"])),
            f"{int(r['lead_time'])}",
            f"{int(r['adults'])}",
            f"{int(r['children'])}" if pd.notna(r["children"]) else "0",
            f"€{float(r['adr']):.0f}",
            status,
            mini_bar(risiko, 100, warna, f"{risiko:.1f}%"),
            f"{int(r['Estimasi_Kamar'])}",
        ])
    kepala = ["Hotel", "Bulan", "Lead time", "Dewasa", "Anak", "ADR", "Status", "Risiko batal", "Kamar"]
    return tabel_html(kepala, baris)


def tabel_musim(df: pd.DataFrame) -> str:
    maks = float(df["kamar_terisi"].max())
    baris = []
    for _, r in df.iterrows():
        kat = r["Kategori_Musim"]
        if "Puncak" in kat:
            kc = chip("Peak season", "c-orange")
        elif "Sepi" in kat:
            kc = chip("Low season", "c-teal")
        else:
            kc = chip("Regular", "c-slate")
        baris.append([
            f"#{int(r['Peringkat_Ramai'])}",
            html.escape(str(r["arrival_date_month"])),
            kc,
            f"{int(r['total_booking']):,}",
            mini_bar(float(r["kamar_terisi"]), maks, ORANGE, f"{int(r['kamar_terisi']):,}"),
            f"{r['tingkat_checkin (%)']:.1f}%",
            f"€{r['rata_rata_adr']:.2f}",
        ])
    kepala = ["Peringkat", "Bulan", "Musim", "Total booking", "Check-in", "Tingkat check-in", "Rata-rata ADR"]
    return tabel_html(kepala, baris)


def render_overview():
    cols = st.columns(5)
    tingkat = 0.0
    if rekap_bulanan is None:
        data = [("-", "Total booking", 0, ORANGE, ARAH_NAIK),
                ("-", "Total check-in", 0, TEAL, ARAH_TURUN),
                ("-", "Tingkat check-in", 0, AMBER, ARAH_NAIK),
                ("-", "Bulan terramai", 0, GREEN, ARAH_NAIK),
                ("-", "Rata-rata ADR", 0, VIOLET, ARAH_NAIK)]
    else:
        total_booking = int(rekap_bulanan["total_booking"].sum())
        total_checkin = int(rekap_bulanan["kamar_terisi"].sum())
        tingkat = (total_checkin / total_booking * 100) if total_booking else 0.0
        top = rekap_bulanan.sort_values("kamar_terisi", ascending=False).iloc[0]
        adr_rata = float(rekap_bulanan["rata_rata_adr"].mean())
        data = [
            (f"{total_booking:,}", "Total booking", 100, ORANGE, ARAH_NAIK),
            (f"{total_checkin:,}", "Total check-in", tingkat, TEAL, ARAH_TURUN),
            (f"{tingkat:.0f}%", "Tingkat check-in", tingkat, AMBER, ARAH_NAIK),
            (str(top["arrival_date_month"])[:3], "Bulan terramai", 100, GREEN, ARAH_NAIK),
            (f"€{adr_rata:.0f}", "Rata-rata ADR", min(100, adr_rata / 2), VIOLET, ARAH_NAIK),
        ]
    for kol, (a, l, p, w, ar) in zip(cols, data):
        kol.markdown(kartu_stat(a, l, p, w, ar), unsafe_allow_html=True)

    if rekap_bulanan is None:
        st.write("")
        st.warning("File `data/hotel_bookings.csv` tidak ditemukan, sehingga grafik historis tidak bisa ditampilkan.")
        return

    st.write("")
    kiri, kanan = st.columns([2.2, 1])
    with kiri:
        with st.container(border=True):
            st.markdown("### Check-in per bulan")
            grafik_bulanan(rekap_bulanan, 240)
    with kanan:
        with st.container(border=True):
            st.markdown("### Tingkat check-in")
            st.markdown(gauge_svg(tingkat), unsafe_allow_html=True)
            st.markdown('<div class="gauge-cap">dari seluruh booking historis</div>', unsafe_allow_html=True)
            st.write("")


def tampilkan_evaluasi_bulan_pilihan(bulan_dipilih: str):
    if rekap_bulanan is None:
        return
    baris = rekap_bulanan[rekap_bulanan["arrival_date_month"] == bulan_dipilih]
    if baris.empty:
        return

    d = baris.iloc[0]
    kategori = d["Kategori_Musim"]
    peringkat = int(d["Peringkat_Ramai"])
    top_str = ", ".join(
        rekap_bulanan.sort_values("kamar_terisi", ascending=False)["arrival_date_month"].head(3).tolist()
    )
    awal = f"{bulan_dipilih} ada di peringkat {peringkat} dari 12 bulan ({kategori}). "

    if "Puncak" in kategori:
        isi = awal + f"Check-in padat, jadi tambahkan shift staf dan batasi overbooking. Bulan terpadat: {top_str}."
        warna = ORANGE
    elif "Sepi" in kategori:
        isi = awal + f"Hunian cenderung rendah, cocok untuk promo kamar dan jadwal staf yang lebih ramping. Bulan terpadat: {top_str}."
        warna = TEAL
    else:
        isi = awal + f"Arus check-in relatif stabil, tetap pantau lonjakan akhir pekan. Bulan terpadat: {top_str}."
        warna = SLATE

    st.write("")
    callout(f"Evaluasi musim: {bulan_dipilih}", isi, warna)


def render_operasional_admin(kamar_terpakai, total_kapasitas, sisa_kamar, info, kamar_reservasi_ini=None):
    # baris angka kamar
    if kamar_reservasi_ini is not None:
        m1, m2, m3 = st.columns(3)
        m1.metric("Kamar untuk reservasi ini", f"{kamar_reservasi_ini}")
        m2.metric("Kamar terpakai", f"{kamar_terpakai} / {total_kapasitas}")
        m3.metric("Kamar tersedia", f"{sisa_kamar}")
    else:
        m1, m2 = st.columns(2)
        m1.metric("Kamar terpakai", f"{kamar_terpakai} / {total_kapasitas}")
        m2.metric("Kamar tersedia", f"{sisa_kamar}")
    st.write("")

    kiri, kanan = st.columns([1, 1.5])
    with kiri:
        with st.container(border=True):
            st.markdown("### Okupansi")
            st.markdown(gauge_svg(info["okupansi_persen"], ORANGE if info["ramai"] else TEAL), unsafe_allow_html=True)
            st.markdown(
                f'<div class="gauge-cap">{kamar_terpakai} dari {total_kapasitas} kamar</div>',
                unsafe_allow_html=True,
            )
            st.write("")

    with kanan:
        with st.container(border=True):
            st.markdown("### Kebutuhan staf")
            if info["ramai"]:
                st.markdown(
                    chip("Ramai check-in", "c-orange")
                    + ' <span style="font-size:.84rem;color:#4c5775">Aktifkan shift tambahan di setiap divisi.</span>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    chip("Normal", "c-slate")
                    + ' <span style="font-size:.84rem;color:#4c5775">Formasi staf reguler sudah cukup.</span>',
                    unsafe_allow_html=True,
                )
            divisi = [("Front Office", info["fo"]), ("Housekeeping", info["hk"]), ("Bellboy", info["bell"])]
            maks = max([n for _, n in divisi] + [1])
            baris = "".join(
                f'<div class="bar-row"><span class="bar-name">{nama}</span>'
                f'<div class="bar-track"><div class="bar-fill" style="width:{n / maks * 100:.0f}%"></div></div>'
                f'<span class="bar-val">{n}</span></div>'
                for nama, n in divisi
            )
            st.markdown(baris, unsafe_allow_html=True)
            st.markdown(
                f'<div style="font-size:.82rem;color:#6b7694">Total <b style="color:#1f2a44">{info["total_staf"]}</b> staf</div>',
                unsafe_allow_html=True,
            )
            st.write("")


# =====================================================================
# Sidebar: merek, navigasi, pengaturan
# =====================================================================
with st.sidebar:
    st.markdown(
        f"""
        <div class="brand">
            <svg viewBox="0 0 96 96" xmlns="http://www.w3.org/2000/svg">{LOGO_PATHS}</svg>
            <div><div class="brand-name">Celestial</div><div class="brand-sub">HOTEL</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    halaman = st.radio(
        "Navigasi",
        ["Ringkasan", "Simulasi reservasi", "Rekap harian (CSV)", "Evaluasi musim"],
        label_visibility="collapsed",
    )
    st.write("")
    with st.expander("Pengaturan hotel", expanded=False):
        nama_admin = st.text_input("Nama petugas", value="Admin")
        total_kamar_hotel = st.number_input("Total kapasitas kamar", min_value=10, max_value=1000, value=100, step=10)
        maks_tamu_kamar = st.number_input("Kapasitas tamu per kamar", min_value=1, max_value=6, value=2)
        st.caption("Batas deteksi ramai")
        ambang_okupansi = st.slider("Ambang okupansi (%)", min_value=30, max_value=100, value=75)
        ambang_tamu_ramai = st.number_input("Ambang tamu check-in (orang)", min_value=5, max_value=500, value=25)

# =====================================================================
# Bar atas
# =====================================================================
JUDUL = {
    "Ringkasan": "Gambaran umum okupansi dan check-in dari data historis Celestial Hotel.",
    "Simulasi reservasi": "Prediksi satu reservasi, lalu lihat dampaknya ke kamar dan staf hari ini.",
    "Rekap harian (CSV)": "Unggah daftar reservasi untuk memprediksi kamar terisi dan kebutuhan staf.",
    "Evaluasi musim": "Bulan ramai dan sepi berdasarkan data historis, untuk perencanaan jangka panjang.",
}
hari_ini = datetime.date.today()
tanggal_str = f"{hari_ini.day} {BULAN_ID[hari_ini.month - 1]} {hari_ini.year}"
inisial = (nama_admin.strip()[:1] or "A").upper()

t_kiri, t_kanan = st.columns([3, 1.2])
with t_kiri:
    st.markdown(
        f'<p class="hello">Halo, {html.escape(nama_admin)}</p><p class="hello-sub">{JUDUL[halaman]}</p>',
        unsafe_allow_html=True,
    )
with t_kanan:
    st.markdown(
        f'<div class="topright"><span class="datechip">{tanggal_str}</span><span class="avatar">{html.escape(inisial)}</span></div>',
        unsafe_allow_html=True,
    )

# =====================================================================
# Halaman
# =====================================================================
if halaman == "Ringkasan":
    render_overview()

elif halaman == "Simulasi reservasi":
    with st.container(border=True):
        st.subheader("Data reservasi")
        col1, col2, col3 = st.columns(3)

        with col1:
            hotel = st.selectbox("Tipe hotel", ["City Hotel", "Resort Hotel"])
            arrival_month = st.selectbox("Bulan kedatangan", URUTAN_BULAN, index=7)
            lead_time = st.number_input("Lead time (hari)", min_value=0, max_value=700, value=30)
            adr = st.number_input("Harga per malam / ADR (€)", min_value=0.0, max_value=5000.0, value=100.0)

        with col2:
            stays_weekend = st.number_input("Malam akhir pekan", min_value=0, max_value=30, value=1)
            stays_week = st.number_input("Malam hari kerja", min_value=0, max_value=50, value=2)
            adults = st.number_input("Jumlah dewasa", min_value=1, max_value=10, value=2)
            children = st.number_input("Jumlah anak-anak", min_value=0, max_value=10, value=0)

        with col3:
            meal = st.selectbox("Paket makan", ["BB", "HB", "FB", "SC"])
            market_segment = st.selectbox(
                "Segmen pasar",
                ["Online TA", "Offline TA/TO", "Groups", "Direct", "Corporate", "Complementary"],
            )
            deposit_type = st.selectbox("Tipe deposit", ["No Deposit", "Non Refund", "Refundable"])
            special_requests = st.slider("Permintaan khusus", 0, 5, 1)

    with st.container(border=True):
        st.subheader("Kondisi check-in hari ini")
        r1, r2 = st.columns(2)
        with r1:
            kamar_sudah_terisi_lain = st.number_input(
                "Kamar lain yang sudah terisi", min_value=0, max_value=total_kamar_hotel, value=0
            )
        with r2:
            tamu_checkin_lain = st.number_input(
                "Tamu check-in lain hari ini (orang)", min_value=0, max_value=1000, value=0
            )

    if st.button("Proses prediksi", type="primary"):
        data_input = pd.DataFrame(
            [{
                "hotel": hotel,
                "arrival_date_month": arrival_month,
                "meal": meal,
                "market_segment": market_segment,
                "deposit_type": deposit_type,
                "lead_time": lead_time,
                "stays_in_weekend_nights": stays_weekend,
                "stays_in_week_nights": stays_week,
                "adults": adults,
                "children": children,
                "adr": adr,
                "total_of_special_requests": special_requests,
            }]
        )

        pred = model.predict(data_input)[0]
        proba = model.predict_proba(data_input)[0]
        peluang_checkin = proba[0] * 100
        peluang_batal = proba[1] * 100

        total_tamu_ini = int(adults + children)
        kamar_reservasi_ini = math.ceil(total_tamu_ini / maks_tamu_kamar) if pred == 0 else 0
        tamu_checkin_ini = total_tamu_ini if pred == 0 else 0

        total_kamar_terpakai = kamar_sudah_terisi_lain + kamar_reservasi_ini
        total_tamu_checkin = tamu_checkin_lain + tamu_checkin_ini
        sisa_kamar = max(0, total_kamar_hotel - total_kamar_terpakai)

        info = hitung_kamar_dan_staf(
            jumlah_kamar_terisi=total_kamar_terpakai,
            jumlah_tamu_checkin=total_tamu_checkin,
            total_kapasitas_kamar=total_kamar_hotel,
            ambang_okupansi=float(ambang_okupansi),
            ambang_tamu_ramai=int(ambang_tamu_ramai),
        )

        st.write("")
        a, b, c = st.columns([1.5, 1, 1])
        with a:
            if pred == 0:
                callout("Diprediksi check-in", "Siapkan kamar dan masukkan tamu ke antrean check-in.", GREEN)
            else:
                callout("Berisiko dibatalkan", "Konfirmasi ulang reservasi atau siapkan kamar cadangan.", RED)
        with b:
            st.markdown(kartu_stat(f"{peluang_checkin:.1f}%", "Peluang check-in", peluang_checkin, GREEN, ARAH_TURUN),
                        unsafe_allow_html=True)
        with c:
            st.markdown(kartu_stat(f"{peluang_batal:.1f}%", "Risiko batal", peluang_batal, RED, ARAH_NAIK),
                        unsafe_allow_html=True)

        tampilkan_evaluasi_bulan_pilihan(arrival_month)

        st.write("")
        render_operasional_admin(
            kamar_terpakai=total_kamar_terpakai,
            total_kapasitas=total_kamar_hotel,
            sisa_kamar=sisa_kamar,
            info=info,
            kamar_reservasi_ini=kamar_reservasi_ini,
        )

elif halaman == "Rekap harian (CSV)":
    with st.container(border=True):
        st.subheader("Unggah daftar reservasi")
        file_csv = st.file_uploader("Pilih file CSV reservasi", type=["csv"])

    if file_csv is not None:
        df_csv = pd.read_csv(file_csv)
        kolom_wajib = [
            "hotel", "arrival_date_month", "meal", "market_segment", "deposit_type",
            "lead_time", "stays_in_weekend_nights", "stays_in_week_nights",
            "adults", "children", "adr", "total_of_special_requests",
        ]

        if all(k in df_csv.columns for k in kolom_wajib):
            bersih = df_csv[kolom_wajib].copy()
            bersih["children"] = bersih["children"].fillna(0)
            preds = model.predict(bersih)
            probas = model.predict_proba(bersih)[:, 1] * 100

            bersih["checkin"] = preds == 0
            bersih["tamu"] = bersih["adults"] + bersih["children"]
            bersih["kamar"] = bersih.apply(
                lambda r: math.ceil(r["tamu"] / maks_tamu_kamar) if r["checkin"] else 0,
                axis=1,
            )

            kamar_terisi_csv = int(bersih["kamar"].sum())
            tamu_checkin_csv = int(bersih.loc[bersih["checkin"], "tamu"].sum())
            sisa_csv = max(0, total_kamar_hotel - kamar_terisi_csv)

            info_csv = hitung_kamar_dan_staf(
                jumlah_kamar_terisi=kamar_terisi_csv,
                jumlah_tamu_checkin=tamu_checkin_csv,
                total_kapasitas_kamar=total_kamar_hotel,
                ambang_okupansi=float(ambang_okupansi),
                ambang_tamu_ramai=int(ambang_tamu_ramai),
            )

            st.write("")
            render_operasional_admin(
                kamar_terpakai=kamar_terisi_csv,
                total_kapasitas=total_kamar_hotel,
                sisa_kamar=sisa_csv,
                info=info_csv,
            )

            bersih["arrival_date_month"] = df_csv["arrival_date_month"]
            bulan_csv = (
                bersih.groupby("arrival_date_month", as_index=False)["kamar"]
                .sum()
                .sort_values("kamar", ascending=False)
            )
            if not bulan_csv.empty:
                b_top = bulan_csv.iloc[0]
                st.write("")
                callout(
                    "Bulan terramai di file ini",
                    f"{b_top['arrival_date_month']}, dengan estimasi {int(b_top['kamar'])} kamar terisi.",
                    ORANGE,
                )

            st.write("")
            st.markdown("### Tabel pantauan reservasi")
            filter_status = st.selectbox(
                "Filter status prediksi",
                ["Semua Data", "Terisi (Check-in)", "Berisiko Batal"],
            )

            hasil_tampil = df_csv[["hotel", "arrival_date_month", "lead_time", "adults", "children", "adr"]].copy()
            hasil_tampil["Status_Prediksi"] = [
                "Terisi (Check-in)" if p == 0 else "Berisiko Batal" for p in preds
            ]
            hasil_tampil["Risiko_Batal (%)"] = probas.round(1)
            hasil_tampil["Estimasi_Kamar"] = bersih["kamar"]

            if filter_status != "Semua Data":
                hasil_tampil = hasil_tampil[hasil_tampil["Status_Prediksi"] == filter_status]

            st.caption(f"Menampilkan {min(100, len(hasil_tampil))} dari {len(hasil_tampil):,} baris")
            st.markdown(tabel_reservasi(hasil_tampil.head(100)), unsafe_allow_html=True)
        else:
            st.warning("Kolom di dalam file CSV belum sesuai dengan fitur model.")

elif halaman == "Evaluasi musim":
    if rekap_bulanan is not None:
        urut = rekap_bulanan.sort_values("kamar_terisi", ascending=False).reset_index(drop=True)
        t1, t2, t3 = urut.iloc[0], urut.iloc[1], urut.iloc[2]
        sepi = urut.iloc[-1]

        e1, e2, e3, e4 = st.columns(4)
        e1.metric("Paling ramai", t1["arrival_date_month"], f"{int(t1['kamar_terisi']):,} check-in")
        e2.metric("Ramai kedua", t2["arrival_date_month"], f"{int(t2['kamar_terisi']):,} check-in")
        e3.metric("Ramai ketiga", t3["arrival_date_month"], f"{int(t3['kamar_terisi']):,} check-in")
        e4.metric("Paling sepi", sepi["arrival_date_month"], f"{int(sepi['kamar_terisi']):,} check-in")

        st.write("")
        with st.container(border=True):
            st.markdown("### Tren check-in per bulan")
            grafik_bulanan(rekap_bulanan, 280)

        st.write("")
        r1, r2 = st.columns(2)
        with r1:
            callout(
                f"Peak season: {t1['arrival_date_month']}, {t2['arrival_date_month']}, {t3['arrival_date_month']}",
                "Volume check-in tertinggi. Tambah jadwal Front Office dan Housekeeping, dan pertimbangkan tarif dinamis.",
                ORANGE,
            )
        with r2:
            callout(
                f"Low season: {sepi['arrival_date_month']}",
                "Volume check-in terendah. Cocok untuk paket promo menginap, diskon korporat, dan jadwal staf yang lebih ramping.",
                TEAL,
            )

        st.write("")
        st.markdown("### Ringkasan bulanan")
        tabel = rekap_bulanan[[
            "Peringkat_Ramai", "arrival_date_month", "Kategori_Musim", "total_booking",
            "kamar_terisi", "tingkat_checkin (%)", "rata_rata_adr",
        ]].sort_values("Peringkat_Ramai")
        st.markdown(tabel_musim(tabel), unsafe_allow_html=True)
    else:
        st.warning("File `data/hotel_bookings.csv` tidak ditemukan untuk menampilkan evaluasi musiman.")