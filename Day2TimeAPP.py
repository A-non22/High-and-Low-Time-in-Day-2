import pandas as pd
import streamlit as st
import plotly.express as px
import re

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(layout="wide")
st.markdown("<h1 style='text-align: center;'>High and Low Time in Day 2</h1>", unsafe_allow_html=True)

# -------------------------------------------------
# NORMALIZE TIME BUCKET FORMAT
# -------------------------------------------------
def normalize_bucket(val):
    """Normalize time bucket format to match time_order exactly."""
    if pd.isna(val):
        return val
    val = str(val).strip().replace(" ", "").replace("–", "-")
    parts = re.split("[-:]", val)
    if len(parts) == 4:
        parts = [p.zfill(2) if i in [0, 2] else p for i, p in enumerate(parts)]
        return f"{parts[0]}:{parts[1]}-{parts[2]}:{parts[3]}"
    return val

# -------------------------------------------------
# DATA LOADING
# -------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("CL_WDRR_From_Full_TimeCSV.csv")
    df.columns = df.columns.str.strip()
    for col in ["Day 2 High", "Day 2 Low"]:
        df[col] = df[col].apply(normalize_bucket)
    return df

df = load_data()

# -------------------------------------------------
# FIXED TIME BUCKET ORDER
# -------------------------------------------------
time_order = [
    "09:30-10:00", "10:00-10:30", "10:30-11:00", "11:00-11:30", "11:30-12:00",
    "12:00-12:30", "12:30-13:00", "13:00-13:30", "13:30-14:00", "14:00-14:30",
    "14:30-15:00", "15:00-15:30", "15:30-16:00", "16:00-16:30", "16:30-17:00",
    "18:00-18:30", "18:30-19:00", "19:00-19:30", "19:30-20:00", "20:00-20:30",
    "20:30-21:00", "21:00-21:30", "21:30-22:00", "22:00-22:30", "22:30-23:00",
    "23:00-23:30", "23:30-00:00", "00:00-00:30", "00:30-01:00", "01:00-01:30",
    "01:30-02:00", "02:00-02:30", "02:30-03:00", "03:00-03:30", "03:30-04:00",
    "04:00-04:30", "04:30-05:00", "05:00-05:30", "05:30-06:00", "06:00-06:30",
    "06:30-07:00", "07:00-07:30", "07:30-08:00", "08:00-08:30", "08:30-09:00",
    "09:00-09:30"
]

# -------------------------------------------------
# FILTERS - TWO COLUMNS
# -------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("🟢 Scenario 1 Filters")
    conf1 = st.selectbox("Confirmation", ["All"] + sorted(df["Confirmation"].dropna().unique()))
    conf_tf1 = st.selectbox("Confirmation True/False", ["All"] + sorted(df["Conf True/False"].dropna().unique()))
    model1 = st.selectbox("Model (Tuesday RDR-Wednesday ODR)", ["All"] + sorted(df["Model"].dropna().unique()))
    start_day1 = st.selectbox("Start Day", ["All"] + sorted(df["Start Day"].dropna().unique()))
    start_hl1 = st.selectbox("Starting Point High/Low", ["All"] + sorted(df["Start High/Low.1"].dropna().unique()))
    start_point1 = st.selectbox("Start point", ["All"] + sorted(df["Start point seq"].dropna().unique()))
    start_sess1 = st.selectbox("Starting Point Session", ["", "All"] + sorted(df["Start session"].dropna().unique()))
    zero_line1 = st.selectbox("Zero line with respect to WED-ODR", ["All"] + sorted(df["Zero line"].dropna().unique()))

with col2:
    st.subheader("🔵 Scenario 2 Filters")
    conf2 = st.selectbox("Confirmation", ["All"] + sorted(df["Confirmation"].dropna().unique()), key="conf2")
    conf_tf2 = st.selectbox("Confirmation True/False", ["All"] + sorted(df["Conf True/False"].dropna().unique()), key="conf_tf2")
    model2 = st.selectbox("Model (Tuesday RDR-Wednesday ODR)", ["All"] + sorted(df["Model"].dropna().unique()), key="model2")
    start_day2 = st.selectbox("Start Day", ["All"] + sorted(df["Start Day"].dropna().unique()), key="start_day2")
    start_hl2 = st.selectbox("Starting Point High/Low", ["All"] + sorted(df["Start High/Low.1"].dropna().unique()), key="start_hl2")
    start_point2 = st.selectbox("Start point", ["All"] + sorted(df["Start point seq"].dropna().unique()), key="start_point2")
    start_sess2 = st.selectbox("Starting Point Session", ["", "All"] + sorted(df["Start session"].dropna().unique()), key="start_sess2")
    zero_line2 = st.selectbox("Zero line with respect to WED-ODR", ["All"] + sorted(df["Zero line"].dropna().unique()), key="zero_line2")

