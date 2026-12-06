import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN
# ==============================================================================
st.set_page_config(
    page_title="RetailMine Analytics | Online Retail II",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS ringan agar KPI card dan layout terlihat bersih
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 14px 18px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# HELPER LOAD DATA (Mendukung folder 'output/' maupun root folder)
# ==============================================================================
def find_file(filename):
    for folder in ["output", "data", "."]:
        path = os.path.join(folder, filename)
        if os.path.exists(path):
            return path
    return None

@st.cache_data
def load_csv_safe(filename):
    path = find_file(filename)
    if path is None:
        return None
    return pd.read_csv(path)

@st.cache_data
def load_sales_data():
    # Prioritaskan file ringkas (product_sales_summary.csv) agar ringan di Streamlit Cloud
    summary_path = find_file("product_sales_summary.csv")
    if summary_path is not None:
        return pd.read_csv(summary_path), True

    clean_path = find_file("online_retail_clean.csv")
    if clean_path is not None:
        cols = ["invoice", "stock_code", "description", "quantity", "revenue", "country", "year_month"]
        df = pd.read_csv(clean_path, usecols=cols)
        return df, False

    return None, False

df_sales, is_summary = load_sales_data()
df_rfm = load_csv_safe("rfm_clustered.csv")
df_eval = load_csv_safe("clustering_evaluation.csv")
df_k = load_csv_safe("k_selection_metrics.csv")
df_pca = load_csv_safe("pca_variance.csv")
df_rules = load_csv_safe("apriori_rules.csv")

# ==============================================================================
# SIDEBAR NAVIGASI
# ==============================================================================
with st.sidebar:
    st.title("RetailMine Analytics")
    st.caption("Online Retail II — Unsupervised Data Mining")
    st.divider()

    page = st.radio(
        "Navigasi Halaman",
        [
            "1. Product & Sales Explorer",
            "2. Apriori Product Recommender",
            "3. RFM Customer Segmentation",
            "4. Metodologi & Performa Algoritma",
        ],
    )

    st.divider()
    st.markdown("**Ringkasan Dataset**")
    if df_rfm is not None:
        st.write(f"• Pelanggan RFM: **{len(df_rfm):,}**")
    if df_rules is not None:
        st.write(f"• Aturan Apriori: **{len(df_rules):,}**")
    st.write("• Metode: **K-Means, K-Medoids, PCA, Apriori**")

# ==============================================================================
# HALAMAN 1: PRODUCT & SALES EXPLORER
# ==============================================================================
if page == "1. Product & Sales Explorer":
    st.header("Product & Sales Explorer")
    st.caption("Eksplorasi penjualan, tren bulanan, negara tujuan, dan pencarian kata kunci produk terlaris.")

    if df_sales is None:
        st.error("File `online_retail_clean.csv` atau `product_sales_summary.csv` belum ditemukan di folder proyek.")
        st.stop()

    # Filter Bar
    col_f1, col_f2, col_f3, col_f4 = st.columns([2, 2, 1.2, 1.5])
    with col_f1:
        keyword = st.text_input("Cari Kata Kunci Produk (Description)", placeholder="Contoh: CHRISTMAS, TEACUP, BAG")
    with col_f2:
        countries = ["All Countries"] + sorted(df_sales["country"].dropna().unique().tolist())
        selected_country = st.selectbox("Filter Negara", countries)
    with col_f3:
        top_n = st.selectbox("Tampilkan Top-N", [10, 15, 20, 30], index=0)
    with col_f4:
        sort_by = st.radio("Urutkan Berdasarkan", ["Revenue (£)", "Quantity"], horizontal=True)

    months = sorted(df_sales["year_month"].dropna().unique().tolist())
    if len(months) >= 2:
        start_m, end_m = st.select_slider("Rentang Bulan", options=months, value=(months[0], months[-1]))
        mask_m = (df_sales["year_month"] >= start_m) & (df_sales["year_month"] <= end_m)
    else:
        mask_m = pd.Series(True, index=df_sales.index)

    df_filt = df_sales[mask_m].copy()
    if selected_country != "All Countries":
        df_filt = df_filt[df_filt["country"] == selected_country]
    if keyword.strip():
        df_filt = df_filt[df_filt["description"].str.contains(keyword.strip().upper(), na=False)]

    # KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Revenue", f"£{df_filt['revenue'].sum():,.0f}")
    k2.metric("Total Quantity Terjual", f"{df_filt['quantity'].sum():,.0f}")
    k3.metric("Produk Unik", f"{df_filt['stock_code'].nunique():,}")
    if not is_summary and "invoice" in df_filt.columns:
        k4.metric("Total Invoice", f"{df_filt['invoice'].nunique():,}")
    else:
        k4.metric("Negara Tercakup", f"{df_filt['country'].nunique():,}")

    # Visualisasi Tren & Top Negara
    c_left, c_right = st.columns([1.4, 1])
    with c_left:
        monthly = df_filt.groupby("year_month", as_index=False)["revenue"].sum().sort_values("year_month")
        fig_trend = px.line(
            monthly, x="year_month", y="revenue", markers=True,
            title="Tren Pendapatan Bulanan (£)",
            labels={"year_month": "Bulan", "revenue": "Revenue (£)"},
        )
        fig_trend.update_layout(height=360, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_trend, use_container_width=True)

    with c_right:
        top_c = (
            df_filt.groupby("country", as_index=False)["revenue"]
            .sum()
            .nlargest(10, "revenue")
            .sort_values("revenue")
        )
        fig_c = px.bar(
            top_c, x="revenue", y="country", orientation="h",
            title="Top 10 Negara berdasarkan Revenue (£)",
            labels={"revenue": "Revenue (£)", "country": "Negara"},
        )
        fig_c.update_layout(height=360, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_c, use_container_width=True)

    # Top-N Produk
    sort_col = "revenue" if sort_by == "Revenue (£)" else "quantity"
    top_prod = (
        df_filt.groupby(["stock_code", "description"], as_index=False)
        .agg(quantity=("quantity", "sum"), revenue=("revenue", "sum"))
        .nlargest(top_n, sort_col)
    )

    st.subheader(f"Top {top_n} Produk Terlaris")
    fig_prod = px.bar(
        top_prod.sort_values(sort_col),
        x=sort_col, y="description", orientation="h",
        hover_data=["stock_code", "quantity", "revenue"],
        labels={"description": "Produk", "revenue": "Revenue (£)", "quantity": "Quantity"},
    )
    fig_prod.update_layout(height=max(350, top_n * 26), margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_prod, use_container_width=True)

    st.dataframe(
        top_prod.rename(columns={
            "stock_code": "Stock Code",
            "description": "Deskripsi Produk",
            "quantity": "Total Qty",
            "revenue": "Total Revenue (£)",
        }),
        use_container_width=True,
        hide_index=True,
    )

# ==============================================================================
# HALAMAN 2: APRIORI PRODUCT RECOMMENDER
# ==============================================================================
elif page == "2. Apriori Product Recommender":
    st.header("Apriori Product Recommender")
    st.caption("Pilih Barang A yang sedang dibeli untuk melihat rekomendasi Barang B berdasarkan aturan asosiasi Apriori.")

    if df_rules is None:
        st.error("File `apriori_rules.csv` belum ditemukan.")
        st.stop()

    c1, c2, c3 = st.columns([2.2, 1, 1])
    with c1:
        item_list = sorted(df_rules["antecedents_str"].unique().tolist())
        selected_item = st.selectbox("Pilih Produk yang Dibeli (Barang A)", item_list)
    with c2:
        min_conf = st.slider("Minimal Confidence", 0.1, 1.0, 0.3, 0.05)
    with c3:
        min_lift = st.slider("Minimal Lift", 1.0, float(df_rules["lift"].max()), 1.5, 0.5)

    rec = df_rules[
        (df_rules["antecedents_str"] == selected_item)
        & (df_rules["confidence"] >= min_conf)
        & (df_rules["lift"] >= min_lift)
    ].sort_values(["lift", "confidence"], ascending=[False, False])

    if rec.empty:
        st.warning("Tidak ada rekomendasi yang memenuhi ambang batas Confidence/Lift saat ini. Coba turunkan slider filter.")
    else:
        st.subheader(f"Rekomendasi Produk Pendamping untuk: {selected_item}")
        cols = st.columns(min(3, len(rec)))
        for idx, (_, row) in enumerate(rec.head(3).iterrows()):
            with cols[idx]:
                st.metric(
                    label=f"Rekomendasi #{idx + 1}",
                    value=row["consequents_str"][:32] + ("..." if len(row["consequents_str"]) > 32 else ""),
                    delta=f"Confidence {row['confidence']*100:.1f}% | Lift {row['lift']:.2f}x",
                )

        st.dataframe(
            rec.rename(columns={
                "antecedents_str": "Barang A (Dibeli)",
                "consequents_str": "Barang B (Rekomendasi)",
                "support": "Support",
                "confidence": "Confidence",
                "lift": "Lift",
            }).style.format({"Support": "{:.4f}", "Confidence": "{:.2%}", "Lift": "{:.2f}"}),
            use_container_width=True,
            hide_index=True,
        )

        with st.expander("Cara Kerja & Arti Angka Apriori untuk Pilihan Ini"):
            top_row = rec.iloc[0]
            st.markdown(
                f"""
                - **Aturan Terbaik:** Jika pelanggan membeli **{top_row['antecedents_str']}**, maka pelanggan cenderung juga membeli **{top_row['consequents_str']}**.
                - **Support ({top_row['support']:.2%}):** Proporsi seluruh transaksi keranjang belanja yang memuat kedua barang ini secara bersamaan.
                - **Confidence ({top_row['confidence']:.2%}):** Dari seluruh transaksi yang membeli Barang A, sebesar **{top_row['confidence']*100:.1f}%** di antaranya juga membeli Barang B.
                - **Lift ({top_row['lift']:.2f}x):** Pembelian Barang A meningkatkan peluang pembelian Barang B sebesar **{top_row['lift']:.2f} kali lipat** dibanding jika dibeli secara acak (*Lift > 1* menandakan asosiasi positif yang kuat).
                """
            )

# ==============================================================================
# HALAMAN 3: RFM CUSTOMER SEGMENTATION
# ==============================================================================
elif page == "3. RFM Customer Segmentation":
    st.header("RFM Customer Segmentation (K-Means vs K-Medoids)")
    st.caption("Visualisasi klaster pelanggan pada proyeksi 2D PCA serta profil perilaku Recency, Frequency, dan Monetary.")

    if df_rfm is None:
        st.error("File `rfm_clustered.csv` belum ditemukan.")
        st.stop()

    col_a, col_b = st.columns([1.2, 2])
    with col_a:
        algo_choice = st.radio(
            "Pilih Hasil Algoritma Clustering",
            ["K-Means (Segment Utama)", "Cluster_KMeans (ID)", "Cluster_KMedoids (ID)"],
            horizontal=False,
        )
    with col_b:
        segments = sorted(df_rfm["Segment"].unique().tolist())
        selected_segs = st.multiselect("Filter Segmen Pelanggan", segments, default=segments)

    df_rfm_filt = df_rfm[df_rfm["Segment"].isin(selected_segs)].copy()
    if algo_choice == "K-Means (Segment Utama)":
        color_col = "Segment"
    elif algo_choice == "Cluster_KMeans (ID)":
        df_rfm_filt["Cluster_KMeans_Str"] = "Cluster " + df_rfm_filt["Cluster_KMeans"].astype(str)
        color_col = "Cluster_KMeans_Str"
    else:
        df_rfm_filt["Cluster_KMedoids_Str"] = "Cluster " + df_rfm_filt["Cluster_KMedoids"].astype(str)
        color_col = "Cluster_KMedoids_Str"

    fig_pca = px.scatter(
        df_rfm_filt,
        x="PC1", y="PC2", color=color_col,
        hover_data=["customer_id", "Recency", "Frequency", "Monetary"],
        opacity=0.75,
        title=f"Sebaran Pelanggan pada Proyeksi 2D PCA ({algo_choice})",
    )
    fig_pca.update_layout(height=470)
    st.plotly_chart(fig_pca, use_container_width=True)

    st.subheader("Profil Segmen & Rekomendasi Strategi Bisnis")
    profile_tbl = (
        df_rfm_filt.groupby("Segment", as_index=False)
        .agg(
            Jumlah_Pelanggan=("customer_id", "count"),
            Avg_Recency_Hari=("Recency", "mean"),
            Avg_Frequency=("Frequency", "mean"),
            Avg_Monetary_GBP=("Monetary", "mean"),
        )
        .sort_values("Avg_Monetary_GBP", ascending=False)
    )

    strategy_map = {
        "Champions": "Program VIP, akses produk baru lebih awal, dan penawaran eksklusif.",
        "Loyal Customers": "Program loyalitas/poin serta rekomendasi cross-selling berbasis Apriori.",
        "Potential / At Risk": "Kampanye re-engagement, pengingat keranjang, dan voucher diskon terarah.",
        "Hibernating": "Promo win-back musiman atau paket bundling harga khusus.",
    }
    profile_tbl["Rekomendasi Strategi"] = profile_tbl["Segment"].map(lambda s: strategy_map.get(s, "Promosi bertarget sesuai pola belanja."))

    st.dataframe(
        profile_tbl.style.format({
            "Jumlah_Pelanggan": "{:,}",
            "Avg_Recency_Hari": "{:.1f}",
            "Avg_Frequency": "{:.2f}",
            "Avg_Monetary_GBP": "£{:,.2f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

# ==============================================================================
# HALAMAN 4: METODOLOGI & PERFORMA ALGORITMA
# ==============================================================================
elif page == "4. Metodologi & Performa Algoritma":
    st.header("Metodologi & Performa Algoritma")
    st.caption("Transparansi alur pemrosesan data, rumus inti, pemilihan parameter, dan evaluasi performa seluruh metode Unsupervised.")

    with st.expander("Alur Pipeline & Metode yang Digunakan", expanded=True):
        st.markdown(
            """
            1. **Data Cleaning (13 Tahap):** Penggabungan 2 sheet (`1,067,371` baris) → penghapusan duplikat, invoice `A`, pencocokan pembatalan `C`, kode non-produk (`POST`/`DOT`/`M`), nilai `<= 0`, outlier harga `>100x` median, penyeragaman deskripsi, dan pemisahan `is_guest` → **`997,363` baris bersih** (`5,838` pelanggan RFM).
            2. **Transformasi RFM (`Week 3`):** Penanganan distribusi miring (*skewed*) dengan `ln(1 + x)` dan **Z-score Standardization** agar skala *Recency, Frequency, Monetary* seimbang pada jarak Euclidean.
            3. **PCA (`M9`):** Reduksi dimensi dari 3 fitur RFM ke 2 komponen utama (`PC1`, `PC2`) untuk visualisasi 2D.
            4. **K-Means vs K-Medoids PAM (`M12`):** Evaluasi pemilihan jumlah klaster ($k$) dengan *Elbow Method* & *Silhouette Score*, serta perbandingan ketahanan terhadap *outlier* via *Silhouette Score* dan *Davies-Bouldin Index*.
            5. **Apriori (`M10`):** Penambangan *frequent itemsets* (`min_support = 0.02`, `Lift > 1.0`) pada transaksi United Kingdom untuk mesin rekomendasi barang.
            """
        )

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Pemilihan Jumlah Klaster (k)")
        if df_k is not None:
            fig_elbow = px.line(
                df_k, x="k", y="Inertia", markers=True,
                title="Elbow Method (Inertia vs k)",
            )
            fig_elbow.update_layout(height=300)
            st.plotly_chart(fig_elbow, use_container_width=True)

            fig_sil = px.line(
                df_k, x="k", y="Silhouette_Score", markers=True,
                title="Silhouette Score vs k",
            )
            fig_sil.update_layout(height=300)
            st.plotly_chart(fig_sil, use_container_width=True)

    with c2:
        st.subheader("Perbandingan K-Means vs K-Medoids (PAM)")
        if df_eval is not None:
            st.dataframe(df_eval, use_container_width=True, hide_index=True)

        st.subheader("PCA Explained Variance")
        if df_pca is not None:
            st.dataframe(
                df_pca.style.format({
                    "Explained_Variance_Ratio": "{:.2%}",
                    "Cumulative_Variance": "{:.2%}",
                }),
                use_container_width=True,
                hide_index=True,
            )

        st.subheader("Distribusi Aturan Apriori")
        if df_rules is not None:
            fig_rules = px.scatter(
                df_rules, x="support", y="confidence", color="lift",
                hover_data=["antecedents_str", "consequents_str"],
                title="Support vs Confidence (warna = Lift)",
                labels={"support": "Support", "confidence": "Confidence", "lift": "Lift"},
            )
            fig_rules.update_layout(height=300)
            st.plotly_chart(fig_rules, use_container_width=True)