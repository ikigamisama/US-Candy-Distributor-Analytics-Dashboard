
import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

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

FACTORY_COLORS = {
    "Lot's O' Nuts":    PRIMARY,
    "Wicked Choccy's":  SECONDARY,
    "Secret Factory":   C_TEAL,
    "The Other Factory": C_RED,
    "Sugar Shack":      C_PURPLE,
}
DIVISION_COLORS = {"Chocolate": PRIMARY, "Sugar": C_PURPLE, "Other": SECONDARY}
REGION_COLORS = {"Atlantic": C_BLUE, "Gulf": C_TEAL,
                 "Interior": C_PURPLE, "Pacific": SECONDARY}

PLOTLY_LAYOUT = dict(
    paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
    font=dict(family="Inter, sans-serif", color=TEXT, size=12),
    margin=dict(l=40, r=20, t=44, b=40),
    legend=dict(bgcolor=SURFACE2, bordercolor=BORDER, borderwidth=1,
                font=dict(color=TEXT, size=12)),
)

BASE_AXIS = dict(
    gridcolor=BORDER, linecolor=BORDER,
    tickfont=dict(color=MUTED, size=10), title_font=dict(color=MUTED),
)


@st.cache_data
def load_data(csv_file: str):
    df = pd.read_csv(csv_file)
    return df


