
import streamlit as st
from components import Chart


PRIMARY = "#f5c842"
SECONDARY = "#e8835a"
BG = "#0d0f14"
SURFACE = "#161922"
SURFACE2 = "#1e2330"
BORDER = "#2a3040"
C_GREEN = "#4ade80"
C_RED = "#f87171"
C_BLUE = "#8ab4f8"
C_PURPLE = "#c084fc"
C_TEAL = "#6ec6a0"
TEXT = "#e8eaf0"
MUTED = "#7c8498"


st.set_page_config(
    page_title="US Candy Distributor",
    page_icon="🍬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(f"""
<style>
  html, body, [data-testid="stAppViewContainer"] {{ background-color:{BG}; color:{TEXT}; }}
  [data-testid="stHeader"] {{ background-color:{BG}; border-bottom:1px solid {BORDER}; }}
  section[data-testid="stSidebar"] {{
      background-color:{SURFACE};
      border-right:1px solid {BORDER};
  }}
  section[data-testid="stSidebar"] * {{ color:{TEXT}; }}
  /* multiselect tag */
  span[data-baseweb="tag"] {{
      background-color:{PRIMARY}22 !important;
      border:1px solid {PRIMARY}55 !important;
  }}
  span[data-baseweb="tag"] span {{ color:{PRIMARY} !important; }}
  /* select dropdown */
  div[data-baseweb="select"] > div {{
      background-color:{SURFACE2} !important;
      border-color:{BORDER} !important;
      color:{TEXT} !important;
  }}
  /* slider */
  [data-testid="stSlider"] div[data-baseweb="slider"] div div {{
      background-color:{PRIMARY} !important;
  }}
    [data-testid="stSlider"] div[data-baseweb="slider"] div div .st-dr{{
        background:{PRIMARY} !important;
    }}
  /* tabs */
  .stTabs [data-baseweb="tab-list"] {{
      background-color:{SURFACE}; border-bottom:1px solid {BORDER}; gap:0;
  }}
  .stTabs [data-baseweb="tab"] {{
      background-color:transparent; color:{MUTED};
      border-bottom:2px solid transparent;
      font-size:.78rem; font-weight:600; letter-spacing:.06em;
      text-transform:uppercase; padding:.9rem 1.4rem;
  }}
  .stTabs [aria-selected="true"] {{
      background-color:transparent !important;
      color:{PRIMARY} !important;
      border-bottom:2px solid {PRIMARY} !important;
  }}
  /* metrics */
  [data-testid="stMetric"] {{
      background-color:{SURFACE}; border:1px solid {BORDER};
      border-radius:10px; padding:1rem 1.2rem;
  }}
  [data-testid="stMetricLabel"]  {{ color:{MUTED} !important; font-size:.7rem !important;
      text-transform:uppercase; letter-spacing:.08em; }}
  [data-testid="stMetricValue"]  {{ color:{TEXT} !important; font-size:1.8rem !important; font-weight:700; }}
  [data-testid="stMetricDelta"]  {{ font-size:.75rem !important; }}
  /* dataframe */
  [data-testid="stDataFrame"] {{ background-color:{SURFACE}; border:1px solid {BORDER}; border-radius:8px; }}
  hr {{ border-color:{BORDER}; }}
  h1,h2,h3,h4 {{ color:{TEXT}; }}
  p,li {{ color:{TEXT}; }}
  .stAlert {{ background-color:{SURFACE2}; border:1px solid {BORDER}; border-radius:8px; color:{TEXT}; }}
  /* sidebar section labels */
  .sidebar-section {{
      font-size:.65rem; font-weight:700; text-transform:uppercase;
      letter-spacing:.1em; color:{MUTED}; margin:1.2rem 0 .4rem 0;
      padding-bottom:.3rem; border-bottom:1px solid {BORDER};
  }}
  .active-filter-badge {{
      display:inline-block; padding:.15rem .55rem; border-radius:100px;
      background:{PRIMARY}22; border:1px solid {PRIMARY}55;
      color:{PRIMARY}; font-size:.7rem; font-weight:600;
      margin:.15rem .15rem 0 0;
  }}
</style>
""", unsafe_allow_html=True)


st.markdown(f"""
<div style="padding:1.5rem 0 1rem 0; border-bottom:1px solid {BORDER}; margin-bottom:1.5rem">
  <h1 style="font-size:2rem; color:{PRIMARY}; margin:0; line-height:1;">🍬 US Candy Distributor</h1>
  <p style="color:{MUTED}; font-size:.82rem; margin:.3rem 0 0 0; font-family:monospace; letter-spacing:.04em;">
      Shipping Efficiency & Product Margin Analysis · 2021–2024 · Pandas + Plotly
  </p>
</div>
""", unsafe_allow_html=True)

c = Chart(
    'data/Candy_Sales.csv',
    'data/Candy_Factories.csv',
    'data/Candy_Products.csv',
    'data/Candy_Targets.csv',
    'data/uszips.csv'
)

with st.sidebar:
    st.markdown(f"""
    <div style="padding:.5rem 0 1rem 0; border-bottom:1px solid {BORDER}; margin-bottom:.5rem">
        <div style="font-size:1.1rem; font-weight:700; color:{PRIMARY};">🍬 Filters</div>
        <div style="font-size:.72rem; color:{MUTED}; margin-top:.2rem;">All charts update live</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">📅 Year</div>',
                unsafe_allow_html=True)

    all_years = c.unique_values('Year')
    years = st.multiselect(
        "Year", options=all_years, default=all_years,
        label_visibility="collapsed", key="f_year"
    )

    st.markdown('<div class="sidebar-section">🍫 Division</div>',
                unsafe_allow_html=True)
    all_divisions = c.unique_values("Division")
    divisions = st.multiselect(
        "Division", options=all_divisions, default=all_divisions,
        label_visibility="collapsed", key="f_division"
    )

    st.markdown('<div class="sidebar-section">🏭 Factory</div>',
                unsafe_allow_html=True)
    all_factories = c.unique_values("Factory")
    factories = st.multiselect(
        "Factory", options=all_factories, default=all_factories,
        label_visibility="collapsed", key="f_factory"
    )

    st.markdown('<div class="sidebar-section">🗺️ Region</div>',
                unsafe_allow_html=True)
    all_regions = c.unique_values("Region")
    regions = st.multiselect(
        "Region", options=all_regions, default=all_regions,
        label_visibility="collapsed", key="f_region"
    )

    st.markdown('<div class="sidebar-section">🚚 Ship Mode</div>',
                unsafe_allow_html=True)
    all_modes = c.unique_values("Ship Mode")
    ship_modes = st.multiselect(
        "Ship Mode", options=all_modes, default=all_modes,
        label_visibility="collapsed", key="f_mode"
    )

    st.markdown('<div class="sidebar-section">🍭 Product</div>',
                unsafe_allow_html=True)
    all_products = c.unique_values("Product Name")
    products = st.multiselect(
        "Product", options=all_products, default=all_products,
        label_visibility="collapsed", key="f_product"
    )

    st.markdown('<div class="sidebar-section">📏 Max Ship Distance (mi)</div>',
                unsafe_allow_html=True)
    max_dist_cap = int(c.df["distance_miles"].max()) + 1
    distance_miles = st.slider(
        "Max Distance", min_value=0, max_value=max_dist_cap,
        value=max_dist_cap, step=50,
        label_visibility="collapsed", key="f_dist"
    )

