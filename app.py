import streamlit as st
import pandas as pd
import plotly.express as px

from database.db_connection import get_connection

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="APL Logistics | Delivery Analytics",
    page_icon="📦",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>

/* Main dashboard background */
.stApp {
    background-color: #0E1117;
}

/* Main headings */
h1, h2, h3, h4,
[data-testid="stHeading"] {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* General text */
p, label, span {
    color: #FFFFFF;
}

/* FIX KPI CARD VISIBILITY ONLY */

/* KPI card background */
[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
}

/* KPI labels */
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p,
[data-testid="stMetricLabel"] div {
    color: #526579 !important;
    -webkit-text-fill-color: #526579 !important;
}

/* KPI numerical values */
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    color: #16324F !important;
    -webkit-text-fill-color: #16324F !important;
    font-weight: 700 !important;
}

/* KPI delta text, if present */
[data-testid="stMetricDelta"] {
    color: #526579 !important;
}

/* Success message */
[data-testid="stAlert"] {
    background-color: #123C2D !important;
    border: 1px solid #287A55 !important;
}

[data-testid="stAlert"] p {
    color: #FFFFFF !important;
}


/* ==========================================
   COMPACT SIDEBAR FILTERS
========================================== */
/* ==========================================
   PREMIUM SIDEBAR FILTER DESIGN
========================================== */

/* Sidebar background */
[data-testid="stSidebar"] {
    background: #191D25 !important;
}

/* Sidebar heading */
[data-testid="stSidebar"] h1 {
    color: #FFFFFF !important;
    font-size: 1.4rem !important;
    font-weight: 700 !important;
    margin-bottom: 2rem !important;
    letter-spacing: 0.3px;
}

/* Popover filter buttons */
[data-testid="stSidebar"] [data-testid="stPopover"] > button {
    background: linear-gradient(
        135deg,
        #202B38,
        #263747
    ) !important;

    color: #E9F0F4 !important;
    border: 1px solid #3B5265 !important;
    border-radius: 12px !important;

    min-height: 55px !important;
    padding: 12px 16px !important;

    font-size: 0.95rem !important;
    font-weight: 600 !important;

    transition: all 0.2s ease-in-out !important;

    box-shadow: 0 3px 8px rgba(0,0,0,0.18) !important;
}

/* Hover effect */
[data-testid="stSidebar"] [data-testid="stPopover"] > button:hover {
    background: #285265 !important;
    border-color: #5A91A5 !important;
    transform: translateY(-1px);
}

/* Spacing between filter groups */
[data-testid="stSidebar"] [data-testid="stPopover"] {
    margin-bottom: 18px !important;
}

/* Popover content */
[data-testid="stPopoverBody"] {
    background-color: #202833 !important;
    border: 1px solid #3B5265 !important;
    border-radius: 12px !important;
    padding: 16px !important;
}

/* Checkbox labels */
[data-testid="stSidebar"] [data-testid="stPopoverBody"] label {
    color: #E9F0F4 !important;
    font-size: 0.88rem !important;
}

/* Checkbox accent */
[data-testid="stCheckbox"] {
    accent-color: #4D8499 !important;
}

/* Select All and Clear buttons */
[data-testid="stSidebar"] [data-testid="stPopoverBody"] button {
    background-color: #285265 !important;
    color: #FFFFFF !important;
    border: 1px solid #3B7185 !important;
    border-radius: 7px !important;
    font-size: 0.8rem !important;
}

/* Date information */
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    margin-top: 14px !important;
    padding: 12px !important;
    background-color: #202833 !important;
    border-left: 3px solid #4D8499 !important;
    border-radius: 5px !important;
    color: #B3CBDC !important;
    font-size: 0.78rem !important;
    line-height: 1.6 !important;
}

/* Dividers */
hr {
    border-color: #394150;
}

/* Plotly chart containers */
[data-testid="stPlotlyChart"] {
    background-color: #191D25;
    border-radius: 12px;
    padding: 10px;
}

