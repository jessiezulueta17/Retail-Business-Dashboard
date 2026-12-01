
import streamlit as st
import pandas as pd
import plotly.express as px

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Retail Business Decision Support Dashboard",
    page_icon="🛒",
    layout="wide"
)

# LOAD DATA
@st.cache_data
def load_data():
    products = pd.read_csv("top_10_products.csv")
    associations = pd.read_csv("top_10_associations.csv")
    rules = pd.read_csv("retail_association_rules.csv")

    return products, associations, rules

products, associations, rules = load_data()

# HEADER
st.title("🛒 Retail Business Decision Support Dashboard")
st.caption(
    "Retail Product Purchasing Pattern Analysis "
    "Using Association Rule Mining"
)

st.divider()

# KPI METRICS
col1, col2, col3 = st.columns(3)

col1.metric(
    "Top Purchased Product",
    products.iloc[0]["Product"]
)

col2.metric(
    "Total Association Rules",
    len(rules)
)

col3.metric(
    "Highest Lift",
    f"{rules['lift'].max():.2f}"
)

st.divider()

# TOP PRODUCTS
st.subheader("📊 Top 10 Most Frequently Purchased Products")

fig_products = px.bar(
    products.sort_values("Transaction Count"),
    x="Transaction Count",
    y="Product",
    orientation="h",
    text="Transaction Count",
    title="Most Frequently Purchased Products"
)

fig_products.update_layout(
    yaxis_title="Product",
    xaxis_title="Transaction Count"
)

st.plotly_chart(fig_products, use_container_width=True)

st.divider()

# PRODUCT ASSOCIATIONS
st.subheader("🔗 Top 10 Product Associations")

associations["Association"] = (
    associations["Product A"]
    + " → "
    + associations["Product B"]
)

fig_associations = px.bar(
    associations.sort_values("lift"),
    x="lift",
    y="Association",
    orientation="h",
    text="lift",
    title="Product Associations by Lift"
)

fig_associations.update_layout(
    xaxis_title="Lift",
    yaxis_title="Product Association"
)

st.plotly_chart(
    fig_associations,
    use_container_width=True
)

st.divider()

# INTERACTIVE RULE EXPLORER
st.subheader("🔍 Explore Association Rules")

product_options = sorted(
    rules["Product A"].dropna().unique().tolist()
)

selected_product = st.selectbox(
    "Select Product A",
    ["All Products"] + product_options
)

min_lift = st.slider(
    "Minimum Lift",
    min_value=0.0,
    max_value=float(rules["lift"].max()),
    value=1.0,
    step=0.5
)

filtered_rules = rules[
    rules["lift"] >= min_lift
]

if selected_product != "All Products":
    filtered_rules = filtered_rules[
        filtered_rules["Product A"] == selected_product
    ]

st.write(
    f"Number of matching rules: {len(filtered_rules)}"
)

st.dataframe(
    filtered_rules.sort_values(
        "lift",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)

st.divider()

# BUSINESS INSIGHTS
st.subheader("💡 Business Decision Support")

st.markdown("""
- **Inventory Planning:** Monitor frequently purchased products
  when reviewing inventory priorities.
- **Product Bundling:** Consider products with strong association
  rules for possible bundle promotions.
- **Marketing Strategy:** Use purchasing patterns as a basis
  for promotional planning.
- **Decision Support:** Review support, confidence, and lift
  before selecting product combinations.
""")

st.caption(
    "Dataset source: UCI Online Retail Dataset (2010–2011). "
    "Association rules indicate purchasing co-occurrence, "
    "not causation."
)
