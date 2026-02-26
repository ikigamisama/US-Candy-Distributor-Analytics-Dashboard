# 🍬 US Candy Distributor — Analytics Dashboard

**🌐 Live Demo → [us-candy-distributor-analytics-dashboard-iki.streamlit.app](https://us-candy-distributor-analytics-dashboard-iki.streamlit.app)**

---

A dark-themed, fully interactive analytics dashboard built with **Streamlit** and **Plotly**, analyzing shipping efficiency, product margins, factory performance, and strategic recommendations across a US candy distribution network spanning **2021–2024**.

---

## Overview

This dashboard turns raw sales, factory, product, and zip code data into actionable business intelligence. Every chart, KPI, and table responds dynamically to the sidebar filters — meaning every insight you see is always scoped to exactly the slice of data you care about.

The analysis centers on four core business questions:

1. What are the most efficient factory-to-customer shipping routes?
2. What are the least efficient factory-to-customer shipping routes?
3. Which product lines have the best margins?
4. Which product lines should be moved to a different factory to reduce shipping distance?

---

## Sidebar Filters

All filters are multiselect and apply globally — every chart, KPI, and table on every tab updates instantly when a filter changes.

| Filter                   | Description                                               |
| ------------------------ | --------------------------------------------------------- |
| **📅 Year**              | Narrow to one or more years between 2021 and 2024         |
| **🍫 Division**          | Filter by Chocolate, Sugar, or Other                      |
| **🏭 Factory**           | Select one or more of the five production facilities      |
| **🗺️ Region**            | Choose from Atlantic, Gulf, Interior, and Pacific         |
| **🚚 Ship Mode**         | Standard Class, Second Class, First Class, or Same Day    |
| **🍭 Product**           | Filter down to specific product lines                     |
| **📏 Max Ship Distance** | Slider to cap routes by maximum average distance in miles |

An active filter summary at the bottom of the sidebar shows which filters are currently applied. A **Reset** button restores all filters to their defaults in one click.

---

## Top-Level KPIs

These six metrics sit above the tabs and are always visible regardless of which tab is active. They reflect the currently filtered dataset.

- 💰 **Total Revenue** — Sum of all sales across filtered orders
- 📈 **Gross Profit** — Total profit after product costs
- 🎯 **Overall Margin** — Gross profit as a percentage of revenue
- 📦 **Total Orders** — Count of individual orders in the filtered view
- 🚚 **Avg Ship Distance** — Mean haversine distance in miles from factory to customer
- 👥 **Unique Customers** — Distinct customer count across filtered orders

---

## Tabs

### 📊 Overview

A high-level business summary covering revenue trends, growth, and divisional performance.

- **Monthly Revenue & Profit Trend** — Line chart showing revenue and gross profit month by month across all years, revealing seasonality and growth trajectory
- **Year-over-Year Growth** — Grouped bar chart of annual revenue and profit with a margin % overlay line on a secondary axis
- **Revenue by Region** — Donut chart showing the share of total sales across Atlantic, Gulf, Interior, and Pacific regions
- **Orders by Shipping Mode** — Donut chart breaking down order volume by Standard Class, Second Class, First Class, and Same Day
- **Revenue & Profit by Division** — Grouped bar chart comparing Chocolate, Sugar, and Other divisions side by side
- **Actual Sales vs Target by Division** — Grouped bar chart overlaying actual performance against divisional targets
- **Division Target Summary Table** — Table showing each division's actual sales, target, gap, percentage vs target, and a status flag (🟢 Exceeding, 🟡 Below, 🔴 Critical)

---

### 🚚 Shipping Routes

Deep-dive into route-level efficiency using a custom **Efficiency Score** defined as Revenue per Mile × (Margin% ÷ 100). A minimum of 5 orders is required for a route to appear. A slider controls how many routes are shown in the ranked charts.

- **Most Efficient Routes** — Horizontal bar chart of the top N routes ranked by Efficiency Score, color-coded by factory, with average distance annotated on each bar
- **Least Efficient Routes** — Horizontal bar chart of the bottom N routes ranked by distance, showing how far misaligned factory-region pairings waste mileage
- **Route Efficiency Scatter** — Bubble chart plotting every route by distance (x-axis) vs margin % (y-axis), with bubble size representing order volume and color representing factory — reveals the ideal zone of short distance + high margin
- **Factory × Region Distance Heatmap** — Color-coded grid showing the average shipping distance from each factory to each region; green = short, red = long
- **Factory → Region Distance Table** — Pivot table version of the heatmap for precise numeric reference
- **Full Route Table** — Complete filterable table of all qualifying routes with factory, state, region, order count, average distance, average margin, efficiency score, and total sales

---

### 🍫 Product Margins

Analysis of profitability at the product and division level.

- **Division Margin Gauges** — One gauge per division showing margin % against a 0–100% scale with color-coded zones (red below 50%, amber 50–70%, green above 70%)
- **Product Margin % Ranking** — Horizontal bar chart ranking all products from highest to lowest margin, colored by division, with products below 20% margin highlighted in red
- **Margin % vs Revenue Scatter** — Bubble chart plotting each product by total sales (x-axis) vs margin % (y-axis), with bubble size representing unit volume — useful for identifying high-margin, high-volume opportunities
- **Top Products by Revenue** — Horizontal bar chart of the top 10 products by total sales with margin % annotated on each bar
- **Full Product Table** — Detailed table showing division, product name, factory, total sales, total profit, unit volume, margin %, and average shipping distance

---

### 🏭 Factory Performance

Performance breakdown across all five production facilities.

- **Factory KPI Cards** — One metric card per factory showing total revenue and margin %, with color-coded delta to flag factories below 50% margin
- **Factory Revenue & Margin % Chart** — Bar chart of total revenue per factory with a margin % line overlay on a secondary axis
- **Shipping Distance Distribution by Factory** — Box plot showing the spread, median, and standard deviation of shipping distances per factory — a wide spread indicates a factory serving geographically mismatched customers
- **Factory × Region Distance Heatmap** — Same heatmap as in the Routes tab, included here for factory-level context
- **Factory Summary Table** — Compact table of orders, total sales, total profit, margin %, and average distance per factory
- A warning banner appears automatically if any factory's margin falls below 20%

---

### 💡 Recommendations

Synthesizes findings from all other tabs into prioritized, data-driven recommendations. All content on this tab is computed dynamically from the filtered dataset.

- **Route Reassignment Chart** — Grouped bar chart comparing current average distance versus optimal average distance for each recommended factory swap, showing the magnitude of potential savings
- **Route Optimization Cards** — The worst-performing routes are surfaced automatically with their factory, state, distance, margin, and efficiency score. The gold-standard route (highest efficiency score) is also highlighted as a benchmark
- **Product & Margin Action Cards** — If any product has a margin below 20%, a critical alert is raised automatically with its factory, sales, and profit. Divisions critically below target are flagged with the gap amount. The best-margin product is also surfaced as an expansion opportunity
- **Route Reassignment Impact Table** — Dynamic table identifying which factories should serve which regions instead, with distance savings per order, orders affected, and total miles saved
- **Reassignment Summary KPIs** — Three bottom-line metrics: total orders that could be optimized, total miles that would be saved, and average miles saved per order

---

## Live Application

The dashboard is deployed and publicly accessible at:

> **[https://us-candy-distributor-analytics-dashboard-iki.streamlit.app](https://us-candy-distributor-analytics-dashboard-iki.streamlit.app)**

No login or account is required. All filters, charts, and tables are fully interactive in the browser — no local setup needed to explore the analysis.

---

## Data Sources

| File                  | Description                                                                                         |
| --------------------- | --------------------------------------------------------------------------------------------------- |
| `Candy_Sales.csv`     | Order-level transaction data including product, customer, postal code, ship mode, sales, and profit |
| `Candy_Factories.csv` | Factory names and geographic coordinates (latitude/longitude)                                       |
| `Candy_Products.csv`  | Product catalog linking product IDs to factory and division                                         |
| `Candy_Targets.csv`   | Annual sales targets by division                                                                    |
| `uszips.csv`          | US zip code reference with latitude and longitude for customer location mapping                     |

---

## How Distances Are Calculated

Shipping distances are computed using the **Haversine formula** — the great-circle distance between two points on a sphere given their latitude and longitude. This gives a straight-line "as the crow flies" distance in miles between each factory's coordinates and each customer's zip code centroid. While this is not road distance, it is a consistent and unbiased proxy for comparing route efficiency across the network.

---

## Key Findings (Full Dataset)

- **Lot's O' Nuts → Arizona** is the gold standard route: 57 miles average, efficiency score of 0.19 — the factory ships to its own home state
- **Wicked Choccy's (GA) → Pacific states** averages over 2,150 miles per shipment across 1,328 orders — these should be served by Lot's O' Nuts (AZ) at ~590 miles
- **Lot's O' Nuts (AZ) → Atlantic states** averages over 2,052 miles per shipment across 1,593 orders — these should be served by Wicked Choccy's (GA) at ~688 miles
- **Kazookles** has a 7.69% margin — the company average is 65.9% — generating only $93 profit from $1,206 in sales
- **Sugar division** is 97% below its $15,000 annual target despite having product margins between 40–80%, pointing to a distribution or awareness gap rather than a pricing problem
- **Chocolate division** exceeds its target by 378% and represents 93% of total company revenue
- Revenue grew **64%** from 2021 to 2024 while margin % remained stable at ~66%, indicating disciplined pricing throughout the growth period
