import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Cloud Cost Analyzer",
    page_icon="☁️",
    layout="wide"
)

st.title("☁️ Cloud Cost Analyzer")
st.caption("Cloud Cost Monitoring and Optimization Dashboard")

# Sidebar
st.sidebar.header("Dashboard Controls")

uploaded_file = st.sidebar.file_uploader(
    "Upload Cloud Billing CSV",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Upload a cloud billing CSV to begin analysis.")
    st.stop()

# Read data
try:
    df = pd.read_csv(uploaded_file)
except Exception as e:
    st.error(f"Unable to read CSV: {e}")
    st.stop()

required_columns = [
    "Date", "Client", "Region", "Service", "Cost"
]

missing = [
    col for col in required_columns
    if col not in df.columns
]

if missing:
    st.error(f"Missing required columns: {missing}")
    st.stop()

# Data cleaning
df["Date"] = pd.to_datetime(
    df["Date"], errors="coerce"
)

df["Cost"] = pd.to_numeric(
    df["Cost"], errors="coerce"
)

df = df.dropna(
    subset=["Date", "Client", "Region", "Service", "Cost"]
)

if df.empty:
    st.error("No valid billing records found.")
    st.stop()

# Weekly period
df["Week"] = (
    df["Date"]
    .dt.to_period("W-SUN")
    .dt.start_time
)

# Region filter
regions = sorted(df["Region"].unique())

selected_regions = st.sidebar.multiselect(
    "Select Regions",
    options=regions,
    default=regions
)

df = df[
    df["Region"].isin(selected_regions)
].copy()

if df.empty:
    st.warning("No data available for selected regions.")
    st.stop()

# KPI calculations
total_cost = df["Cost"].sum()
total_clients = df["Client"].nunique()
total_services = df["Service"].nunique()

weekly_cost = (
    df.groupby("Week")["Cost"]
    .sum()
    .sort_index()
)

# KPI cards
col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Cloud Cost",
    f"${total_cost:,.2f}"
)

col2.metric(
    "Total Clients",
    total_clients
)

col3.metric(
    "Cloud Services",
    total_services
)

st.divider()

# Weekly trend
st.subheader("📈 Weekly Cloud Cost Trend")

weekly_df = weekly_cost.reset_index()

fig = px.line(
    weekly_df,
    x="Week",
    y="Cost",
    markers=True,
    title="Weekly Cloud Spending"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# Regional analysis
st.subheader("🌍 Regional Cost Analysis")

regional_cost = (
    df.groupby("Region")["Cost"]
    .sum()
    .reset_index()
)

fig_region = px.bar(
    regional_cost,
    x="Region",
    y="Cost",
    color="Region",
    title="Cloud Cost by Region"
)

st.plotly_chart(
    fig_region,
    use_container_width=True
)

# Client analysis
st.subheader("🏦 Client Cost Analysis")

client_cost = (
    df.groupby("Client")["Cost"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)

st.dataframe(
    client_cost,
    use_container_width=True
)

# Top 5 cost spikes
st.subheader("🚨 Top 5 Cost Spike Clients")

weeks = sorted(df["Week"].unique())

if len(weeks) >= 2:

    previous_week = weeks[-2]
    current_week = weeks[-1]

    comparison = df[
        df["Week"].isin([
            previous_week,
            current_week
        ])
    ].pivot_table(
        index="Client",
        columns="Week",
        values="Cost",
        aggfunc="sum",
        fill_value=0
    )

    comparison = comparison.reindex(
        columns=[previous_week, current_week],
        fill_value=0
    )

    comparison.columns = [
        "Previous Cost",
        "Current Cost"
    ]

    comparison["Cost Increase"] = (
        comparison["Current Cost"]
        - comparison["Previous Cost"]
    )

    comparison["Increase %"] = (
        comparison["Cost Increase"]
        / comparison["Previous Cost"].replace(0, float("nan"))
    ) * 100

    top5 = (
        comparison[
            comparison["Cost Increase"] > 0
        ]
        .sort_values(
            "Cost Increase",
            ascending=False
        )
        .head(5)
    )

    st.dataframe(
        top5,
        use_container_width=True
    )

    # Export
    csv = top5.to_csv().encode("utf-8")

    st.download_button(
        "Download Top 5 Cost Spike Report",
        data=csv,
        file_name="top5_cost_spikes.csv",
        mime="text/csv"
    )

else:
    st.warning(
        "At least two weeks of billing data are required."
    )

# Service analysis
st.subheader("⚙️ Service-Level Cost Analysis")

service_cost = (
    df.groupby("Service")["Cost"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)

fig_service = px.bar(
    service_cost,
    x="Service",
    y="Cost",
    color="Service",
    title="Cloud Spending by Service"
)

st.plotly_chart(
    fig_service,
    use_container_width=True
)

st.success("Cloud Cost Analysis Completed Successfully!")