class Data:
    def __init__(self, sales, factories, products, target, uszips):
        self.df, self.targets = self.init_data(load_data(sales), load_data(factories), load_data(
            products),  load_data(target), load_data(uszips))
        self.filtered_df = self.df.copy()
        self.filters = {
            "Year": None,
            "Division": None,
            "Factory": None,
            "Region": None,
            "Ship Mode": None,
            "Product Name": None,
            "distance_miles": None
        }

    def init_data(self, sales, factories, products, targets, uszips):
        sales["Postal Code"] = sales["Postal Code"].astype(str).str.zfill(5)
        uszips["zip"] = uszips["zip"].astype(str).str.zfill(5)

        sales = (sales
                 .merge(uszips.rename(columns={"lat": "cust_lat", "lng": "cust_lng"}),
                        left_on="Postal Code", right_on="zip", how="left")
                 .merge(products[["Product ID", "Factory"]], on="Product ID", how="left")
                 .merge(factories.rename(columns={"Latitude": "fact_lat", "Longitude": "fact_lng"}),
                        on="Factory", how="left")
                 .dropna(subset=["cust_lat", "cust_lng"])
                 )

        def haversine(lat1, lng1, lat2, lng2):
            R = 3958.8
            p1, p2 = np.radians(lat1), np.radians(lat2)
            dp, dl = np.radians(lat2-lat1), np.radians(lng2-lng1)
            a = np.sin(dp/2)**2 + np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2
            return R * 2 * np.arcsin(np.sqrt(a))

        sales["distance_miles"] = haversine(
            sales["fact_lat"], sales["fact_lng"],  sales["cust_lat"], sales["cust_lng"])
        sales["margin_pct"] = sales["Gross Profit"] / sales["Sales"] * 100
        sales["revenue_per_mile"] = sales["Sales"] / sales["distance_miles"]
        sales["Order Date"] = pd.to_datetime(sales["Order Date"])
        sales["Year"] = sales["Order Date"].dt.year
        sales["YearMonth"] = sales["Order Date"].dt.to_period("M").astype(str)

        return sales, targets

    def set_filters(self, **kwargs):
        self.filters.update(kwargs)
        self.apply_filters()

    def apply_filters(self):
        df = self.df.copy()

        for column in ["Year", "Division", "Factory", "Region", "Ship Mode", "Product Name"]:
            values = self.filters.get(column)
            if values and len(values) > 0:
                df = df[df[column].isin(values)]

        max_distance = self.filters.get("distance_miles")
        if max_distance is not None:
            df = df[df["distance_miles"] <= max_distance]

        self.filtered_df = df

    def unique_values(self, column):
        return sorted(self.df[column].dropna().unique())

    def compute_kpis(self):
        df = self.filtered_df

        return {
            'total_revenue':  f"${df['Sales'].sum():,.0f}",
            'gross_profit': f"${df['Gross Profit'].sum():,.0f}",
            'overall_margin': f"{df['Gross Profit'].sum()/df['Sales'].sum()*100:.1f}%",
            'total_orders': f"{len(df):,}",
            'avg_ship_distance': f"{df['distance_miles'].mean():,.0f} mi",
            'unique_customers': f"{df['Customer ID'].nunique():,}"
        }

    def compute_aggs(self):
        df = self.filtered_df
        routes = (df
                  .groupby(["Factory", "State/Province", "Region"])
                  .agg(Orders=("Row ID", "count"), Avg_Distance_mi=("distance_miles", "mean"),
                       Total_Sales=("Sales", "sum"), Total_Profit=("Gross Profit", "sum"),
                       Avg_Margin_Pct=("margin_pct", "mean"), Avg_Rev_per_Mile=("revenue_per_mile", "mean"))
                  .reset_index()
                  .assign(Efficiency_Score=lambda x: (x["Avg_Rev_per_Mile"]*x["Avg_Margin_Pct"]/100).round(4))
                  .query("Orders >= 5")
                  .sort_values("Efficiency_Score", ascending=False)
                  .reset_index(drop=True)
                  )
        prod_margin = (df
                       .groupby(["Division", "Product Name", "Factory"])
                       .agg(Total_Sales=("Sales", "sum"), Total_Profit=("Gross Profit", "sum"),
                            Total_Units=("Units", "sum"), Avg_Dist_mi=("distance_miles", "mean"))
                       .reset_index()
                       .assign(Margin_Pct=lambda x: (x["Total_Profit"]/x["Total_Sales"]*100).round(2))
                       .sort_values("Margin_Pct", ascending=False).reset_index(drop=True)
                       )
        factory_perf = (df
                        .groupby("Factory")
                        .agg(Orders=("Row ID", "count"), Total_Sales=("Sales", "sum"),
                             Total_Profit=("Gross Profit", "sum"), Avg_Dist_mi=("distance_miles", "mean"))
                        .reset_index()
                        .assign(Margin_Pct=lambda x: (x["Total_Profit"]/x["Total_Sales"]*100).round(2))
                        .sort_values("Total_Sales", ascending=False)
                        )
        div_margin = (df
                      .groupby("Division")
                      .agg(Total_Sales=("Sales", "sum"), Total_Profit=("Gross Profit", "sum"),
                           Total_Units=("Units", "sum"))
                      .reset_index()
                      .assign(Margin_Pct=lambda x: (x["Total_Profit"]/x["Total_Sales"]*100).round(2))
                      .sort_values("Margin_Pct", ascending=False)
                      )
        monthly = (df
                   .groupby("YearMonth")
                   .agg(Sales=("Sales", "sum"), Profit=("Gross Profit", "sum"), Orders=("Row ID", "count"))
                   .reset_index().sort_values("YearMonth")
                   .assign(Margin_Pct=lambda x: (x["Profit"]/x["Sales"]*100).round(2))
                   )
        regional = (df
                    .groupby("Region")
                    .agg(Orders=("Row ID", "count"), Total_Sales=("Sales", "sum"),
                         Total_Profit=("Gross Profit", "sum"), Avg_Dist_mi=("distance_miles", "mean"))
                    .reset_index()
                    .assign(Margin_Pct=lambda x: (x["Total_Profit"]/x["Total_Sales"]*100).round(2))
                    .sort_values("Total_Sales", ascending=False)
                    )
        fact_region = (df
                       .groupby(["Factory", "Region"])
                       .agg(Avg_Dist=("distance_miles", "mean"), Orders=("Row ID", "count"))
                       .reset_index().round(1)
                       )
        div_vs_target = (df
                         .groupby("Division")["Sales"].sum().reset_index()
                         .merge(self.targets, on="Division", how="left")
                         .assign(Gap=lambda x: x["Sales"]-x["Target"],
                                 Pct_vs_Target=lambda x: ((x["Sales"]/x["Target"]-1)*100).round(2))
                         )
        yoy = (df
               .groupby("Year")
               .agg(Orders=("Row ID", "count"), Revenue=("Sales", "sum"), Profit=("Gross Profit", "sum"))
               .reset_index()
               .assign(Margin_Pct=lambda x: (x["Profit"]/x["Revenue"]*100).round(2),
                       Revenue_Growth=lambda x: x["Revenue"].pct_change()*100)
               )

        return routes, prod_margin, factory_perf, div_margin, monthly, regional, fact_region, div_vs_target, yoy