# -------------------------------------------------
# APPLY MAIN FILTERS
# -------------------------------------------------
def apply_filters(data, filters):
    filtered = data.copy()
    for val, col in filters:
        if val not in ["", "All"]:
            filtered = filtered[filtered[col] == val]
    return filtered

filtered1 = apply_filters(df, [
    (conf1, "Confirmation"), (conf_tf1, "Conf True/False"), (model1, "Model"),
    (start_day1, "Start Day"), (start_hl1, "Start High/Low.1"), (start_point1, "Start point seq"),
    (start_sess1, "Start session"), (zero_line1, "Zero line")
])

filtered2 = apply_filters(df, [
    (conf2, "Confirmation"), (conf_tf2, "Conf True/False"), (model2, "Model"),
    (start_day2, "Start Day"), (start_hl2, "Start High/Low.1"), (start_point2, "Start point seq"),
    (start_sess2, "Start session"), (zero_line2, "Zero line")
])

# -------------------------------------------------
# -------------------------------------------------
# CROSS-FILTER HIGH & LOW TIME (SYNCED LIKE WEEKLY HIGH/LOW DAY)
# -------------------------------------------------
hl1_high = sorted(filtered1["Day 2 High"].dropna().unique())
hl1_low = sorted(filtered1["Day 2 Low"].dropna().unique())
hl2_high = sorted(filtered2["Day 2 High"].dropna().unique())
hl2_low = sorted(filtered2["Day 2 Low"].dropna().unique())

# -------------------------------------------------
# PLOT FUNCTION (removes 0% buckets)
# -------------------------------------------------
def plot_time_distribution(data, column, color, key_prefix):
    counts = data[column].value_counts()
    counts = counts[counts > 0]
    counts = counts.reindex([t for t in time_order if t in counts.index])
    percentages = (counts / counts.sum() * 100).round(1)

    fig = px.bar(
        x=percentages.index,
        y=percentages.values,
        labels={'x': 'Time Bucket', 'y': '%'},
        text=[f"{p}%" for p in percentages.values]
    )
    fig.update_traces(marker_color=color, textposition='outside')
    fig.update_layout(yaxis_range=[0, 20])
    st.plotly_chart(fig, use_container_width=True, key=key_prefix)

# -------------------------------------------------
# SCENARIO 1 - TWO CHARTS LINKED
# -------------------------------------------------
col_hd1, col_ld1 = st.columns(2)
with col_hd1:
    st.subheader("D2 High Time (30 min) - Scenario 1")
    s1_high_selected = st.multiselect(
        "Select High Time to include:",
        hl1_high,
        default=hl1_high,
        key="s1_high_multi"
    )

with col_ld1:
    st.subheader("D2 Low Time (30 min) - Scenario 1")
    s1_low_selected = st.multiselect(
        "Select Low Time to include:",
        hl1_low,
        default=hl1_low,
        key="s1_low_multi"
    )

# Shared filtered dataset for Scenario 1
hl_filtered1 = filtered1[
    filtered1["Day 2 High"].isin(s1_high_selected) &
    filtered1["Day 2 Low"].isin(s1_low_selected)
]

with col_hd1:
    plot_time_distribution(hl_filtered1, "Day 2 High", "#09AEB2", "s1_hd_plot")

with col_ld1:
    plot_time_distribution(hl_filtered1, "Day 2 Low", "#09AEB2", "s1_ld_plot")

# -------------------------------------------------
# SCENARIO 2 - TWO CHARTS LINKED
# -------------------------------------------------
col_hd2, col_ld2 = st.columns(2)
with col_hd2:
    st.subheader("D2 High Time (30 min) - Scenario 2")
    s2_high_selected = st.multiselect(
        "Select High Time to include:",
        hl2_high,
        default=hl2_high,
        key="s2_high_multi"
    )

with col_ld2:
    st.subheader("D2 Low Time (30 min) - Scenario 2")
    s2_low_selected = st.multiselect(
        "Select Low Time to include:",
        hl2_low,
        default=hl2_low,
        key="s2_low_multi"
    )

# Shared filtered dataset for Scenario 2
hl_filtered2 = filtered2[
    filtered2["Day 2 High"].isin(s2_high_selected) &
    filtered2["Day 2 Low"].isin(s2_low_selected)
]

with col_hd2:
    plot_time_distribution(hl_filtered2, "Day 2 High", "mediumslateblue", "s2_hd_plot")

with col_ld2:
    plot_time_distribution(hl_filtered2, "Day 2 Low", "mediumslateblue", "s2_ld_plot")
