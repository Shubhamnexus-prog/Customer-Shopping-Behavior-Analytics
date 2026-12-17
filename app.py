
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Customer Shopping Analytics",
    page_icon="🛍️",
    layout="wide"
)

# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #f5f7fb;
}
h1 {
    color: #172554;
    font-weight: 700;
}
.metric-card {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. HEADER
# ==========================================

st.title("🛍️ Customer Shopping Behavior Analytics")
st.markdown(
    "### Interactive Business Intelligence Dashboard"
)
st.caption("Analyze customer purchases, revenue, products and subscription behavior.")

# ==========================================
# 4. LOAD DATA
# ==========================================

st.sidebar.header("📂 Upload Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload your cleaned CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    df = pd.read_csv(uploaded_file)

else:
    st.info("Please upload customer_shopping_behavior_cleaned.csv to continue.")
    st.stop()

# Normalize column names
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

# Handle common purchase amount column names
if "purchase_amount_(usd)" in df.columns:
    df.rename(
        columns={"purchase_amount_(usd)": "purchase_amount"},
        inplace=True
    )

if "purchase_amount_usd" in df.columns:
    df.rename(
        columns={"purchase_amount_usd": "purchase_amount"},
        inplace=True
    )

# ==========================================
# 5. DATA VALIDATION
# ==========================================

required_columns = [
    "purchase_amount",
    "customer_id",
    "age",
    "gender",
    "category",
    "item_purchased"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()

df["purchase_amount"] = pd.to_numeric(
    df["purchase_amount"], errors="coerce"
)

df = df.dropna(subset=["purchase_amount"])

# Create age groups if not already available
if "age_group" not in df.columns:

    df["age_group"] = pd.cut(
        df["age"],
        bins=[0, 25, 35, 45, 55, float("inf")],
        labels=["18-25", "26-35", "36-45", "46-55", "56+"]
    )

# ==========================================
# 6. SIDEBAR FILTERS
# ==========================================

st.sidebar.header("🎯 Dashboard Filters")

filtered_df = df.copy()

if "gender" in df.columns:

    gender_options = sorted(
        df["gender"].dropna().unique()
    )

    selected_gender = st.sidebar.multiselect(
        "Select Gender",
        gender_options,
        default=gender_options
    )

    filtered_df = filtered_df[
        filtered_df["gender"].isin(selected_gender)
    ]

if "category" in df.columns:

    category_options = sorted(
        df["category"].dropna().unique()
    )

    selected_category = st.sidebar.multiselect(
        "Select Category",
        category_options,
        default=category_options
    )

    filtered_df = filtered_df[
        filtered_df["category"].isin(selected_category)
    ]

if "age_group" in df.columns:

    age_options = sorted(
        df["age_group"].dropna().astype(str).unique()
    )

    selected_age = st.sidebar.multiselect(
        "Select Age Group",
        age_options,
        default=age_options
    )

    filtered_df = filtered_df[
        filtered_df["age_group"].astype(str).isin(selected_age)
    ]

if "subscription_status" in df.columns:

    subscription_options = sorted(
        df["subscription_status"].dropna().unique()
    )

    selected_subscription = st.sidebar.multiselect(
        "Subscription Status",
        subscription_options,
        default=subscription_options
    )

    filtered_df = filtered_df[
        filtered_df["subscription_status"].isin(
            selected_subscription
        )
    ]

if filtered_df.empty:
    st.warning("No data available for selected filters.")
    st.stop()

# ==========================================
# 7. KPI METRICS
# ==========================================

total_revenue = filtered_df["purchase_amount"].sum()

total_customers = (
    filtered_df["customer_id"].nunique()
)

average_purchase = (
    filtered_df["purchase_amount"].mean()
)

if "review_rating" in filtered_df.columns:
    average_rating = pd.to_numeric(
        filtered_df["review_rating"],
        errors="coerce"
    ).mean()
else:
    average_rating = None

st.subheader("📊 Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"${total_revenue:,.2f}"
)

col2.metric(
    "Total Customers",
    f"{total_customers:,}"
)

col3.metric(
    "Average Purchase",
    f"${average_purchase:,.2f}"
)

col4.metric(
    "Average Rating",
    f"{average_rating:.2f} / 5"
    if pd.notna(average_rating)
    else "N/A"
)

st.divider()

# ==========================================
# 8. REVENUE BY AGE GROUP
# ==========================================

st.subheader("👥 Revenue Analysis")

col1, col2 = st.columns(2)

with col1:

    age_revenue = (
        filtered_df.groupby("age_group", observed=False)
        ["purchase_amount"]
        .sum()
        .reset_index()
    )

    age_revenue = age_revenue.sort_values(
        "purchase_amount",
        ascending=False
    )

    fig = px.bar(
        age_revenue,
        x="age_group",
        y="purchase_amount",
        color="age_group",
        title="Revenue by Age Group",
        labels={
            "age_group": "Age Group",
            "purchase_amount": "Revenue ($)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 9. REVENUE BY CATEGORY
# ==========================================

with col2:

    category_revenue = (
        filtered_df.groupby("category")
        ["purchase_amount"]
        .sum()
        .reset_index()
        .sort_values("purchase_amount", ascending=False)
    )

    fig = px.pie(
        category_revenue,
        names="category",
        values="purchase_amount",
        title="Revenue Contribution by Category",
        hole=0.45
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 10. PRODUCT ANALYSIS
# ==========================================

st.subheader("🛒 Product Analysis")

col1, col2 = st.columns(2)

with col1:

    top_products = (
        filtered_df["item_purchased"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    top_products.columns = [
        "Product",
        "Purchase Count"
    ]

    fig = px.bar(
        top_products,
        x="Purchase Count",
        y="Product",
        orientation="h",
        title="Top 10 Purchased Products",
        text="Purchase Count"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    if "season" in filtered_df.columns:

        season_data = (
            filtered_df.groupby("season")
            ["purchase_amount"]
            .sum()
            .reset_index()
        )

        fig = px.bar(
            season_data,
            x="season",
            y="purchase_amount",
            color="season",
            title="Revenue by Season"
        )

        st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 11. SUBSCRIPTION ANALYSIS
# ==========================================

st.subheader("📈 Customer Subscription Analysis")

col1, col2 = st.columns(2)

with col1:

    if "subscription_status" in filtered_df.columns:

        subscription_data = (
            filtered_df["subscription_status"]
            .value_counts()
            .reset_index()
        )

        subscription_data.columns = [
            "Subscription Status",
            "Customers"
        ]

        fig = px.pie(
            subscription_data,
            names="Subscription Status",
            values="Customers",
            title="Subscription Distribution",
            hole=0.5
        )

        st.plotly_chart(fig, use_container_width=True)

with col2:

    if {
        "previous_purchases",
        "subscription_status"
    }.issubset(filtered_df.columns):

        repeat_buyers = filtered_df[
            filtered_df["previous_purchases"] > 5
        ]

        repeat_data = (
            repeat_buyers["subscription_status"]
            .value_counts()
            .reset_index()
        )

        repeat_data.columns = [
            "Subscription Status",
            "Repeat Buyers"
        ]

        fig = px.bar(
            repeat_data,
            x="Subscription Status",
            y="Repeat Buyers",
            color="Subscription Status",
            title="Repeat Buyers vs Subscription"
        )

        st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 12. SHIPPING ANALYSIS
# ==========================================

if "shipping_type" in filtered_df.columns:

    st.subheader("🚚 Shipping Analysis")

    shipping_data = (
        filtered_df.groupby("shipping_type")
        ["purchase_amount"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        shipping_data,
        x="shipping_type",
        y="purchase_amount",
        color="shipping_type",
        title="Revenue by Shipping Type"
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 13. CUSTOMER DATA TABLE
# ==========================================

st.subheader("📋 Customer Shopping Data")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# ==========================================
# 14. DOWNLOAD FILTERED DATA
# ==========================================

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8-sig")

st.download_button(
    label="⬇️ Download Filtered Dataset",
    data=csv_data,
    file_name="customer_shopping_behavior_filtered.csv",
    mime="text/csv"
)

# ==========================================
# 15. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <center>
    <p>Customer Shopping Behavior Analytics Dashboard</p>
    <p>Developed using Python, Streamlit, Pandas and Plotly</p>
    </center>
    """,
    unsafe_allow_html=True
)