def get_title_style() -> dict:
    theme = st.get_option("theme.base") or "light"

    return {
        'font': {
            'size': 22,
            'color': 'white' if theme != "dark" else "#2d3748"
        }
    }


def hex_to_rgba(hex_color: str, alpha: float) -> str:
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


class Chart(Data):
    def __init__(self, sales: str, factories: str, products: str, target: str, uszips: str, theme: str = "plotly"):
        super().__init__(sales, factories, products, target, uszips)
        self.theme = theme
        self.routes, self.prod_margin, self.factory_perf, self.div_margin, self.monthly, self.regional, self.fact_region, self.div_vs_target, self.yoy = self.compute_aggs()

    def chart_monthly_trend(self) -> go.Figure:
        monthly = self.monthly
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=monthly["YearMonth"], y=monthly["Sales"], name="Revenue",
                                 mode="lines", line=dict(color=PRIMARY, width=2.5),
                                 fill="tozeroy", fillcolor="rgba(245,200,66,0.07)"))
        fig.add_trace(go.Scatter(x=monthly["YearMonth"], y=monthly["Profit"], name="Gross Profit",
                                 mode="lines", line=dict(color=C_TEAL, width=2.5),
                                 fill="tozeroy", fillcolor="rgba(110,198,160,0.07)"))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Monthly Revenue & Profit Trend"},
                          xaxis=dict(**BASE_AXIS, tickangle=45,
                                     tickvals=monthly["YearMonth"][::3].tolist()),
                          yaxis=dict(**BASE_AXIS, tickprefix="$"), height=350)
        return fig

    def chart_sales_vs_targets(self) -> go.Figure:
        div_vs_target = self.div_vs_target
        colors = [DIVISION_COLORS.get(d, PRIMARY)
                  for d in div_vs_target["Division"]]
        fig = go.Figure()
        fig.add_trace(go.Bar(name="Actual Sales", x=div_vs_target["Division"],
                             y=div_vs_target["Sales"], marker_color=colors, marker_line_width=0))
        fig.add_trace(go.Bar(name="Target", x=div_vs_target["Division"],
                             y=div_vs_target["Target"], marker_color="rgba(255,255,255,0.1)",
                             marker_line_color=MUTED, marker_line_width=1.5))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Actual Sales vs Target by Division"},
                          barmode="group", yaxis=dict(**BASE_AXIS, tickprefix="$"), height=350)
        return fig

    def chart_region_donut(self) -> go.Figure:
        regional = self.regional
        colors = [REGION_COLORS.get(r, PRIMARY) for r in regional["Region"]]
        fig = go.Figure(go.Pie(labels=regional["Region"], values=regional["Total_Sales"],
                               hole=0.55, marker=dict(colors=colors, line=dict(color=BG, width=2)),
                               textinfo="label+percent", textfont=dict(color=TEXT, size=11),
                               insidetextorientation="auto"))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={**get_title_style(), "text": "Revenue by Region"},
                          showlegend=False, height=300)
        return fig

    def chart_division_revenue(self) -> go.Figure:
        div_margin = self.div_margin
        colors = [DIVISION_COLORS.get(d, PRIMARY)
                  for d in div_margin["Division"]]
        fig = go.Figure()
        fig.add_trace(go.Bar(name="Revenue", x=div_margin["Division"], y=div_margin["Total_Sales"],
                             marker_color=[hex_to_rgba(c, 0.8) for c in colors], marker_line_width=0))
        fig.add_trace(go.Bar(name="Profit", x=div_margin["Division"], y=div_margin["Total_Profit"],
                             marker_color=[hex_to_rgba(c, 0.35) for c in colors], marker_line_width=0))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Revenue & Profit by Division"},
                          barmode="group", yaxis=dict(**BASE_AXIS, tickprefix="$"), height=300)
        return fig

    def chart_yoy_growth(self) -> go.Figure:
        yoy = self.yoy
        fig = go.Figure()
        fig.add_trace(go.Bar(x=yoy["Year"], y=yoy["Revenue"], name="Revenue",
                             marker_color=PRIMARY, marker_line_width=0))
        fig.add_trace(go.Bar(x=yoy["Year"], y=yoy["Profit"], name="Profit",
                             marker_color=C_TEAL, marker_line_width=0))
        fig.add_trace(go.Scatter(x=yoy["Year"], y=yoy["Margin_Pct"], name="Margin %",
                                 mode="lines+markers", line=dict(color=SECONDARY, width=2.5, dash="dot"),
                                 marker=dict(size=7, color=SECONDARY), yaxis="y2"))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Year-over-Year Growth"},
                          barmode="group",
                          yaxis=dict(**BASE_AXIS, tickprefix="$",
                                     title="Revenue / Profit"),
                          yaxis2=dict(overlaying="y", side="right", ticksuffix="%", range=[0, 100],
                                      showgrid=False, tickfont=dict(color=SECONDARY, size=10)),
                          height=350)
        return fig

    def chart_ship_mode(self) -> go.Figure:
        df = self.filtered_df
        ship = (df.groupby("Ship Mode")
                .agg(Orders=("Row ID", "count")).reset_index()
                .sort_values("Orders", ascending=False))
        colors = [PRIMARY, SECONDARY, C_TEAL, C_PURPLE]
        fig = go.Figure(go.Pie(labels=ship["Ship Mode"], values=ship["Orders"], hole=0.5,
                               marker=dict(colors=colors[:len(ship)], line=dict(
                                   color=BG, width=2)),
                               textinfo="label+percent", textfont=dict(color=TEXT, size=11)))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Orders by Shipping Mode"},
                          showlegend=False, height=300)
        return fig

    def chart_efficient_routes(self, top_n=10) -> go.Figure:
        routes = self.routes
        d = routes.head(top_n).copy()
        d["label"] = d["Factory"] + " → " + d["State/Province"]
        d = d.sort_values("Efficiency_Score")
        fig = go.Figure(go.Bar(
            x=d["Efficiency_Score"], y=d["label"], orientation="h",
            marker_color=[FACTORY_COLORS.get(f, PRIMARY)
                          for f in d["Factory"]],
            marker_line_width=0,
            text=d["Avg_Distance_mi"].round(0).astype(str)+" mi",
            textposition="outside", textfont=dict(color=MUTED, size=10),
            customdata=d[["Avg_Margin_Pct", "Orders", "Total_Sales"]].values,
            hovertemplate=("<b>%{y}</b><br>Score:%{x:.4f}<br>Dist:%{text}<br>"
                           "Margin:%{customdata[0]:.1f}%<br>Orders:%{customdata[1]}<br>"
                           "Sales:$%{customdata[2]:,.0f}<extra></extra>")))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": f"Top {top_n} Most Efficient Routes"},
                          xaxis=dict(**BASE_AXIS, title="Efficiency Score"),
                          height=max(350, top_n*38))
        return fig

    def chart_inefficient_routes(self, top_n=10) -> go.Figure:
        routes = self.routes
        d = routes.tail(top_n).sort_values("Efficiency_Score").copy()
        d["label"] = d["Factory"] + " → " + d["State/Province"]
        fig = go.Figure(go.Bar(
            x=d["Avg_Distance_mi"], y=d["label"], orientation="h",
            marker_color=[FACTORY_COLORS.get(f, C_RED) for f in d["Factory"]],
            marker_line_width=0,
            text=d["Avg_Margin_Pct"].round(1).astype(str)+"% margin",
            textposition="outside", textfont=dict(color=MUTED, size=10),
            customdata=d[["Efficiency_Score", "Orders"]].values,
            hovertemplate=("<b>%{y}</b><br>Dist:%{x:,.0f}mi<br>Margin:%{text}<br>"
                           "Score:%{customdata[0]:.4f}<br>Orders:%{customdata[1]}<extra></extra>")))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": f"Top {top_n} Least Efficient Routes"},
                          xaxis=dict(**BASE_AXIS, title="Avg Distance (miles)",
                                     ticksuffix=" mi"),
                          height=max(350, top_n*38))
        return fig

    def chart_route_scatter(self) -> go.Figure:
        routes = self.routes
        fig = go.Figure()
        for factory, grp in routes.groupby("Factory"):
            fig.add_trace(go.Scatter(
                x=grp["Avg_Distance_mi"], y=grp["Avg_Margin_Pct"],
                mode="markers", name=factory,
                marker=dict(color=FACTORY_COLORS.get(factory, MUTED),
                            size=grp["Orders"].clip(5, 300)/10+6,
                            line=dict(color=BG, width=1), opacity=0.85),
                customdata=grp[["State/Province", "Orders",
                                "Efficiency_Score", "Total_Sales"]].values,
                hovertemplate=("<b>%{customdata[0]}</b><br>Dist:%{x:,.0f}mi<br>"
                               "Margin:%{y:.1f}%<br>Score:%{customdata[2]:.4f}<br>"
                               "Orders:%{customdata[1]}<br>Sales:$%{customdata[3]:,.0f}<extra></extra>")))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Route Map — Distance vs Margin (bubble = order volume)"},
                          xaxis=dict(**BASE_AXIS, title="Avg Distance (miles)",
                                     ticksuffix=" mi"),
                          yaxis=dict(
                              **BASE_AXIS, title="Avg Margin %", ticksuffix="%"),
                          height=440)
        return fig

    def chart_factory_region_heatmap(self) -> go.Figure:
        fact_region = self.fact_region
        pivot = fact_region.pivot(
            index="Factory", columns="Region", values="Avg_Dist").fillna(0)
        z = pivot.values
        fig = go.Figure(go.Heatmap(
            z=z, x=pivot.columns.tolist(), y=pivot.index.tolist(),
            colorscale=[[0, C_TEAL], [0.4, PRIMARY],
                        [0.8, SECONDARY], [1.0, C_RED]],
            text=[[f"{int(v):,} mi" for v in row] for row in z],
            texttemplate="%{text}", textfont=dict(size=12, color=BG),
            colorbar=dict(title=dict(text="Miles", font=dict(color=MUTED)),
                          tickfont=dict(color=MUTED), outlinecolor=BORDER, outlinewidth=1),
            hovertemplate="<b>%{y} → %{x}</b><br>%{text}<extra></extra>"))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Factory → Region Avg Distance Heatmap"},
                          xaxis=dict(side="top", tickfont=dict(
                              color=TEXT, size=11), showgrid=False),
                          yaxis=dict(tickfont=dict(color=TEXT, size=11),
                                     showgrid=False),
                          height=320)
        return fig

    def chart_product_margin_bar(self) -> go.Figure:
        prod_margin = self.prod_margin
        d = prod_margin.sort_values("Margin_Pct")
        colors = [C_RED if m < 20 else DIVISION_COLORS.get(div, PRIMARY)
                  for m, div in zip(d["Margin_Pct"], d["Division"])]
        names = d["Product Name"].str.replace(
            "Wonka Bar - ", "WB ").str.replace("Wonka Bar -", "WB")
        fig = go.Figure(go.Bar(
            x=d["Margin_Pct"], y=names, orientation="h",
            marker_color=colors, marker_line_width=0,
            text=d["Margin_Pct"].astype(str)+"%",
            textposition="outside", textfont=dict(color=MUTED, size=10),
            customdata=d[["Division", "Factory",
                          "Total_Sales", "Total_Units"]].values,
            hovertemplate=("<b>%{y}</b><br>Margin:%{x:.1f}%<br>Div:%{customdata[0]}<br>"
                           "Factory:%{customdata[1]}<br>Sales:$%{customdata[2]:,.0f}<br>"
                           "Units:%{customdata[3]:,}<extra></extra>")))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Product Margin % Ranking"},
                          xaxis=dict(**BASE_AXIS, title="Margin %",
                                     ticksuffix="%", range=[0, 100]),
                          height=max(380, len(d)*36))
        return fig

    def chart_product_margin_scatter(self) -> go.Figure:
        prod_margin = self.prod_margin
        fig = go.Figure()
        for div, grp in prod_margin.groupby("Division"):
            fig.add_trace(go.Scatter(
                x=grp["Total_Sales"], y=grp["Margin_Pct"], mode="markers+text", name=div,
                text=grp["Product Name"].str.replace(
                    "Wonka Bar - ", "WB ").str.replace("Wonka Bar -", "WB"),
                textposition="top center", textfont=dict(size=9, color=MUTED),
                marker=dict(color=DIVISION_COLORS.get(div, PRIMARY),
                            size=grp["Total_Units"].clip(10, 10000)/200+8,
                            line=dict(color=BG, width=1), opacity=0.9),
                customdata=grp[["Factory", "Total_Units"]].values,
                hovertemplate=("<b>%{text}</b><br>Sales:$%{x:,.0f}<br>Margin:%{y:.1f}%<br>"
                               "Factory:%{customdata[0]}<br>Units:%{customdata[1]:,}<extra></extra>")))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Margin % vs Revenue (bubble = unit volume)"},
                          xaxis=dict(
                              **BASE_AXIS, title="Total Sales ($)", tickprefix="$"),
                          yaxis=dict(**BASE_AXIS, title="Margin %",
                                     ticksuffix="%"),
                          height=440)
        return fig

    def chart_division_margin_gauge(self) -> go.Figure:
        div_margin = self.div_margin
        fig = go.Figure()
        rows = div_margin.reset_index(drop=True)
        n = len(rows)
        positions = [i/(n-1) if n > 1 else 0.5 for i in range(n)]
        half_w = 0.12
        for i, (_, row) in enumerate(rows.iterrows()):
            color = DIVISION_COLORS.get(row["Division"], PRIMARY)
            x0 = max(0, positions[i]-half_w)
            x1 = min(1, positions[i]+half_w)
            fig.add_trace(go.Indicator(
                mode="gauge+number",
                value=row["Margin_Pct"],
                number=dict(suffix="%", font=dict(color=color, size=26)),
                title={**get_title_style(), "text": row["Division"]},
                gauge=dict(axis=dict(range=[0, 100], tickfont=dict(color=MUTED, size=9)),
                           bar=dict(color=color), bgcolor=SURFACE2, bordercolor=BORDER,
                           steps=[dict(range=[0, 50], color="rgba(248,113,113,0.12)"),
                                  dict(range=[50, 70],
                                       color="rgba(245,200,66,0.12)"),
                                  dict(range=[70, 100], color="rgba(74,222,128,0.12)")]),
                domain=dict(x=[x0, x1], y=[0, 1])))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={**get_title_style(), "text": "Margin % by Division"}, height=260)
        return fig

    def chart_factory_performance(self) -> go.Figure:
        factory_perf = self.factory_perf
        fig = go.Figure()
        fig.add_trace(go.Bar(name="Revenue", x=factory_perf["Factory"], y=factory_perf["Total_Sales"],
                             marker_color=[FACTORY_COLORS.get(
                                 f, PRIMARY) for f in factory_perf["Factory"]],
                             marker_line_width=0, yaxis="y"))
        fig.add_trace(go.Scatter(name="Margin %", x=factory_perf["Factory"], y=factory_perf["Margin_Pct"],
                                 mode="markers+lines", marker=dict(color=SECONDARY, size=10, symbol="diamond"),
                                 line=dict(color=SECONDARY, width=2, dash="dot"), yaxis="y2"))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Factory Revenue & Margin %"},
                          yaxis=dict(
                              **BASE_AXIS, title="Total Revenue ($)", tickprefix="$"),
                          yaxis2=dict(overlaying="y", side="right", ticksuffix="%", range=[0, 100],
                                      showgrid=False, tickfont=dict(color=SECONDARY, size=10)),
                          height=380)
        return fig

    def chart_factory_distance_box(self) -> go.Figure:
        df = self.filtered_df
        fig = go.Figure()

        for factory in sorted(df["Factory"].dropna().unique()):
            base_color = FACTORY_COLORS.get(factory, PRIMARY)
            fdata = df[df["Factory"] == factory]["distance_miles"]

            fig.add_trace(go.Box(
                y=fdata,
                name=factory,
                marker_color=base_color,
                line_color=base_color,
                fillcolor=hex_to_rgba(base_color, 0.2),
                boxmean="sd"
            ))

        fig.update_layout(
            **PLOTLY_LAYOUT,
            title={**get_title_style(),
                   "text": "Shipping Distance Distribution by Factory"},
            yaxis=dict(**BASE_AXIS,
                       title="Distance (miles)",
                       ticksuffix=" mi"),
            showlegend=False,
            height=380
        )

        return fig

    def chart_top_products_revenue(self) -> go.Figure:
        prod_margin = self.prod_margin
        d = prod_margin.sort_values("Total_Sales", ascending=True).tail(10)
        colors = [DIVISION_COLORS.get(div, PRIMARY) for div in d["Division"]]
        names = d["Product Name"].str.replace(
            "Wonka Bar - ", "WB ").str.replace("Wonka Bar -", "WB")
        fig = go.Figure(go.Bar(x=d["Total_Sales"], y=names, orientation="h",
                               marker_color=colors, marker_line_width=0,
                               text=d["Margin_Pct"].astype(str)+"% margin",
                               textposition="outside", textfont=dict(color=MUTED, size=10),
                               hovertemplate="<b>%{y}</b><br>Revenue:$%{x:,.0f}<extra></extra>"))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Top Products by Revenue"},
                          xaxis=dict(
                              **BASE_AXIS, title="Total Sales ($)", tickprefix="$"),
                          height=380)
        return fig

    def chart_relocation_impact(self) -> go.Figure:
        routes = self.routes
        fact_region = self.fact_region

        best_per_region = (fact_region.sort_values("Avg_Dist")
                           .groupby("Region").first().reset_index()
                           [["Region", "Factory", "Avg_Dist"]]
                           .rename(columns={"Factory": "Optimal_Factory", "Avg_Dist": "Optimal_Dist"}))
        primary = (routes
                   .sort_values("Orders", ascending=False)
                   .groupby("Factory").first().reset_index()
                   [["Factory", "Region", "Orders", "Avg_Distance_mi"]]
                   .rename(columns={"Region": "Primary_Region", "Avg_Distance_mi": "Current_Dist"}))
        merged = (primary.merge(best_per_region, left_on="Primary_Region", right_on="Region")
                  .assign(Dist_Saved=lambda x: (x["Current_Dist"]-x["Optimal_Dist"]).round(0),
                          Should_Move=lambda x: x["Factory"] != x["Optimal_Factory"])
                  .query("Should_Move and Dist_Saved > 100")
                  .sort_values("Dist_Saved", ascending=False))
        if merged.empty:
            fig = go.Figure()
            fig.update_layout(**PLOTLY_LAYOUT,
                              title={
                                  **get_title_style(), "text": "No significant relocations found with current filters"},
                              height=200)
            return fig
        labels = merged["Factory"] + "\n→ " + merged["Optimal_Factory"]
        fig = go.Figure()
        fig.add_trace(go.Bar(name="Current Avg Distance", x=labels, y=merged["Current_Dist"],
                             marker_color=hex_to_rgba(C_RED, 0.733),  marker_line_width=0))
        fig.add_trace(go.Bar(name="Optimal Avg Distance", x=labels, y=merged["Optimal_Dist"],
                             marker_color=hex_to_rgba(C_TEAL, 0.733), marker_line_width=0))
        fig.update_layout(**PLOTLY_LAYOUT,
                          title={
                              **get_title_style(), "text": "Route Reassignment: Current vs Optimal Distance"},
                          barmode="group",
                          yaxis=dict(**BASE_AXIS, title="Avg Distance (miles)",
                                     ticksuffix=" mi"),
                          xaxis=dict(
                              **BASE_AXIS),
                          height=380)
        return fig
