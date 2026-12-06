import os
import pandas as pd
import plotly.express as px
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

# ==============================================================================
# GOOGLE STITCH DESIGN SYSTEM (Sage-Stone Bento Theme)
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700&family=Spline+Sans+Mono:wght@500&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #141517;
    }

    /* Background halaman utama & sidebar */
    .stApp {
        background-color: #ECECE6;
    }
    section[data-testid="stSidebar"] {
        background-color: #ECECE6;
        border-right: 1px solid #E2E1DA;
    }
    section[data-testid="stSidebar"] > div {
        padding-top: 1.25rem;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1380px;
    }

    /* Floating White Bento Cards untuk Metric, Chart, Expander, Dataframe */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E1DA;
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 1px 3px rgba(20, 21, 23, 0.04);
    }
    div[data-testid="stMetric"] label {
        color: #5C605C !important;
        font-size: 12px !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        font-family: 'Spline Sans Mono', monospace;
        font-size: 26px !important;
        font-weight: 700 !important;
        color: #141517 !important;
    }

    /* Highlighted Sage Card class (dipakai di HTML custom KPI & Rekomendasi #1) */
    .sage-card {
        background-color: #4A6B5A;
        color: #FFFFFF;
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 2px 6px rgba(74, 107, 90, 0.18);
    }
    .sage-card .label {
        font-size: 12px;
        font-weight: 600;
        color: #E8EFEA;
        margin-bottom: 6px;
    }
    .sage-card .value {
        font-family: 'Spline Sans Mono', monospace;
        font-size: 26px;
        font-weight: 700;
        color: #FFFFFF;
        line-height: 1.2;
    }
    .sage-card .sub {
        font-size: 12px;
        color: #E8EFEA;
        margin-top: 6px;
    }

    /* White Bento Card wrapper */
    .bento-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E1DA;
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 1px 3px rgba(20, 21, 23, 0.04);
        margin-bottom: 14px;
    }

    /* Sidebar Brand & Dataset Badge */
    .brand-box {
        background-color: #FFFFFF;
        border: 1px solid #E2E1DA;
        border-radius: 16px;
        padding: 16px;
        margin-bottom: 14px;
        box-shadow: 0 1px 3px rgba(20, 21, 23, 0.04);
    }
    .dataset-badge {
        background-color: #E8EFEA;
        border-radius: 10px;
        padding: 10px 12px;
        margin-top: 12px;
    }
    .dataset-badge .title {
        font-size: 11px;
        font-weight: 700;
        color: #4A6B5A;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    .dataset-badge .meta {
        font-family: 'Spline Sans Mono', monospace;
        font-size: 11px;
        color: #141517;
        margin-top: 3px;
        line-height: 1.4;
    }

    /* Pill Radio Navigation di Sidebar */
    div[data-testid="stSidebar"] div[role="radiogroup"] label {
        background-color: #FFFFFF;
        border: 1px solid #E2E1DA;
        border-radius: 9999px;
        padding: 8px 14px;
        margin-bottom: 6px;
        transition: all 150ms ease-out;
    }
    div[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background-color: #F7F6F2;
        border-color: #4A6B5A;
    }

    /* Expander & Table styling */
    details {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E1DA !important;
        border-radius: 16px !important;
        padding: 4px 10px !important;
    }
    div[data-testid="stDataFrame"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E1DA;
        border-radius: 14px;
        padding: 6px;
    }
    .pill-tag {
        display: inline-block;
        background-color: #FFFFFF;
        border: 1px solid #E2E1DA;
        color: #4A6B5A;
        font-size: 12px;
        font-weight: 600;
        padding: 4px 12px;
        border-radius: 9999px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# HELPER LOAD DATA (Mendukung folder 'output/', 'data/', maupun root '.')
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
    summary_path = find_file("product_sales_summary.csv")
    if summary_path is not None:
        return pd.read_csv(summary_path), True

    clean_path = find_file("online_retail_clean.csv")
    if clean_path is not None:
        cols = ["invoice", "stock_code", "description", "quantity", "revenue", "country", "year_month"]
        return pd.read_csv(clean_path, usecols=cols), False

    return None, False

def style_plotly(fig, height=350):
    fig.update_layout(
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#141517", size=12),
        title_font=dict(size=15, color="#141517"),
        margin=dict(l=16, r=16, t=44, b=16),
        xaxis=dict(gridcolor="#E2E1DA", zerolinecolor="#E2E1DA"),
        yaxis=dict(gridcolor="#E2E1DA", zerolinecolor="#E2E1DA"),
    )
    return fig

df_sales, is_summary = load_sales_data()
df_rfm = load_csv_safe("rfm_clustered.csv")
df_eval = load_csv_safe("clustering_evaluation.csv")
df_k = load_csv_safe("k_selection_metrics.csv")
df_pca = load_csv_safe("pca_variance.csv")
df_rules = load_csv_safe("apriori_rules.csv")

# ==============================================================================
# SIDEBAR (Stitch Sage-Stone Floating Rail)
# ==============================================================================
with st.sidebar:
    n_cust = f"{len(df_rfm):,}" if df_rfm is not None else "5,838"
    n_rules = f"{len(df_rules):,}" if df_rules is not None else "302"
    st.markdown(
        f"""
        <div class="brand-box">
            <div style="font-size:17px; font-weight:700; color:#141517;">RetailMine Analytics</div>
            <div style="font-size:12px; color:#5C605C; margin-top:2px;">Online Retail II Unsupervised</div>
            <div class="dataset-badge">
                <div class="title">UCI Online Retail II</div>
                <div class="meta">997,363 clean rows<br>{n_cust} customers | {n_rules} rules</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Analysis Pages",
        [
            "Product & Sales Explorer",
            "Apriori Product Recommender",
            "RFM Customer Segmentation",
            "Methodology & Algorithm Performance",
        ],
    )

    st.caption("Metode: K-Means, K-Medoids (PAM), PCA, Apriori")

# ==============================================================================
# HALAMAN 1: PRODUCT & SALES EXPLORER
# ==============================================================================
if page == "Product & Sales Explorer":
    h_left, h_right = st.columns([4, 1])
    with h_left:
        st.title("Product & Sales Explorer")
        st.caption("Explore revenue trends, country distribution, and top-performing SKUs across Online Retail II")
    with h_right:
        st.markdown('<div style="text-align:right; padding-top:14px;"><span class="pill-tag">Unsupervised Mining</span></div>', unsafe_allow_html=True)

    if df_sales is None:
        st.error("File `product_sales_summary.csv` atau `online_retail_clean.csv` belum ditemukan.")
        st.stop()

    # Filter Card
    with st.container():
        f1, f2, f3, f4 = st.columns([2.2, 1.5, 1.0, 1.2])
        with f1:
            keyword = st.text_input("Product Keyword Search", placeholder="e.g. TEACUP, CHRISTMAS, JUMBO BAG...")
        with f2:
            countries = ["All Countries"] + sorted(df_sales["country"].dropna().unique().tolist())
            selected_country = st.selectbox("Country", countries)
        with f3:
            top_n = st.selectbox("Top-N", [10, 15, 20, 30], index=0)
        with f4:
            sort_by = st.selectbox("Sort By", ["Revenue (£)", "Quantity Sold"])

        months = sorted(df_sales["year_month"].dropna().unique().tolist())
        if len(months) >= 2:
            start_m, end_m = st.select_slider("Month Range", options=months, value=(months[0], months[-1]))
            mask_m = (df_sales["year_month"] >= start_m) & (df_sales["year_month"] <= end_m)
        else:
            mask_m = pd.Series(True, index=df_sales.index)

    df_filt = df_sales[mask_m].copy()
    if selected_country != "All Countries":
        df_filt = df_filt[df_filt["country"] == selected_country]
    if keyword.strip():
        df_filt = df_filt[df_filt["description"].str.contains(keyword.strip().upper(), na=False)]

    # Row 1: 4 KPI Cards (Kartu ke-4 menggunakan Sage Accent sesuai Stitch)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Revenue", f"£{df_filt['revenue'].sum():,.0f}")
    k2.metric("Total Quantity Sold", f"{df_filt['quantity'].sum():,.0f}")
    k3.metric("Unique Products", f"{df_filt['stock_code'].nunique():,}")
    with k4:
        if not is_summary and "invoice" in df_filt.columns:
            lbl_4, val_4 = "Total Invoices", f"{df_filt['invoice'].nunique():,}"
        else:
            lbl_4, val_4 = "Active Countries", f"{df_filt['country'].nunique():,}"
        st.markdown(
            f'<div class="sage-card"><div class="label">{lbl_4}</div><div class="value">{val_4}</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")

    # Row 2: Monthly Revenue Trend & Top 10 Countries
    c_left, c_right = st.columns([1.4, 1])
    with c_left:
        monthly = df_filt.groupby("year_month", as_index=False)["revenue"].sum().sort_values("year_month")
        fig_trend = px.area(
            monthly, x="year_month", y="revenue", markers=True,
            title="Monthly Revenue Trend (£)",
            labels={"year_month": "Month", "revenue": "Revenue (£)"},
            color_discrete_sequence=["#4A6B5A"],
        )
        fig_trend.update_traces(line=dict(width=2.5), fillcolor="rgba(74, 107, 90, 0.16)")
        st.plotly_chart(style_plotly(fig_trend, height=360), use_container_width=True)

    with c_right:
        top_c = (
            df_filt.groupby("country", as_index=False)["revenue"]
            .sum()
            .nlargest(10, "revenue")
            .sort_values("revenue")
        )
        fig_c = px.bar(
            top_c, x="revenue", y="country", orientation="h",
            title="Top 10 Countries by Revenue (£)",
            labels={"revenue": "Revenue (£)", "country": "Country"},
            color_discrete_sequence=["#141517"],
        )
        st.plotly_chart(style_plotly(fig_c, height=360), use_container_width=True)

    # Row 3: Top-N Best-Selling Products
    sort_col = "revenue" if sort_by == "Revenue (£)" else "quantity"
    top_prod = (
        df_filt.groupby(["stock_code", "description"], as_index=False)
        .agg(quantity=("quantity", "sum"), revenue=("revenue", "sum"))
        .nlargest(top_n, sort_col)
    )

    st.subheader(f"Top {top_n} Best-Selling Products")
    col_bar, col_tbl = st.columns([1, 1.25])
    with col_bar:
        fig_prod = px.bar(
            top_prod.sort_values(sort_col),
            x=sort_col, y="description", orientation="h",
            hover_data=["stock_code", "quantity", "revenue"],
            labels={"description": "", "revenue": "Revenue (£)", "quantity": "Quantity"},
            color_discrete_sequence=["#4A6B5A"],
        )
        st.plotly_chart(style_plotly(fig_prod, height=max(360, top_n * 28)), use_container_width=True)

    with col_tbl:
        st.dataframe(
            top_prod.rename(columns={
                "stock_code": "StockCode",
                "description": "Description",
                "quantity": "Qty",
                "revenue": "Revenue (£)",
            }),
            use_container_width=True,
            hide_index=True,
            height=max(360, top_n * 28),
        )

# ==============================================================================
# HALAMAN 2: APRIORI PRODUCT RECOMMENDER
# ==============================================================================
elif page == "Apriori Product Recommender":
    st.title("Apriori Product Recommender")
    st.caption("Interactive market basket rule explorer with Confidence & Lift filtering")

    if df_rules is None:
        st.error("File `apriori_rules.csv` belum ditemukan.")
        st.stop()

    c1, c2, c3 = st.columns([2.2, 1, 1])
    with c1:
        item_list = sorted(df_rules["antecedents_str"].unique().tolist())
        selected_item = st.selectbox("Select Item A (Antecedent)", item_list)
    with c2:
        min_conf = st.slider("Min Confidence", 0.10, 1.00, 0.30, 0.05)
    with c3:
        min_lift = st.slider("Min Lift", 1.0, float(df_rules["lift"].max()), 1.5, 0.5)

    rec = df_rules[
        (df_rules["antecedents_str"] == selected_item)
        & (df_rules["confidence"] >= min_conf)
        & (df_rules["lift"] >= min_lift)
    ].sort_values(["lift", "confidence"], ascending=[False, False])

    if rec.empty:
        st.warning("Tidak ada rekomendasi yang memenuhi ambang batas Confidence/Lift saat ini.")
    else:
        st.subheader(f"Recommended Bundles for: {selected_item}")
        cols = st.columns(min(3, len(rec)))
        for idx, (_, row) in enumerate(rec.head(3).iterrows()):
            with cols[idx]:
                if idx == 0:
                    st.markdown(
                        f"""
                        <div class="sage-card">
                            <div class="label">Top Recommendation #1</div>
                            <div style="font-size:15px; font-weight:700; margin-bottom:10px;">{row['consequents_str']}</div>
                            <div class="sub">Conf: <b>{row['confidence']*100:.1f}%</b> &nbsp;|&nbsp; Lift: <b>{row['lift']:.2f}x</b></div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f"""
                        <div class="bento-card">
                            <div style="font-size:11px; font-weight:600; color:#5C605C; margin-bottom:6px;">Recommendation #{idx + 1}</div>
                            <div style="font-size:15px; font-weight:700; color:#141517; margin-bottom:10px;">{row['consequents_str']}</div>
                            <div style="font-family:'Spline Sans Mono',monospace; font-size:12px; color:#4A6B5A;">
                                Conf: {row['confidence']*100:.1f}% &nbsp;|&nbsp; Lift: {row['lift']:.2f}x
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        st.dataframe(
            rec.rename(columns={
                "antecedents_str": "Item A (Antecedent)",
                "consequents_str": "Item B (Consequent)",
                "support": "Support",
                "confidence": "Confidence",
                "lift": "Lift",
            }).style.format({"Support": "{:.4f}", "Confidence": "{:.2%}", "Lift": "{:.2f}"}),
            use_container_width=True,
            hide_index=True,
        )

        with st.expander("How Apriori Works (Support, Confidence & Lift)"):
            top_row = rec.iloc[0]
            st.markdown(
                f"""
                - **Top Rule:** Buying **{top_row['antecedents_str']}** strongly associates with buying **{top_row['consequents_str']}**.
                - **Support ({top_row['support']:.2%}):** Proportion of all baskets containing both items together.
                - **Confidence ({top_row['confidence']:.2%}):** Probability of purchasing Item B given Item A is in the basket.
                - **Lift ({top_row['lift']:.2f}x):** Purchasing Item A increases the likelihood of buying Item B by **{top_row['lift']:.2f}x** compared to random chance.
                """
            )

    # --- SIMULASI KERANJANG MARKETPLACE ---
    st.divider()
    st.subheader("Simulasi Keranjang Marketplace")
    st.caption("Simulasikan pengalaman belanja: tambahkan produk ke keranjang lalu lihat penawaran produk pelengkap otomatis dari Apriori.")

    if "cart" not in st.session_state:
        st.session_state["cart"] = []

    b_col1, b_col2, b_col3 = st.columns([2, 1, 1])
    with b_col1:
        if st.button(f"🛒 Beli / Tambah '{selected_item}' ke Keranjang", use_container_width=True):
            if selected_item not in st.session_state["cart"]:
                st.session_state["cart"].append(selected_item)
                st.rerun()
    with b_col2:
        checkout_clicked = st.button("✅ Checkout (Simulasi)", use_container_width=True, disabled=len(st.session_state["cart"]) == 0)
    with b_col3:
        if st.button("🗑️ Kosongkan Keranjang", use_container_width=True, disabled=len(st.session_state["cart"]) == 0):
            st.session_state["cart"] = []
            st.rerun()

    if checkout_clicked and st.session_state["cart"]:
        st.success(f"Simulasi checkout berhasil untuk {len(st.session_state['cart'])} produk: {', '.join(st.session_state['cart'])}")

    if st.session_state["cart"]:
        cart_left, cart_right = st.columns([1, 1.4])
        with cart_left:
            st.markdown(
                f'''
                <div class="bento-card">
                    <div style="font-size:12px; font-weight:700; color:#4A6B5A; margin-bottom:8px;">
                        KERANJANG BELANJA ({len(st.session_state["cart"])} ITEM)
                    </div>
                ''',
                unsafe_allow_html=True,
            )
            for idx_c, item_c in enumerate(st.session_state["cart"], start=1):
                st.write(f"{idx_c}. **{item_c}**")
            st.markdown("</div>", unsafe_allow_html=True)

        with cart_right:
            upsell = df_rules[
                (df_rules["antecedents_str"].isin(st.session_state["cart"]))
                & (~df_rules["consequents_str"].isin(st.session_state["cart"]))
            ].sort_values(["lift", "confidence"], ascending=[False, False]).drop_duplicates(subset=["consequents_str"])

            st.markdown("**Apakah Anda ingin menambahkan produk ini juga?**")
            if upsell.empty:
                st.info("Semua produk rekomendasi utama sudah ada di keranjang Anda.")
            else:
                for u_idx, (_, u_row) in enumerate(upsell.head(4).iterrows()):
                    u_c1, u_c2 = st.columns([3, 1])
                    with u_c1:
                        st.write(f"• **{u_row['consequents_str']}** *(Confidence {u_row['confidence']*100:.1f}%, Lift {u_row['lift']:.2f}x)*")
                    with u_c2:
                        if st.button("+ Tambahkan", key=f"add_upsell_{u_idx}_{u_row['consequents_str']}"):
                            st.session_state["cart"].append(u_row["consequents_str"])
                            st.rerun()
    else:
        st.info("Keranjang masih kosong. Pilih produk di atas lalu klik **Beli / Tambah ke Keranjang** untuk melihat simulasi rekomendasi marketplace.")

# ==============================================================================
# HALAMAN 3: RFM CUSTOMER SEGMENTATION
# ==============================================================================
elif page == "RFM Customer Segmentation":
    st.title("RFM Customer Segmentation")
    st.caption("Compare K-Means vs K-Medoids PAM cohorts across 5,838 customers on 2D PCA projection")

    if df_rfm is None:
        st.error("File `rfm_clustered.csv` belum ditemukan.")
        st.stop()

    col_a, col_b = st.columns([1.2, 2])
    with col_a:
        algo_choice = st.radio(
            "Clustering Algorithm View",
            ["K-Means (Segment Label)", "Cluster_KMeans (Raw ID)", "Cluster_KMedoids (PAM Raw ID)"],
        )
    with col_b:
        segments = sorted(df_rfm["Segment"].unique().tolist())
        selected_segs = st.multiselect("Filter Segments", segments, default=segments)

    df_rfm_filt = df_rfm[df_rfm["Segment"].isin(selected_segs)].copy()
    if algo_choice == "K-Means (Segment Label)":
        color_col = "Segment"
    elif algo_choice == "Cluster_KMeans (Raw ID)":
        df_rfm_filt["Cluster_KMeans_Str"] = "Cluster " + df_rfm_filt["Cluster_KMeans"].astype(str)
        color_col = "Cluster_KMeans_Str"
    else:
        df_rfm_filt["Cluster_KMedoids_Str"] = "Cluster " + df_rfm_filt["Cluster_KMedoids"].astype(str)
        color_col = "Cluster_KMedoids_Str"

    palette = ["#047857", "#1D4ED8", "#B45309", "#BE123C"]
    fig_pca = px.scatter(
        df_rfm_filt,
        x="PC1", y="PC2", color=color_col,
        hover_data=["customer_id", "Recency", "Frequency", "Monetary"],
        opacity=0.75,
        color_discrete_sequence=palette,
        title=f"2D PCA Cluster Scatter Plot ({algo_choice})",
    )
    st.plotly_chart(style_plotly(fig_pca, height=460), use_container_width=True)

    st.subheader("Segment Profile & Recommended Marketing Strategy")
    profile_tbl = (
        df_rfm_filt.groupby("Segment", as_index=False)
        .agg(
            Customers=("customer_id", "count"),
            Avg_Recency_Days=("Recency", "mean"),
            Avg_Frequency=("Frequency", "mean"),
            Avg_Monetary_GBP=("Monetary", "mean"),
        )
        .sort_values("Avg_Monetary_GBP", ascending=False)
    )

    strategy_map = {
        "Champions": "VIP early access, exclusive rewards & retention perks.",
        "Loyal Customers": "At-risk high-value re-engagement & targeted win-back offers.",
        "Potential / At Risk": "Frequency-building & Apriori cross-sell bundling.",
        "Hibernating": "Low-cost automated seasonal reactivation campaigns.",
    }
    profile_tbl["Recommended Action"] = profile_tbl["Segment"].map(lambda s: strategy_map.get(s, "Targeted promotional campaign."))

    st.dataframe(
        profile_tbl.style.format({
            "Customers": "{:,}",
            "Avg_Recency_Days": "{:.1f}",
            "Avg_Frequency": "{:.2f}",
            "Avg_Monetary_GBP": "£{:,.2f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

# ==============================================================================
# HALAMAN 4: METHODOLOGY & ALGORITHM PERFORMANCE
# ==============================================================================
elif page == "Methodology & Algorithm Performance":
    st.title("Methodology & Algorithm Performance")
    st.caption("Elbow curves, Silhouette scores, PCA explained variance & Apriori metrics")

    with st.expander("Unsupervised Pipeline Summary", expanded=True):
        st.markdown(
            """
            1. **Data Cleaning (13 Stages):** Merged 2 sheets (`1,067,371` rows) → removed cross-sheet duplicates, `'A'` bad debt invoices, `'C'` matched cancellations, non-product codes (`POST`/`DOT`/`M`), `qty/price <= 0`, price errors `>100x` median, standardized product descriptions & marked `is_guest` → **`997,363` clean rows** (`5,838` RFM customers).
            2. **RFM & Transformation:** Log-transformed (`ln(1+x)`) + Z-score standardized `Recency`, `Frequency`, `Monetary`.
            3. **PCA:** Projected 3D standardized RFM onto `PC1` & `PC2` for 2D cluster visualization.
            4. **K-Means vs K-Medoids (PAM):** Evaluated across $k \\in [2, 6]$ using *Silhouette Score* and *Davies-Bouldin Index*.
            5. **Apriori:** Mined frequent itemsets (`min_support = 0.02`, `Lift > 1.0`) for real-time product bundling.
            """
        )

    st.subheader("1. Pemilihan Jumlah Klaster (k)")
    if df_k is not None:
        fig_elbow = px.line(
            df_k, x="k", y="Inertia", markers=True,
            title="Elbow Method (Inertia vs k)",
            color_discrete_sequence=["#4A6B5A"],
        )
        st.plotly_chart(style_plotly(fig_elbow, height=320), use_container_width=True)

        fig_sil = px.line(
            df_k, x="k", y="Silhouette_Score", markers=True,
            title="Silhouette Score vs k",
            color_discrete_sequence=["#141517"],
        )
        st.plotly_chart(style_plotly(fig_sil, height=320), use_container_width=True)

    st.subheader("2. Perbandingan K-Means vs K-Medoids (PAM)")
    if df_eval is not None:
        st.dataframe(df_eval, use_container_width=True, hide_index=True)

    st.subheader("3. PCA Explained Variance")
    if df_pca is not None:
        st.dataframe(
            df_pca.style.format({
                "Explained_Variance_Ratio": "{:.2%}",
                "Cumulative_Variance": "{:.2%}",
            }),
            use_container_width=True,
            hide_index=True,
        )

    st.subheader("4. Distribusi Aturan Apriori")
    if df_rules is not None:
        fig_rules = px.scatter(
            df_rules, x="support", y="confidence", color="lift",
            hover_data=["antecedents_str", "consequents_str"],
            title="Apriori Rules: Support vs Confidence (Color = Lift)",
            color_continuous_scale=["#E8EFEA", "#4A6B5A", "#141517"],
        )
        st.plotly_chart(style_plotly(fig_rules, height=340), use_container_width=True)
