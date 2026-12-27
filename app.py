import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="Dashboard 4P - PT Santapan Nusantara Retail",
    layout="wide"
)

@st.cache_data
def load_data():
    df = pd.read_csv("customer_segmented_clean.csv")
    return df

df = load_data()

# ==============================================================================
# SIDEBAR FILTER
# ==============================================================================
st.sidebar.header("Filter Data")

segments = st.sidebar.multiselect(
    "Segmen Pelanggan",
    options=sorted(df["Segment"].dropna().unique()),
    default=sorted(df["Segment"].dropna().unique())
)
educations = st.sidebar.multiselect(
    "Pendidikan (Education)",
    options=sorted(df["Education"].dropna().unique()),
    default=sorted(df["Education"].dropna().unique())
)
maritals = st.sidebar.multiselect(
    "Status Pernikahan (Marital_Status)",
    options=sorted(df["Marital_Status"].dropna().unique()),
    default=sorted(df["Marital_Status"].dropna().unique())
)
inc_min, inc_max = int(df["Income"].min()), int(df["Income"].max())
income_range = st.sidebar.slider(
    "Rentang Pendapatan (Income)",
    min_value=inc_min,
    max_value=inc_max,
    value=(inc_min, inc_max)
)

fdf = df[
    (df["Segment"].isin(segments)) &
    (df["Education"].isin(educations)) &
    (df["Marital_Status"].isin(maritals)) &
    (df["Income"].between(income_range[0], income_range[1]))
].copy()

# ==============================================================================
# HEADER & KPI
# ==============================================================================
st.title("Dashboard Analisis Pelanggan 4P — PT Santapan Nusantara Retail")

if fdf.empty:
    st.warning("Tidak ada data yang sesuai dengan kombinasi filter saat ini.")
    st.stop()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Pelanggan", f"{len(fdf):,}")
k2.metric("Rata-rata Income", f"${fdf['Income'].mean():,.0f}")
k3.metric("Total Belanja (2 Thn)", f"${fdf['Total_Spending'].sum():,.0f}")
k4.metric("Rata-rata Belanja", f"${fdf['Total_Spending'].mean():,.0f}")
response_rate = (fdf["Total_Accepted_Cmp"] > 0).mean() * 100
k5.metric("Tingkat Respons Promo", f"{response_rate:.1f}%")

st.divider()

# ==============================================================================
# 5 VISUALISASI INTERAKTIF (PEOPLE, PRODUCT, PROMOTION, PLACE)
# ==============================================================================
col1, col2 = st.columns(2)

# Visualisasi 1: PEOPLE — Income vs Total Spending per Segmen
with col1:
    fig1 = px.scatter(
        fdf,
        x="Income",
        y="Total_Spending",
        color="Segment",
        hover_data=["Age", "Education", "Total_Children"],
        title="1. [People] Sebaran Pendapatan vs Total Belanja per Segmen",
        opacity=0.7
    )
    st.plotly_chart(fig1, use_container_width=True)

# Visualisasi 2: PRODUCT — Kontribusi Kategori Produk per Segmen
with col2:
    mnt_cols = [
        "MntWines", "MntFruits", "MntMeatProducts",
        "MntFishProducts", "MntSweetProducts", "MntGoldProds"
    ]
    prod_df = (
        fdf.groupby("Segment")[mnt_cols]
        .mean()
        .reset_index()
        .melt(id_vars="Segment", var_name="Kategori_Produk", value_name="Rata_Rata_Belanja")
    )
    fig2 = px.bar(
        prod_df,
        x="Kategori_Produk",
        y="Rata_Rata_Belanja",
        color="Segment",
        barmode="group",
        title="2. [Product] Rata-rata Belanja per Kategori Produk & Segmen"
    )
    st.plotly_chart(fig2, use_container_width=True)

col3, col4 = st.columns(2)

# Visualisasi 3: PROMOTION — Response Rate tiap Kampanye
with col3:
    cmp_cols = [
        "AcceptedCmp1", "AcceptedCmp2", "AcceptedCmp3",
        "AcceptedCmp4", "AcceptedCmp5", "Response"
    ]
    cmp_rates = (fdf[cmp_cols].mean() * 100).reset_index()
    cmp_rates.columns = ["Kampanye", "Response_Rate_%"]
    fig3 = px.bar(
        cmp_rates,
        x="Kampanye",
        y="Response_Rate_%",
        text_auto=".2f",
        title="3. [Promotion] Response Rate (%) per Kampanye"
    )
    st.plotly_chart(fig3, use_container_width=True)

# Visualisasi 4: PLACE — Perbandingan Kanal Transaksi per Segmen
with col4:
    ch_cols = ["NumWebPurchases", "NumCatalogPurchases", "NumStorePurchases"]
    ch_df = (
        fdf.groupby("Segment")[ch_cols]
        .mean()
        .reset_index()
        .melt(id_vars="Segment", var_name="Kanal", value_name="Rata_Rata_Transaksi")
    )
    fig4 = px.bar(
        ch_df,
        x="Kanal",
        y="Rata_Rata_Transaksi",
        color="Segment",
        barmode="group",
        title="4. [Place] Rata-rata Frekuensi Transaksi per Kanal & Segmen"
    )
    st.plotly_chart(fig4, use_container_width=True)

# Visualisasi 5: PLACE x PROMOTION — Kunjungan Web vs Total Belanja
fig5 = px.scatter(
    fdf,
    x="NumWebVisitsMonth",
    y="Total_Spending",
    color="Segment",
    size="NumDealsPurchases",
    hover_data=["Total_Purchases", "Total_Accepted_Cmp"],
    title="5. [Place & Promotion] Kunjungan Web Bulanan vs Total Belanja (Ukuran = Pembelian Diskon)",
    opacity=0.65
)
st.plotly_chart(fig5, use_container_width=True)
