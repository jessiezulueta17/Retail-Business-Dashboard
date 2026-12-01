import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Retail Business Decision Support Dashboard",
    page_icon="🛒",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    .kpi-card {
        background: linear-gradient(135deg, #f8fbff, #edf4ff);
        border: 1px solid #d9e5f5;
        border-radius: 12px;
        padding: 18px 20px;
        min-height: 125px;
    }
    .kpi-label {
        color: #526174;
        font-size: 0.92rem;
        font-weight: 600;
        margin-bottom: 10px;
    }
    .kpi-value {
        color: #163b68;
        font-size: 1.45rem;
        font-weight: 700;
        line-height: 1.35;
        overflow-wrap: anywhere;
    }
    .section-note {
        color: #68778a;
        font-size: 0.9rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
@st.cache_data
def load_data():
    products = pd.read_csv("top_10_products.csv")
    associations = pd.read_csv("top_10_associations.csv")
    rules = pd.read_csv("retail_association_rules.csv")

    # Remove accidental spaces from column names
    products.columns = products.columns.str.strip()
    associations.columns = associations.columns.str.strip()
    rules.columns = rules.columns.str.strip()

    # Convert metric columns to numeric values
    for column in ["Transaction Count"]:
        if column in products.columns:
            products[column] = pd.to_numeric(
                products[column], errors="coerce"
            )

    for column in ["support", "confidence", "lift"]:
        if column in associations.columns:
            associations[column] = pd.to_numeric(
                associations[column], errors="coerce"
            )
        if column in rules.columns:
            rules[column] = pd.to_numeric(
                rules[column], errors="coerce"
            )

    return products, associations, rules


try:
    products, associations, rules = load_data()
except FileNotFoundError as error:
    st.error(
        f"Missing file: {error.filename}. "
        "Please make sure all three CSV files are uploaded "
        "to the same GitHub repository folder as app.py."
    )
    st.stop()
except Exception as error:
    st.error(f"Unable to load the dashboard data: {error}")
    st.stop()

# Check required columns
required_columns = {
    "products": ["Product", "Transaction Count"],
    "associations": ["Product A", "Product B", "lift"],
    "rules": ["Product A", "Product B", "support", "confidence", "lift"]
}

for data_name, columns in required_columns.items():
    data = {
        "products": products,
        "associations": associations,
        "rules": rules
    }[data_name]

    missing = [column for column in columns if column not in data.columns]
    if missing:
        st.error(
            f"The {data_name} CSV file is missing these columns: "
            + ", ".join(missing)
        )
        st.stop()

if products.empty or rules.empty:
    st.warning("The dataset files are empty. Please check the CSV files.")
    st.stop()

# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.title("🛒 Retail Business Decision Support Dashboard")
st.caption(
    "Retail Product Purchasing Pattern Analysis "
    "Using Association Rule Mining"
)
st.markdown(
    '<p class="section-note">An interactive dashboard for exploring '
    'frequently purchased products and product associations.</p>',
    unsafe_allow_html=True
)

st.divider()

# --------------------------------------------------
# KPI METRICS
# --------------------------------------------------
top_product = str(products.iloc[0]["Product"])
total_rules = len(rules)
highest_lift = rules["lift"].max()

kpi1, kpi2, kpi3 = st.columns(3)

with kpi1:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">🏆 Top Purchased Product</div>
            <div class="kpi-value">{top_product}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with kpi2:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">🔗 Total Association Rules</div>
            <div class="kpi-value">{total_rules:,}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with kpi3:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">📈 Highest Lift</div>
            <div class="kpi-value">{highest_lift:.2f}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()

# --------------------------------------------------
# TOP 10 MOST FREQUENTLY PURCHASED PRODUCTS
# --------------------------------------------------
st.subheader("📊 Top 10 Most Frequently Purchased Products")
st.caption(
    "Products ranked by the number of transactions in which they appeared."
)

top_products = (
    products.sort_values("Transaction Count", ascending=False)
    .head(10)
    .sort_values("Transaction Count", ascending=True)
)

fig_products = px.bar(
    top_products,
    x="Transaction Count",
    y="Product",
    orientation="h",
    text="Transaction Count",
    labels={
        "Transaction Count": "Number of Transactions",
        "Product": "Product"
    }
)

fig_products.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="inside",
    hovertemplate="<b>%{y}</b><br>Transactions: %{x:,.0f}<extra></extra>"
)

fig_products.update_layout(
    height=520,
    margin=dict(l=10, r=25, t=25, b=20),
    yaxis=dict(title="Product", automargin=True),
    xaxis=dict(title="Number of Transactions", rangemode="tozero")
)

st.plotly_chart(fig_products, use_container_width=True)

st.divider()

# --------------------------------------------------
# TOP 10 PRODUCT ASSOCIATIONS
# --------------------------------------------------
st.subheader("🔗 Top 10 Product Associations")
st.caption(
    "The chart displays the strongest product associations ranked by lift. "
    "Lift values are rounded to two decimal places."
)

association_chart = associations.dropna(
    subset=["Product A", "Product B", "lift"]
).copy()

association_chart["Association"] = (
    association_chart["Product A"].astype(str)
    + " → "
    + association_chart["Product B"].astype(str)
)

association_chart = (
    association_chart.sort_values("lift", ascending=False)
    .head(10)
    .sort_values("lift", ascending=True)
)

fig_associations = px.bar(
    association_chart,
    x="lift",
    y="Association",
    orientation="h",
    text="lift",
    labels={
        "lift": "Lift",
        "Association": "Product Association"
    }
)

fig_associations.update_traces(
    texttemplate="%{x:.2f}",
    textposition="inside",
    hovertemplate="<b>%{y}</b><br>Lift: %{x:.2f}<extra></extra>"
)

fig_associations.update_layout(
    height=520,
    margin=dict(l=10, r=25, t=25, b=20),
    xaxis_title="Lift",
    yaxis_title="Product Association"
)

st.plotly_chart(fig_associations, use_container_width=True)

st.divider()

# --------------------------------------------------
# INTERACTIVE ASSOCIATION RULE EXPLORER
# --------------------------------------------------
st.subheader("🔍 Explore Association Rules")
st.caption(
    "Filter the generated rules by antecedent product and minimum lift."
)

product_options = sorted(
    rules["Product A"].dropna().astype(str).unique().tolist()
)

filter_col1, filter_col2 = st.columns([2, 1])

with filter_col1:
    selected_product = st.selectbox(
        "Select Product A",
        ["All Products"] + product_options
    )

with filter_col2:
    max_lift = float(rules["lift"].max())
    min_lift = st.slider(
        "Minimum Lift",
        min_value=0.0,
        max_value=max(1.0, max_lift),
        value=1.0,
        step=0.5
    )

filtered_rules = rules.dropna(
    subset=["Product A", "Product B", "support", "confidence", "lift"]
).copy()

filtered_rules = filtered_rules[
    filtered_rules["lift"] >= min_lift
]

if selected_product != "All Products":
    filtered_rules = filtered_rules[
        filtered_rules["Product A"].astype(str) == selected_product
    ]

filtered_rules = filtered_rules.sort_values(
    "lift", ascending=False
)

st.write(f"**Number of matching rules:** {len(filtered_rules):,}")

display_columns = [
    "Product A", "Product B", "support", "confidence", "lift"
]

st.dataframe(
    filtered_rules[display_columns],
    use_container_width=True,
    hide_index=True,
    column_config={
        "Product A": st.column_config.TextColumn("Product A"),
        "Product B": st.column_config.TextColumn("Product B"),
        "support": st.column_config.NumberColumn(
            "Support", format="%.4f"
        ),
        "confidence": st.column_config.NumberColumn(
            "Confidence", format="%.2f%%",
            help="Displayed as a percentage."
        ),
        "lift": st.column_config.NumberColumn(
            "Lift", format="%.2f"
        )
    }
)

st.divider()

# --------------------------------------------------
# BUSINESS DECISION SUPPORT
# --------------------------------------------------
st.subheader("💡 Business Decision Support")

st.markdown(
    """
    **Inventory Planning**  
    Review frequently purchased products when prioritizing inventory
    monitoring and replenishment.

    **Product Bundling**  
    Consider products with strong association rules as possible
    combinations for bundle promotions.

    **Marketing Strategy**  
    Use observed purchasing patterns as supporting information
    when planning product promotions.

    **Evidence-Based Decisions**  
    Review support, confidence, and lift together before considering
    a product combination. A high lift value alone does not mean
    that a product combination is automatically suitable.
    """
)

st.info(
    "Interpretation note: Association rules identify products that "
    "appeared together in historical transactions. They show "
    "co-occurrence, not causation."
)

st.caption(
    "Dataset source: UCI Online Retail Dataset (2010–2011). "
    "The dataset represents historical transactions from a UK-based "
    "online retailer and should not be treated as a direct measure "
    "of current Philippine retail purchasing behavior."
)
