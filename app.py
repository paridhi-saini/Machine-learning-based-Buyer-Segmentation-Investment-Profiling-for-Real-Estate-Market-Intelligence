import streamlit as st
import pandas as pd

st.title("Buyer Segmentation Dashboard")

@st.cache_data
def load_data():
    return pd.read_csv("merged_data.csv")

data = load_data()

st.sidebar.header("Filters")

country = st.sidebar.selectbox(
    "Country",
    ["All"] + sorted(data["country"].dropna().unique())
)

region = st.sidebar.selectbox(
    "Region",
    ["All"] + sorted(data["region"].dropna().unique())
)

purpose = st.sidebar.selectbox(
    "Acquisition Purpose",
    ["All"] + sorted(data["acquisition_purpose"].dropna().unique())
)

client_type = st.sidebar.selectbox(
    "Client Type",
    ["All"] + sorted(data["client_type"].dropna().unique())
)

filtered_data = data.copy()

if country != "All":
    filtered_data = filtered_data[
        filtered_data["country"] == country
    ]

if region != "All":
    filtered_data = filtered_data[
        filtered_data["region"] == region
    ]

if purpose != "All":
    filtered_data = filtered_data[
        filtered_data["acquisition_purpose"] == purpose
    ]

if client_type != "All":
    filtered_data = filtered_data[
        filtered_data["client_type"] == client_type
    ]
if filtered_data.empty:
    st.warning("No clients match this filter combination.")
    st.stop()

st.header("Buyer Segmentation Overview")

st.caption("This dataset is transaction-level — clients with multiple sold properties appear once per property.")

col1, col2 = st.columns(2)

with col1:
    st.write("By transaction")
    cluster_counts = filtered_data['Buyer_Segment'].value_counts()
    st.bar_chart(cluster_counts)

with col2:
    st.write("By unique client")
    unique_counts = (
        filtered_data
        .drop_duplicates(subset='client_id')['Buyer_Segment']
        .value_counts()
    )
    st.bar_chart(unique_counts)

st.header("Investor Behavior Dashboard")

investment = filtered_data.groupby(
    "Buyer_Segment"
)["sale_price"].mean()

st.bar_chart(investment)

st.header("Geographic Buyer Analysis")

geo = pd.crosstab(
    filtered_data["region"],
    filtered_data["Buyer_Segment"]
)
st.dataframe(geo)

region_chart = filtered_data.groupby(
    "region"
)["Buyer_Segment"].count()

st.bar_chart(region_chart)

st.header("Segment Insights Panel")

insights = filtered_data.groupby(
    "Buyer_Segment"
)[
    [
        "Age",
        "satisfaction_score",
        "sale_price",
        "floor_area_sqft"
    ]
].mean()

loan_pct = (
    filtered_data.groupby("Buyer_Segment")["loan_applied"]
    .apply(lambda x: (x == "Yes").mean() * 100)
)

purpose_pct = (
    filtered_data.groupby("Buyer_Segment")["acquisition_purpose"]
    .apply(lambda x: (x == "Investment").mean() * 100)
)

insights["loan_applied_%"] = loan_pct
insights["investment_purpose_%"] = purpose_pct

st.dataframe(insights)