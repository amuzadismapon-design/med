"""
Sistem Informasi Perusahaan (Streamlit) - Modern Dashboard Theme
"""

import streamlit as st
import sqlite3
import pandas as pd
import altair as alt
import math
from datetime import datetime

DB_PATH = "company.db"

# ---------- Database helpers ----------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            description TEXT,
            daily_demand REAL DEFAULT 0,
            avg_cycle_time REAL DEFAULT 0,
            available_minutes_per_day REAL DEFAULT 480,
            num_workers INTEGER DEFAULT 1
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            department_id INTEGER,
            role TEXT,
            FOREIGN KEY(department_id) REFERENCES departments(id)
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS pareto_issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department_id INTEGER,
            issue TEXT,
            frequency INTEGER,
            FOREIGN KEY(department_id) REFERENCES departments(id)
        )
    ''')
    conn.commit()
    conn.close()

def run_query(query, params=()):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(query, params)
    rows = c.fetchall()
    conn.commit()
    conn.close()
    return rows

# ---------- Business logic ----------
def compute_productivity(output_per_day, workforce_hours_per_day):
    if workforce_hours_per_day <= 0:
        return 0
    return output_per_day / workforce_hours_per_day

def compute_takt_time(available_minutes, customer_demand_per_day):
    if customer_demand_per_day <= 0:
        return float('inf')
    return available_minutes / customer_demand_per_day

def compute_utilization(cycle_time_min, takt_time_min):
    if cycle_time_min <= 0:
        return 0
    return min(1.0, takt_time_min / cycle_time_min)

def throughput_per_worker(output_per_day, num_workers):
    if num_workers <= 0:
        return 0
    return output_per_day / num_workers

def pareto_dataframe(department_id):
    rows = run_query("SELECT issue, frequency FROM pareto_issues WHERE department_id=?", (department_id,))
    if not rows:
        return pd.DataFrame(columns=["issue", "frequency"])
    df = pd.DataFrame(rows, columns=["issue", "frequency"]).sort_values(by="frequency", ascending=False)
    df["cum_freq"] = df["frequency"].cumsum()
    df["cum_pct"] = 100 * df["cum_freq"] / df["frequency"].sum()
    return df

# ---------- UI Styling ----------
st.set_page_config(page_title="Sistem Informasi Perusahaan", layout="wide")

st.markdown(
    """
    <style>
    body {
        background-color: #fdfdfd;
        font-family: 'Segoe UI', sans-serif;
    }
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #f1c40f !important;
        color: #2c3e50 !important;
    }
    .css-1d391kg, .css-1v3fvcr { 
        color: #2c3e50 !important;
    }
    /* Card-like containers */
    .main > div {
        background-color: #ffffff;
        padding: 25px;
        border-radius: 14px;
        box-shadow: 0px 6px 16px rgba(0,0,0,0.08);
    }
    h1, h2, h3 {
        color: #2c3e50;
        font-weight: 600;
    }
    .stButton>button {
        background-color: #f39c12;
        color: white;
        border-radius: 12px;
        padding: 0.6em 1.2em;
        border: none;
        font-weight: 600;
    }
    .stButton>button:hover {
        background-color: #d68910;
        color: #fff;
    }
    .stMetric {
        background-color: #fef5e7;
        border-radius: 12px;
        padding: 12px;
        border: 1px solid #f9e79f;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ---------- Header ----------
st.title("🌟 Sistem Informasi Perusahaan")
st.caption("Dashboard Analisis Departemen — Tema Kuning Tua")

# ---------- Menu ----------
menu = st.sidebar.radio("📌 Menu", ["Dashboard", "Departemen", "Karyawan", "Analisis"])

if menu == "Dashboard":
    st.header("🏠 Dashboard Ringkas")
    depts = run_query("SELECT id, name, daily_demand, avg_cycle_time, available_minutes_per_day, num_workers FROM departments")
    if not depts:
        st.info("Belum ada data departemen. Tambahkan data di menu 'Departemen'.")
    else:
        df = pd.DataFrame(depts, columns=["id", "name", "daily_demand", "avg_cycle_time", "available_minutes_per_day", "num_workers"])
        df["productivity_per_hr"] = df.apply(lambda r: compute_productivity(r["daily_demand"], r["available_minutes_per_day"]/60 * r["num_workers"]), axis=1)
        df["takt_time_min"] = df.apply(lambda r: compute_takt_time(r["available_minutes_per_day"], r["daily_demand"]), axis=1)

        st.dataframe(df.set_index("name")[["daily_demand", "num_workers", "takt_time_min", "productivity_per_hr"]])

        st.subheader("📈 Grafik Produktivitas per Departemen")
        chart = alt.Chart(df).mark_bar(color='#f39c12').encode(
            x='name',
            y='productivity_per_hr'
        ).properties(width=700, height=300)
        st.altair_chart(chart, use_container_width=True)

elif menu == "Departemen":
    st.header("🏢 Manajemen Departemen")
    st.success("👉 Menu CRUD Departemen bisa ditambahkan di sini.")

elif menu == "Karyawan":
    st.header("👨‍💼 Manajemen Karyawan")
    st.info("👉 Menu CRUD Karyawan bisa ditambahkan di sini.")

elif menu == "Analisis":
    st.header("📊 Analisis Teknik Industri")
    st.warning("👉 Analisis mendetail (takt time, pareto, dll.) bisa ditambahkan di sini.")

st.markdown("---")
st.caption(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