</style>
""", unsafe_allow_html=True)
# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("APL Logistics")
st.subheader("Delivery Performance & Logistics Efficiency")
st.caption("Global Supply Chain Operations | Analytics Dashboard")

st.divider()

# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

@st.cache_data(ttl=600)
def load_data():

    engine = get_connection()

    query = "SELECT * FROM delivery_analysis"

    data = pd.read_sql(query, engine)

    return data


try:
    df = load_data()

    st.success("Database connected successfully.")

except Exception as e:
    st.error(f"Database connection failed: {e}")
    st.stop()

st.write(df.columns.tolist())
# --------------------------------------------------
# CUSTOM COMPACT SIDEBAR FILTERS
# --------------------------------------------------

# --------------------------------------------------
# IMPROVED SIDEBAR FILTER FUNCTION
# --------------------------------------------------

def update_filter_state(key, count, value):

    for i in range(count):
        st.session_state[f"{key}_option_{i}"] = value


def filter_popover(label, options, key):

    options = list(options)

    # Initialise checkbox states
    for i, option in enumerate(options):

        checkbox_key = f"{key}_option_{i}"

        if checkbox_key not in st.session_state:

            st.session_state[checkbox_key] = True

    # Calculate selected count
    selected_count = sum(
        st.session_state[f"{key}_option_{i}"]
        for i in range(len(options))
    )

    with st.sidebar.popover(
        f"{label} ({selected_count}/{len(options)})",
        use_container_width=True
    ):

        col1, col2 = st.columns(2)

        with col1:

            st.button(
                "Select All",
                key=f"{key}_all",
                use_container_width=True,
                on_click=update_filter_state,
                args=(key, len(options), True)
            )

        with col2:

            st.button(
                "Clear",
                key=f"{key}_clear",
                use_container_width=True,
                on_click=update_filter_state,
                args=(key, len(options), False)
            )

        st.divider()

        for i, option in enumerate(options):

            st.checkbox(
                str(option),
                key=f"{key}_option_{i}"
            )

    # Collect selected values
    selected = [
        option
        for i, option in enumerate(options)
        if st.session_state[f"{key}_option_{i}"]
    ]

    return selected
# --------------------------------------------------
# FILTER OPTIONS
# --------------------------------------------------

shipping_modes = filter_popover(
    "Shipping Mode",
    sorted(df["Shipping Mode"].dropna().unique()),
    "shipping"
)

markets = filter_popover(
    "Market",
    sorted(df["Market"].dropna().unique()),
    "market"
)

regions = filter_popover(
    "Order Region",
    sorted(df["Order Region"].dropna().unique()),
    "region"
)

segments = filter_popover(
    "Customer Segment",
    sorted(df["Customer Segment"].dropna().unique()),
    "segment"
)




# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered_df = df[
    df["Shipping Mode"].isin(shipping_modes)
    & df["Market"].isin(markets)
    & df["Order Region"].isin(regions)
    & df["Customer Segment"].isin(segments)
].copy()
# --------------------------------------------------
# STANDARDISED KPI CALCULATIONS
# --------------------------------------------------

total_shipments = len(filtered_df)

early = (
    filtered_df["Delivery Classification"] == "Early"
).sum()

on_time = (
    filtered_df["Delivery Classification"] == "On-Time"
).sum()

delayed = (
    filtered_df["Delivery Classification"] == "Delayed"
).sum()

on_time_rate = (
    on_time / total_shipments * 100
    if total_shipments else 0
)

delay_rate = (
    delayed / total_shipments * 100
    if total_shipments else 0
)

avg_gap = (
    filtered_df["Delivery Gap"].mean()
    if total_shipments else 0
)

delayed_df = filtered_df[
    filtered_df["Delivery Classification"] == "Delayed"
]

avg_delay = (
    delayed_df["Delivery Gap"].mean()
    if not delayed_df.empty else 0
)

# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

st.sidebar.divider()

st.sidebar.subheader("Data Validation")

missing_values = filtered_df.isnull().sum().sum()

duplicate_records = filtered_df.duplicated().sum()

classification_total = early + on_time + delayed

st.sidebar.metric(
    "Missing Values",
    f"{missing_values:,}"
)

st.sidebar.metric(
    "Duplicate Records",
    f"{duplicate_records:,}"
)

st.sidebar.metric(
    "Classification Check",
    "Passed" if classification_total == total_shipments else "Failed"
)


# --------------------------------------------------
# DELIVERY PERFORMANCE VALIDATION
# --------------------------------------------------

if total_shipments > 0:

    classification_check = (
        early + on_time + delayed == total_shipments
    )

    percentage_check = round(
        on_time_rate + delay_rate +
        (early / total_shipments * 100), 2
    )

    st.sidebar.caption(
        f"Classification Total: {classification_total:,}"
    )

    st.sidebar.caption(
        f"Percentage Total: {percentage_check:.2f}%"
    )

    if classification_check and percentage_check == 100:
        st.sidebar.success("Delivery metrics validated.")
    else:
        st.sidebar.warning("Check delivery classification data.")


# --------------------------------------------------
# KPI DISPLAY
# --------------------------------------------------
st.markdown("### Key Performance Indicators (KPIs)")
col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Shipments",
    f"{total_shipments:,}"
)

col2.metric(
    "On-Time Rate",
    f"{on_time_rate:.2f}%"
)

col3.metric(
    "Delay Rate",
    f"{delay_rate:.2f}%"
)
col4.metric(
    "Average Delivery Gap",
    f"{avg_gap:.2f} days"
)
col5.metric(
    "Average Delay",
    f"{avg_delay:.2f} days"
)

st.divider()
# ==================================================

# DASHBOARD NAVIGATION

# ==================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([

    "📊 Overview",

    "📦 Delivery Performance",

    "⚠️ Delay Risk Analysis",

    "🚚 Shipping Mode",

    "🌍 Regional & Market Analysis"

])

# ==================================================
# TAB 1: OVERVIEW
# ==================================================
with tab1:
    # --------------------------------------------------
    # DELIVERY CLASSIFICATION
    # --------------------------------------------------

    st.subheader("Delivery Classification")

    classification = (
        filtered_df["Delivery Classification"]
        .value_counts()
        .reset_index()
    )

    classification.columns = ["Classification", "Shipments"]

    fig1 = px.pie(
        classification,
        names="Classification",
        values="Shipments",
        hole=0.45,
        title="Shipment Distribution"
    )

    st.plotly_chart(fig1, use_container_width=True)

    # --------------------------------------------------
    # SHIPPING MODE DISTRIBUTION
    # --------------------------------------------------

    st.subheader("Shipping Mode Distribution")

    mode_data = (
        filtered_df["Shipping Mode"]
        .value_counts()
        .reset_index()
    )

    mode_data.columns = ["Shipping Mode", "Shipments"]

    fig2 = px.bar(
        mode_data,
        x="Shipping Mode",
        y="Shipments",
        title="Shipments by Shipping Mode",
        text_auto=True
    )

    st.plotly_chart(fig2, use_container_width=True)

    # --------------------------------------------------
    # DELIVERY GAP DISTRIBUTION
    # --------------------------------------------------

    st.subheader("Delivery Gap Distribution")

    fig3 = px.histogram(
        filtered_df,
        x="Delivery Gap",
        color="Delivery Classification",
        nbins=30,
        title="Actual vs Scheduled Shipping Gap"
    )

    st.plotly_chart(fig3, use_container_width=True)


# ==================================================
# TAB 2: DELIVERY PERFORMANCE
# ==================================================
with tab2:

    st.header("Delivery Performance Analysis")

    st.caption(
        "Detailed assessment of early, on-time and delayed shipments."
    )

    # ------------------------------------------
    # 1. DELIVERY CLASSIFICATION SUMMARY
    # ------------------------------------------

    performance = (
        filtered_df.groupby("Delivery Classification")
        .agg(
            Total_Shipments=("Delivery Gap", "count"),
            Average_Gap=("Delivery Gap", "mean")
        )
        .reset_index()
    )

    performance["Percentage"] = (
        performance["Total_Shipments"]
        / performance["Total_Shipments"].sum() * 100
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Early Shipments",
        f"{(filtered_df['Delivery Classification'] == 'Early').sum():,}"
    )

    col2.metric(
        "On-Time Shipments",
        f"{(filtered_df['Delivery Classification'] == 'On-Time').sum():,}"
    )

    col3.metric(
        "Delayed Shipments",
        f"{(filtered_df['Delivery Classification'] == 'Delayed').sum():,}"
    )

    st.divider()

    # ------------------------------------------
    # 2. DELIVERY CLASSIFICATION PERCENTAGE
    # ------------------------------------------

    st.subheader("Delivery Outcome Distribution")

    fig_performance = px.bar(
        performance,
        x="Delivery Classification",
        y="Percentage",
        text="Percentage",
        color="Delivery Classification",
        title="Percentage of Shipments by Delivery Outcome",
        template="plotly_dark"
    )

    fig_performance.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig_performance.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        yaxis_title="Shipments (%)"
    )

    st.plotly_chart(
        fig_performance,
        use_container_width=True
    )

    # ------------------------------------------
    # 3. AVERAGE DELIVERY GAP BY CLASSIFICATION
    # ------------------------------------------

    st.subheader("Average Delivery Gap by Outcome")

    fig_gap = px.bar(
        performance,
        x="Delivery Classification",
        y="Average_Gap",
        text="Average_Gap",
        title="Average Actual vs Scheduled Shipping Gap",
        template="plotly_dark"
    )

    fig_gap.update_traces(
        texttemplate="%{text:.2f} days",
        textposition="outside"
    )

    fig_gap.add_hline(
        y=0,
        line_dash="dash",
        line_color="white"
    )

    fig_gap.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        yaxis_title="Average Delivery Gap (Days)"
    )

    st.plotly_chart(
        fig_gap,
        use_container_width=True
    )

    # ------------------------------------------
    # 4. DELIVERY PERFORMANCE SUMMARY
    # ------------------------------------------

    st.subheader("Delivery Performance Summary")

    performance_display = performance.copy()

    performance_display.columns = [
        "Delivery Classification",
        "Total Shipments",
        "Average Delivery Gap (Days)",
        "Share of Shipments (%)"
    ]

    st.dataframe(
        performance_display.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Delivery Gap = Actual Shipping Days − Scheduled Shipping Days. "
        "Negative values indicate early delivery; zero indicates on-time "
        "delivery; positive values indicate delay."
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

# ==================================================
# MODULE 2: DELAY RISK ANALYSIS
# ==================================================

with tab3:
    st.divider()
    st.header("Delay Risk Analysis")

    st.caption(
        "Analysis of shipment risk indicators and actual delivery delays."
    )

    # --------------------------------------------------
    # 1. LATE DELIVERY RISK DISTRIBUTION
    # --------------------------------------------------

    st.subheader("Late Delivery Risk Distribution")

    risk_counts = (
        filtered_df["Late_delivery_risk"]
        .value_counts()
        .reset_index()
    )

    risk_counts.columns = ["Risk Status", "Shipments"]

    risk_counts["Risk Status"] = risk_counts["Risk Status"].map({
        1: "At Risk",
        0: "Not At Risk"
    })

    col1, col2 = st.columns(2)

    with col1:

        fig4 = px.pie(
            risk_counts,
            names="Risk Status",
            values="Shipments",
            hole=0.5,
            title="At-Risk vs Not-at-Risk Shipments",
            template="plotly_dark"
        )

        fig4.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="white"
        )

        st.plotly_chart(fig4, use_container_width=True)


    with col2:

        total_risk = len(filtered_df)

        at_risk = (
            filtered_df["Late_delivery_risk"] == 1
        ).sum()

        not_at_risk = (
            filtered_df["Late_delivery_risk"] == 0
        ).sum()

        risk_rate = (
            at_risk / total_risk * 100
            if total_risk else 0
        )

        st.metric("At-Risk Shipments", f"{at_risk:,}")

        st.metric("Risk Flag Rate", f"{risk_rate:.2f}%")

        st.metric("Not-at-Risk Shipments", f"{not_at_risk:,}")


    # --------------------------------------------------
    # 2. DELIVERY GAP HISTOGRAM
    # --------------------------------------------------

    st.subheader("Delivery Gap Distribution")

    fig5 = px.histogram(
        filtered_df,
        x="Delivery Gap",
        color="Delivery Classification",
        nbins=30,
        title="Distribution of Actual vs Scheduled Shipping Days",
        template="plotly_dark",
        labels={
            "Delivery Gap": "Delivery Gap (Days)",
            "count": "Number of Shipments"
        }
    )

    fig5.add_vline(
        x=0,
        line_dash="dash",
        line_color="white",
        annotation_text="On-Time Benchmark"
    )

    fig5.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white"
    )

    st.plotly_chart(fig5, use_container_width=True)


    # --------------------------------------------------
    # 3. RISK BY SHIPPING MODE
    # --------------------------------------------------

    st.subheader("Risk by Shipping Mode")

    risk_by_mode = (
        filtered_df.groupby("Shipping Mode")
        .agg(
            Total_Shipments=("Late_delivery_risk", "count"),
            At_Risk=("Late_delivery_risk", "sum")
        )
        .reset_index()
    )

    risk_by_mode["Risk Rate (%)"] = (
        risk_by_mode["At_Risk"]
        / risk_by_mode["Total_Shipments"] * 100
    )

    fig6 = px.bar(
        risk_by_mode,
        x="Shipping Mode",
        y="Risk Rate (%)",
        text="Risk Rate (%)",
        title="Late Delivery Risk Rate by Shipping Mode",
        template="plotly_dark"
    )

    fig6.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig6.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        yaxis_title="Risk Rate (%)"
    )

    st.plotly_chart(fig6, use_container_width=True)


    # --------------------------------------------------
    # 4. RISK VS ACTUAL DELIVERY CLASSIFICATION
    # --------------------------------------------------

    st.subheader("Risk Flag vs Actual Delivery Outcome")

    risk_comparison = pd.crosstab(
        filtered_df["Delivery Classification"],
        filtered_df["Late_delivery_risk"]
    )

    risk_comparison = risk_comparison.rename(
        columns={
            0: "Not At Risk",
            1: "At Risk"
        }
    )

    st.dataframe(
        risk_comparison,
        use_container_width=True
    )

    st.caption(
        "Note: Late_delivery_risk is a dataset risk indicator. "
        "It is not necessarily a confirmed SLA breach."
    )

# ==================================================
# MODULE 3: SHIPPING MODE COMPARISON
# ==================================================
with tab4:
    st.divider()

    st.header("Shipping Mode Comparison")

    st.caption(
        "Comparative analysis of delivery delays, shipment volume "
        "and late delivery risk across shipping modes."
    )

    # --------------------------------------------------
    # SHIPPING MODE AGGREGATION
    # --------------------------------------------------

    mode_analysis = (
        filtered_df.groupby("Shipping Mode")
        .agg(
            Total_Shipments=("Delivery Gap", "count"),
            Delayed_Shipments=("Delivery Classification",lambda x: (x == "Delayed").sum()),
            Average_Gap=("Delivery Gap", "mean"),
            Average_Delay=("Delivery Gap", lambda x: x[x > 0].mean()),
            At_Risk=("Late_delivery_risk", "sum")
        )
        .reset_index()
    )

    mode_analysis["Delay Rate (%)"] = (
        mode_analysis["Delayed_Shipments"]
        / mode_analysis["Total_Shipments"] * 100
    )

    mode_analysis["Risk Rate (%)"] = (
        mode_analysis["At_Risk"]
        / mode_analysis["Total_Shipments"] * 100
    )

    # --------------------------------------------------
    # 1. DELAY RATE BY SHIPPING MODE
    # --------------------------------------------------

    st.subheader("Delay Rate by Shipping Mode")

    fig7 = px.bar(
        mode_analysis.sort_values("Delay Rate (%)", ascending=False),
        x="Shipping Mode",
        y="Delay Rate (%)",
        text="Delay Rate (%)",
        title="Percentage of Delayed Shipments by Mode",
        template="plotly_dark"
    )

    fig7.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig7.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        yaxis_title="Delay Rate (%)"
    )

    st.plotly_chart(fig7, use_container_width=True)

    # --------------------------------------------------
    # 2. AVERAGE DELIVERY GAP
    # --------------------------------------------------

    st.subheader("Average Delivery Gap by Shipping Mode")

    fig8 = px.bar(
        mode_analysis.sort_values("Average_Gap", ascending=False),
        x="Shipping Mode",
        y="Average_Gap",
        text="Average_Gap",
        title="Average Actual vs Scheduled Shipping Gap",
        template="plotly_dark"
    )

    fig8.update_traces(
        texttemplate="%{text:.2f} days",
        textposition="outside"
    )

    fig8.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        yaxis_title="Average Delivery Gap (Days)"
    )

    fig8.add_hline(
        y=0,
        line_dash="dash",
        line_color="white"
    )

    st.plotly_chart(fig8, use_container_width=True)

    # --------------------------------------------------
    # 3. SHIPMENT VOLUME
    # --------------------------------------------------

    st.subheader("Shipment Volume by Shipping Mode")

    fig9 = px.pie(
        mode_analysis,
        names="Shipping Mode",
        values="Total_Shipments",
        hole=0.45,
        title="Distribution of Shipments",
        template="plotly_dark"
    )

    fig9.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white"
    )

    st.plotly_chart(fig9, use_container_width=True)

    # --------------------------------------------------
    # 4. RISK RATE VS ACTUAL DELAY RATE
    # --------------------------------------------------

    st.subheader("Risk Rate vs Actual Delay Rate")

    comparison_data = mode_analysis.melt(
        id_vars="Shipping Mode",
        value_vars=["Risk Rate (%)", "Delay Rate (%)"],
        var_name="Metric",
        value_name="Rate"
    )

    fig10 = px.bar(
        comparison_data,
        x="Shipping Mode",
        y="Rate",
        color="Metric",
        barmode="group",
        title="Comparison of Risk Flag Rate and Actual Delay Rate",
        template="plotly_dark",
        text_auto=".2f"
    )

    fig10.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        yaxis_title="Percentage (%)"
    )

    st.plotly_chart(fig10, use_container_width=True)

    # --------------------------------------------------
    # 5. SHIPPING MODE PERFORMANCE TABLE
    # --------------------------------------------------

    st.subheader("Shipping Mode Performance Summary")

    display_mode = mode_analysis[
        [
            "Shipping Mode",
            "Total_Shipments",
            "Delay Rate (%)",
            "Average_Gap",
            "Average_Delay",
            "Risk Rate (%)"
        ]
    ].copy()

    display_mode.columns = [
        "Shipping Mode",
        "Total Shipments",
        "Delay Rate (%)",
        "Average Delivery Gap (Days)",
        "Average Delay Among Delayed (Days)",
        "Risk Rate (%)"
    ]

    st.dataframe(
        display_mode.round(2),
        use_container_width=True,
        hide_index=True
    )

# ==================================================
# MODULE 4: REGIONAL & MARKET ANALYSIS
# ==================================================

with tab5:
    st.divider()   

    st.header("Regional & Market Analysis")

    st.caption(
        "Geographical comparison of shipment delays, "
        "delivery gaps and late delivery risk."
    )

    # --------------------------------------------------
    # 1. MARKET-WISE PERFORMANCE
    # --------------------------------------------------

    st.subheader("Market-wise Delivery Performance")

    market_analysis = (
        filtered_df.groupby("Market")
        .agg(
            Total_Shipments=("Delivery Gap", "count"),
            Delayed_Shipments=("Delivery Classification",lambda x: (x == "Delayed").sum()),
            Average_Gap=("Delivery Gap", "mean"),
            At_Risk=("Late_delivery_risk", "sum")
        )
        .reset_index()
    )

    market_analysis["Delay Rate (%)"] = (
        market_analysis["Delayed_Shipments"]
        / market_analysis["Total_Shipments"] * 100
    )

    market_analysis["Risk Rate (%)"] = (
        market_analysis["At_Risk"]
        / market_analysis["Total_Shipments"] * 100
    )

    col1, col2 = st.columns(2)

    with col1:

        fig11 = px.bar(
            market_analysis.sort_values("Delay Rate (%)", ascending=False),
            x="Market",
            y="Delay Rate (%)",
            text="Delay Rate (%)",
            title="Delay Rate by Market",
            template="plotly_dark"
        )

        fig11.update_traces(
            texttemplate="%{text:.2f}%",
            textposition="outside"
        )

        fig11.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="white"
        )

        st.plotly_chart(fig11, use_container_width=True)


    with col2:

        fig12 = px.bar(
            market_analysis.sort_values("Average_Gap", ascending=False),
            x="Market",
            y="Average_Gap",
            text="Average_Gap",
            title="Average Delivery Gap by Market",
            template="plotly_dark"
        )

        fig12.update_traces(
            texttemplate="%{text:.2f}",
            textposition="outside"
        )

        fig12.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="white"
        )

        st.plotly_chart(fig12, use_container_width=True)


    # --------------------------------------------------
    # 2. REGION-WISE DELAY ANALYSIS
    # --------------------------------------------------

    st.subheader("Region-wise Delay Performance")

    region_analysis = (
        filtered_df.groupby("Order Region")
        .agg(
            Total_Shipments=("Delivery Gap", "count"),
            Delayed_Shipments=("Delivery Classification",lambda x: (x == "Delayed").sum()),
            Average_Gap=("Delivery Gap", "mean"),
            At_Risk=("Late_delivery_risk", "sum")
        )
        .reset_index()
    )

    region_analysis["Delay Rate (%)"] = (
        region_analysis["Delayed_Shipments"]
        / region_analysis["Total_Shipments"] * 100
    )

    region_analysis["Risk Rate (%)"] = (
        region_analysis["At_Risk"]
        / region_analysis["Total_Shipments"] * 100
    )

    fig13 = px.bar(
        region_analysis.sort_values("Delay Rate (%)", ascending=True),
        x="Delay Rate (%)",
        y="Order Region",
        orientation="h",
        title="Regional Delay Rate Comparison",
        template="plotly_dark"
    )

    fig13.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        height=700
    )

    st.plotly_chart(fig13, use_container_width=True)


    # --------------------------------------------------
    # 3. MARKET PERFORMANCE TABLE
    # --------------------------------------------------

    st.subheader("Market Performance Summary")

    market_display = market_analysis[
        [
            "Market",
            "Total_Shipments",
            "Delay Rate (%)",
            "Average_Gap",
            "Risk Rate (%)"
        ]
    ].copy()

    market_display.columns = [
        "Market",
        "Total Shipments",
        "Delay Rate (%)",
        "Average Delivery Gap (Days)",
        "Risk Rate (%)"
    ]

    st.dataframe(
        market_display.round(2),
        use_container_width=True,
        hide_index=True
    )


    # --------------------------------------------------
    # 4. REGIONAL PERFORMANCE TABLE
    # --------------------------------------------------

    st.subheader("Regional Performance Summary")

    region_display = region_analysis[
        [
            "Order Region",
            "Total_Shipments",
            "Delay Rate (%)",
            "Average_Gap",
            "Risk Rate (%)"
        ]
    ].copy()

    region_display.columns = [
        "Order Region",
        "Total Shipments",
        "Delay Rate (%)",
        "Average Delivery Gap (Days)",
        "Risk Rate (%)"
    ]

    st.dataframe(
        region_display.round(2),
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# COUNTRY-LEVEL DELIVERY PERFORMANCE MAP
# ==========================================

    st.markdown("---")
    st.subheader("🌍 Country-Level Delivery Performance")

    country_analysis = (
        filtered_df.groupby("Order Country")
        .agg(
            Total_Shipments=("Delivery Gap", "count"),
            Delayed_Shipments=("Delivery Classification",lambda x: (x == "Delayed").sum()),
            Average_Gap=("Delivery Gap", "mean")
        )
        .reset_index()
    )

    country_analysis["Delay_Rate"] = (
        country_analysis["Delayed_Shipments"]
        / country_analysis["Total_Shipments"] * 100
    )

    country_analysis["Order Country"] = (
        country_analysis["Order Country"].str.strip()
    )

    fig_country = px.choropleth(
        country_analysis,
        locations="Order Country",
        locationmode="country names",
        color="Delay_Rate",
        hover_name="Order Country",
        hover_data={
            "Total_Shipments": True,
            "Delayed_Shipments": True,
            "Delay_Rate": ":.2f",
            "Average_Gap": ":.2f"
        },
        color_continuous_scale="Reds",
        scope="world",
        projection="natural earth",
        title="Shipment Delay Rate by Country (%)"
    )

    fig_country.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        height=600
    )

    st.plotly_chart(fig_country, use_container_width=True)

    st.caption(
        "Note: Countries are coloured according to their observed shipment delay rate. "
        "This is a country-level view, not a precise shipment-location heatmap."
    )

    st.divider()

    st.caption(
        "APL Logistics | Delivery Performance & Logistics Efficiency Analysis"
    )