c.set_filters(**{
    "Year": years,
    "Division": divisions,
    "Factory": factories,
    "Region": regions,
    "Ship Mode": ship_modes,
    "Product Name": products,
    "distance_miles": distance_miles
})

kpis = c.compute_kpis()
k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("💰 Total Revenue", kpis['total_revenue'])
k2.metric("📈 Gross Profit", kpis['gross_profit'])
k3.metric("🎯 Overall Margin", kpis['overall_margin'])
k4.metric("📦 Total Orders",      kpis['total_orders'])
k5.metric("🚚 Avg Ship Distance", kpis['avg_ship_distance'])
k6.metric("👥 Unique Customers",  kpis['unique_customers'])

tab_overview, tab_routes, tab_products, tab_factories, tab_recs = st.tabs([
    "📊 Overview", "🚚 Shipping Routes", "🍫 Product Margins",
    "🏭 Factory Performance", "💡 Recommendations",
])
SEP = f"<hr style='border-color:{BORDER}'>"
with tab_overview:
    st.markdown("### Business Overview")

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(c.chart_monthly_trend(), width='stretch')
    with c2:
        st.plotly_chart(c.chart_yoy_growth(), width='stretch')

    c3, c4, c5 = st.columns(3)
    with c3:
        st.plotly_chart(c.chart_region_donut(), width='stretch')
    with c4:
        st.plotly_chart(c.chart_ship_mode(), width='stretch')
    with c5:
        st.plotly_chart(c.chart_division_revenue(), width='stretch')

    st.markdown(SEP, unsafe_allow_html=True)

    c6, c7 = st.columns(2)
    with c6:
        st.markdown("#### Sales vs Targets")
        st.plotly_chart(c.chart_sales_vs_targets(),  width='stretch')
    with c7:
        st.markdown("#### Division Target Summary")
        styled = c.div_vs_target.copy()
        styled["Status"] = styled["Pct_vs_Target"].apply(
            lambda v: "🔴 CRITICAL" if v < -50 else ("🟢 EXCEEDING" if v > 0 else "🟡 BELOW"))
        st.dataframe(styled[["Division", "Sales", "Target", "Gap", "Pct_vs_Target", "Status"]].round(2),
                     hide_index=True, width='stretch')
        critical = styled[styled["Status"] ==
                          "🔴 CRITICAL"]["Division"].tolist()
        if critical:
            st.info(
                f"⚠️ **{', '.join(critical)}** division(s) critically below target.")

