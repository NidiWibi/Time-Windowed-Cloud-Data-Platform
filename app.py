import pandas as pd
import plotly.express as px
import psycopg2
import streamlit as st

st.set_page_config(page_title="Seismic Data Platform", layout="wide")

@st.cache_data(ttl=600)
def query(sql):
    conn = psycopg2.connect(st.secrets["SUPABASE_DB_URL"])
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            return pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])
    finally:
        conn.close()

df = query("SELECT * FROM earthquake_events ORDER BY time_utc DESC")
st.title("Time-Windowed Seismic Data Platform")
if df.empty:
    st.warning("Database kosong. Jalankan notebook ETL dulu.")
    st.stop()
df["time_utc"] = pd.to_datetime(df["time_utc"], utc=True).dt.tz_localize(None)
df["alert"] = df["alert"].fillna("none")
df["event_type"] = df["event_type"].fillna("unknown")

sb = st.sidebar
sb.header("Filter (UTC)")
if sb.button("Muat ulang data"):
    st.cache_data.clear()
    st.rerun()

def slider(label, col, **kw):
    lo, hi = df[col].min(), df[col].max()
    lo, hi = (lo.to_pydatetime(), hi.to_pydatetime()) if col == "time_utc" else (float(lo), float(hi))
    if lo == hi:
        return lo, hi
    return sb.slider(label, lo, hi, (lo, hi), **kw)

t = slider("Rentang waktu UTC", "time_utc", format="DD MMM HH:mm")
regions = sb.multiselect("Negara / wilayah (kosong = semua)", sorted(df["region"].unique()))
mag = slider("Magnitudo", "magnitude")
dep = slider("Kedalaman (km)", "depth_km")

def multi(label, col):
    opts = sorted(df[col].unique())
    return sb.multiselect(label, opts, default=opts)

mcat = multi("Kategori magnitudo", "magnitude_category")
dcat = multi("Kategori kedalaman", "depth_category")
alerts = multi("Level alert", "alert")
types = multi("Tipe event", "event_type")
tsu = sb.radio("Flag tsunami", ["Semua", "Ya", "Tidak"], horizontal=True)

m = (df.time_utc.between(*t) & df.magnitude.between(*mag) & df.depth_km.between(*dep)
     & df.magnitude_category.isin(mcat) & df.depth_category.isin(dcat)
     & df.alert.isin(alerts) & df.event_type.isin(types))
if regions:
    m &= df.region.isin(regions)
if tsu != "Semua":
    m &= df.tsunami.eq(1 if tsu == "Ya" else 0)
f = df[m]

k = st.columns(5)
k[0].metric("Event terfilter", f"{len(f):,}")
k[1].metric("Total di database", f"{len(df):,}")
k[2].metric("Magnitudo maks", f"{f.magnitude.max():.1f}" if len(f) else "-")
k[3].metric("Rata-rata kedalaman", f"{f.depth_km.mean():.0f} km" if len(f) else "-")
k[4].metric("Flag tsunami", int(f.tsunami.sum()))

tabs = st.tabs(["Tren", "Distribusi", "Wilayah", "Peta", "Data", "Ringkasan", "Riwayat Run"])
if f.empty:
    for tab in tabs[:5]:
        tab.info("Tidak ada data untuk filter ini.")
else:
    with tabs[0]:
        freq = st.radio("Granularitas", ["Harian", "Per jam"], horizontal=True)
        g = f.set_index("time_utc").resample("D" if freq == "Harian" else "h").size()
        st.plotly_chart(px.line(g.rename("jumlah").reset_index(), x="time_utc", y="jumlah"))
    with tabs[1]:
        a, b = st.columns(2)
        a.plotly_chart(px.histogram(f, x="magnitude", color="magnitude_category"))
        b.plotly_chart(px.histogram(f, x="depth_km", color="depth_category"))
        st.plotly_chart(px.scatter(f, x="depth_km", y="magnitude", color="depth_category",
                                   hover_name="place"))
    with tabs[2]:
        r = (f.groupby("region").agg(jumlah=("event_id", "size"), mag_maks=("magnitude", "max"),
             sig_rata=("significance", "mean"), tsunami=("tsunami", "sum"))
             .sort_values("jumlah", ascending=False).head(15).reset_index())
        st.plotly_chart(px.bar(r, x="jumlah", y="region", orientation="h")
                        .update_yaxes(autorange="reversed"))
        st.dataframe(r, hide_index=True)
    with tabs[3]:
        st.plotly_chart(px.scatter_geo(f.assign(ukuran=f.magnitude ** 2 + 0.5), lat="latitude",
            lon="longitude", color="depth_category", size="ukuran", size_max=18,
            hover_name="place", hover_data=["magnitude", "depth_km", "time_utc"],
            projection="natural earth", height=600))
    with tabs[4]:
        q = st.text_input("Cari lokasi atau event ID")
        show = f[f.place.fillna("").str.contains(q, case=False, regex=False)
                 | f.event_id.str.contains(q, case=False, regex=False)] if q else f
        st.dataframe(show, hide_index=True)
        st.download_button("Unduh CSV", show.to_csv(index=False), "events.csv")
with tabs[5]:
    st.caption("Tabel pra-agregasi (seluruh database, tidak mengikuti filter)")
    for name in ["summary_magnitude", "summary_depth", "summary_time", "summary_region"]:
        st.subheader(name)
        st.dataframe(query(f"SELECT * FROM {name} ORDER BY event_count DESC"), hide_index=True)
with tabs[6]:
    st.dataframe(query("SELECT * FROM pipeline_run_audit ORDER BY created_at DESC"), hide_index=True)