with tab_routes:
    st.markdown("### Shipping Route Efficiency")
    st.caption(
        "**Efficiency Score** = Revenue per Mile × (Margin% / 100) · Min 5 orders per route")

    top_n = st.slider("Routes to display", 5, min(
        30, len(c.routes)), min(10, len(c.routes)), key="route_n")

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(c.chart_efficient_routes(top_n), width='stretch')
    with c2:
        st.plotly_chart(c.chart_inefficient_routes(top_n), width='stretch')

    st.markdown(SEP, unsafe_allow_html=True, width='stretch')
    st.plotly_chart(c.chart_route_scatter(), width='stretch')

    st.markdown(SEP, unsafe_allow_html=True, width='stretch')
    c3, c4 = st.columns([3, 2])
    with c3:
        st.plotly_chart(c.chart_factory_region_heatmap(),
                        width='stretch', key="factory_region_heatmap_1")
    with c4:
        st.markdown("#### Factory → Region Distance")
        pivot = c.fact_region.pivot(
            index="Factory", columns="Region", values="Avg_Dist").round(0)
        st.dataframe(pivot, width='stretch')

    st.markdown(SEP, unsafe_allow_html=True,  width='stretch')
    st.markdown("#### Full Route Table")
    st.dataframe(
        c.routes[["Factory", "State/Province", "Region", "Orders",
                  "Avg_Distance_mi", "Avg_Margin_Pct", "Efficiency_Score", "Total_Sales"]].round(2),
        hide_index=True, width='stretch', height=350)

with tab_products:
    st.markdown("### Product Margin Analysis")

    st.plotly_chart(c.chart_division_margin_gauge(), width='stretch')

    st.markdown(SEP, unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(c.chart_product_margin_bar(), width='stretch')
    with c2:
        st.plotly_chart(c.chart_product_margin_scatter(), width='stretch')

    st.markdown(SEP, unsafe_allow_html=True)
    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(c.chart_top_products_revenue(), width='stretch')
    with c4:
        st.markdown("#### Full Product Table")
        st.dataframe(
            c.prod_margin[["Division", "Product Name", "Factory",
                           "Total_Sales", "Total_Profit", "Total_Units", "Margin_Pct", "Avg_Dist_mi"]].round(2),
            hide_index=True, width='stretch', height=400)

with tab_factories:
    st.markdown("### Factory Performance")

    cols = st.columns(len(c.factory_perf))
    for col, (_, row) in zip(cols, c.factory_perf.iterrows()):
        col.metric(row["Factory"], f"${row['Total_Sales']:,.0f}",
                   f"{row['Margin_Pct']:.1f}% margin",
                   delta_color="normal" if row["Margin_Pct"] > 50 else "inverse")

    st.markdown(SEP, unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(c.chart_factory_performance(), width='stretch')
    with c2:
        st.plotly_chart(c.chart_factory_distance_box(), width='stretch')

    st.markdown(SEP, unsafe_allow_html=True)
    c3, c4 = st.columns([2, 1])
    with c3:
        st.plotly_chart(
            c.chart_factory_region_heatmap(), width='stretch', key="factory_region_heatmap_2")
    with c4:
        st.markdown("#### Factory Summary")
        st.dataframe(
            c.factory_perf[["Factory", "Orders", "Total_Sales",
                            "Total_Profit", "Margin_Pct", "Avg_Dist_mi"]].round(2),
            hide_index=True, width='stretch')
        low_margin = c.factory_perf[c.factory_perf["Margin_Pct"] < 20]
        if not low_margin.empty:
            names = ", ".join(low_margin["Factory"].tolist())
            st.warning(
                f"⚠️ **{names}** margin below 20% — far below company average.")

with tab_recs:
    st.markdown("### Strategic Recommendations")

    st.plotly_chart(c.chart_relocation_impact(), width='stretch')

    st.markdown(SEP, unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    # ── Q1: top 3 efficient routes
    top3 = c.routes.head(3)
    with col1:
        st.markdown("#### 🚚 Route Optimization")
        # Worst routes needing fixing
        worst = c.routes.tail(5).sort_values("Efficiency_Score")
        for _, r in worst.iterrows():
            st.error(f"**{r['Factory']} → {r['State/Province']}**  \n"
                     f"Distance: **{r['Avg_Distance_mi']:,.0f} mi** · "
                     f"Margin: {r['Avg_Margin_Pct']:.1f}% · "
                     f"Score: {r['Efficiency_Score']:.4f} · "
                     f"Orders: {int(r['Orders'])}")
        st.success(f"✅ **Gold Standard:** {top3.iloc[0]['Factory']} → {top3.iloc[0]['State/Province']}  \n"
                   f"{top3.iloc[0]['Avg_Distance_mi']:.0f} mi avg · "
                   f"Score {top3.iloc[0]['Efficiency_Score']:.4f}")

    # ── Q3: product margins
    best_prod = c.prod_margin.iloc[0] if len(c.prod_margin) else None
    worst_prod = c.prod_margin.iloc[-1] if len(c.prod_margin) else None
    with col2:
        st.markdown("#### 🍫 Product & Margin Actions")
        if worst_prod is not None and worst_prod["Margin_Pct"] < 20:
            st.error(f"**[CRITICAL] {worst_prod['Product Name']}** ({worst_prod['Factory']})  \n"
                     f"Margin: **{worst_prod['Margin_Pct']:.1f}%** · "
                     f"Sales: ${worst_prod['Total_Sales']:,.0f} · "
                     f"Profit: ${worst_prod['Total_Profit']:,.0f}  \n"
                     f"→ Renegotiate cost, reprice, or discontinue.")
        # Divisions below target
        critical_divs = c.div_vs_target[c.div_vs_target["Pct_vs_Target"] < -50]
        for _, row in critical_divs.iterrows():
            st.error(f"**[CRITICAL] {row['Division']} division — target gap**  \n"
                     f"Actual: **${row['Sales']:,.0f}** vs Target: ${row['Target']:,.0f} "
                     f"({row['Pct_vs_Target']:.1f}%)  \n"
                     f"→ Distribution/awareness issue, not a pricing problem.")
        if best_prod is not None:
            st.success(f"**[OPPORTUNITY] {best_prod['Product Name']}**  \n"
                       f"Best margin: **{best_prod['Margin_Pct']:.1f}%** · "
                       f"Sales: ${best_prod['Total_Sales']:,.0f} · "
                       f"Division: {best_prod['Division']}")

    st.markdown(SEP, unsafe_allow_html=True)

    # ── Dynamic relocation table
    st.markdown("#### 📋 Route Reassignment Impact")
    best_per_region = (c.fact_region.sort_values("Avg_Dist")
                       .groupby("Region").first().reset_index()
                       [["Region", "Factory", "Avg_Dist"]]
                       .rename(columns={"Factory": "Optimal_Factory", "Avg_Dist": "Optimal_Dist"}))
    primary = (c.routes.sort_values("Orders", ascending=False)
               .groupby("Factory").first().reset_index()
               [["Factory", "Region", "Orders", "Avg_Distance_mi"]]
               .rename(columns={"Region": "Primary_Region", "Avg_Distance_mi": "Current_Dist"}))
    impact = (primary.merge(best_per_region, left_on="Primary_Region", right_on="Region")
              .assign(Dist_Saved=lambda x: (x["Current_Dist"]-x["Optimal_Dist"]).round(0),
                      Total_Mi_Saved=lambda x: (
                  x["Orders"]*(x["Current_Dist"]-x["Optimal_Dist"])).round(0),
        Should_Move=lambda x: x["Factory"] != x["Optimal_Factory"])
        .query("Should_Move and Dist_Saved > 100")
        .sort_values("Dist_Saved", ascending=False))

    if impact.empty:
        st.info(
            "No significant route reassignment opportunities found with current filters.")
    else:
        st.dataframe(
            impact[["Factory", "Optimal_Factory", "Primary_Region",
                    "Current_Dist", "Optimal_Dist", "Dist_Saved", "Orders", "Total_Mi_Saved"]].round(0),
            hide_index=True, width='stretch')
        m1, m2, m3 = st.columns(3)
        m1.metric("Orders to Optimize",    f"{int(impact['Orders'].sum()):,}")
        m2.metric("Total Miles Saved",
                  f"{int(impact['Total_Mi_Saved'].sum()):,} mi")
        m3.metric("Avg Miles / Order",
                  f"{int(impact['Total_Mi_Saved'].sum()/impact['Orders'].sum()):,} mi")
