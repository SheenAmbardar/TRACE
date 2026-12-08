
# ==============================================================
# TRACE | AI-POWERED ROOT-CAUSE INTELLIGENCE
# Complete Interactive Product-Style Streamlit Website
# ==============================================================

from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
import json

import pandas as pd
import networkx as nx
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ==============================================================
# 1. PAGE CONFIGURATION
# ==============================================================

st.set_page_config(
    page_title="TRACE | System Intelligence",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parent

DETECTIONS_FILE = ROOT / "data" / "detections.csv"
RANKING_FILE = ROOT / "reports" / "root_cause_ranking.csv"

GITHUB = "https://github.com/SheenAmbardar/TRACE"
LINKEDIN = "https://www.linkedin.com/in/sheenambardar"
EMAIL = "ambardarsheen8821@gmail.com"

REPO = "SheenAmbardar/TRACE"
GITHUB_API = f"https://api.github.com/repos/{REPO}"


# ==============================================================
# 2. CUSTOM THEME
# ==============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #21152F;
    --panel: #342344;
    --violet: #B58AFF;
    --green: #39D98A;
    --amber: #FFBE55;
    --coral: #FF6B75;
    --white: #F5EFFA;
    --muted: #C5B4D8;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 8% 10%, #49305E 0%, transparent 35%),
        radial-gradient(ellipse at 90% 30%, #244B3C 0%, transparent 30%),
        radial-gradient(ellipse at 50% 100%, #39234D 0%, transparent 45%),
        var(--bg);
    color: var(--white);
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    opacity: 0.17;
    background-image:
        radial-gradient(circle, #C49AFF 1px, transparent 1.7px),
        radial-gradient(circle, #39D98A 1px, transparent 1.7px);
    background-size: 85px 85px, 130px 130px;
    animation: particles 35s linear infinite;
}

@keyframes particles {
    from { background-position: 0 0, 30px 40px; }
    to { background-position: 300px 500px, -250px 350px; }
}

.main .block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 2rem;
    position: relative;
    z-index: 1;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #291B39, #191323);
    border-right: 1px solid #59416E;
}

[data-testid="stSidebar"] * {
    color: var(--white);
}

h1, h2, h3, h4 {
    color: var(--white) !important;
    font-weight: 700 !important;
}

p, label {
    color: var(--muted);
}

.trace-hero {
    position: relative;
    overflow: hidden;
    padding: 40px;
    border: 1px solid #795A91;
    border-radius: 22px;
    background:
        radial-gradient(circle at 85% 15%, #60417C 0%, transparent 38%),
        radial-gradient(circle at 75% 100%, #245A43 0%, transparent 40%),
        linear-gradient(120deg, #39254D, #211A31 75%);
    margin-bottom: 25px;
    box-shadow: 0 12px 45px rgba(0,0,0,0.25);
}

.trace-hero::after {
    content: "TRACE";
    position: absolute;
    right: 20px;
    bottom: -35px;
    font-size: 110px;
    font-weight: 800;
    color: rgba(181,138,255,0.08);
    pointer-events: none;
}

.eyebrow {
    color: var(--green);
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 3px;
}

.hero-title {
    color: white;
    font-size: clamp(34px, 5vw, 54px);
    font-weight: 800;
    letter-spacing: -2px;
    margin: 12px 0;
}

.hero-description {
    color: #D6C8E5;
    font-size: 15px;
    line-height: 1.9;
    max-width: 760px;
}

.hero-status {
    display: inline-block;
    padding: 8px 13px;
    border: 1px solid var(--green);
    border-radius: 30px;
    color: #8CF0B8;
    font-size: 10px;
    letter-spacing: 1px;
    margin-top: 16px;
}

.section-label {
    color: var(--violet);
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 5px;
}

.info-card {
    background: linear-gradient(140deg, #39294B, #2A2039);
    border: 1px solid #614A77;
    border-radius: 15px;
    padding: 21px;
    margin: 8px 0;
    transition: transform .25s ease, border-color .25s ease;
}

.info-card:hover {
    transform: translateY(-3px);
    border-color: var(--violet);
}

.metric-card {
    background: linear-gradient(145deg, #3A294B, #2A2039);
    border: 1px solid #604776;
    border-radius: 15px;
    padding: 19px;
    min-height: 115px;
    transition: transform .25s ease;
}

.metric-card:hover {
    transform: translateY(-4px);
}

.metric-label {
    color: #C8B4DB;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.metric-value {
    color: var(--green);
    font-size: 27px;
    font-weight: 800;
    margin-top: 9px;
}

.metric-note {
    color: #BBA8D0;
    font-size: 11px;
    margin-top: 5px;
}

.stButton button,
.stDownloadButton button,
.stLinkButton a {
    background: linear-gradient(120deg, #7651A0, #493568);
    color: white !important;
    border: 1px solid var(--violet);
    border-radius: 10px;
    transition: all .25s ease;
}

.stButton button:hover,
.stDownloadButton button:hover,
.stLinkButton a:hover {
    background: linear-gradient(120deg, #956CC1, #5B447F);
    transform: translateY(-2px);
}

.stLinkButton a {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 42px;
    text-decoration: none !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #59416E;
    border-radius: 12px;
}

a {
    color: #C5A0FF !important;
}

a:hover {
    color: var(--green) !important;
}

hr {
    border-color: #59416E;
}

</style>
""", unsafe_allow_html=True)


# ==============================================================
# 3. REUSABLE UI COMPONENTS
# ==============================================================

def hero(title, description, eyebrow="TRACE / SYSTEM INTELLIGENCE"):

    st.markdown(f"""
    <div class="trace-hero">
        <div class="eyebrow">{eyebrow}</div>
        <div class="hero-title">{title}</div>
        <div class="hero-description">{description}</div>
        <div class="hero-status">✦ AI-POWERED SYSTEM ANALYSIS</div>
    </div>
    """, unsafe_allow_html=True)


def heading(number, title, description=""):

    st.markdown(f"""
    <div class="section-label">TRACE / {number}</div>
    <h2>{title}</h2>
    <p>{description}</p>
    """, unsafe_allow_html=True)


def card(title, description, accent="violet"):

    colors = {
        "violet": "#B58AFF",
        "green": "#39D98A",
        "amber": "#FFBE55",
        "coral": "#FF6B75",
    }

    color = colors.get(accent, "#B58AFF")

    st.markdown(f"""
    <div class="info-card">
        <h3 style="color:{color};">{title}</h3>
        <p>{description}</p>
    </div>
    """, unsafe_allow_html=True)


def metric(label, value, note):

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


def chart_style(fig, height=400):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#F5EFFA"),
        height=height,
        margin=dict(l=25, r=25, t=55, b=25),
    )

    return fig


# ==============================================================
# 4. FOOTER
# ==============================================================

def footer():

    st.divider()

    st.markdown(
        "<h2 style='text-align:center; color:#B58AFF;'>"
        "TRACE 🔎</h2>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center; color:#C5B4D8;'>"
        "Root-Cause Intelligence for Distributed Systems"
        "</p>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center; color:#39D98A;"
        "font-weight:700; letter-spacing:2px;'>"
        "CONNECT WITH ME"
        "</p>",
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.link_button(
            "◈ GitHub",
            GITHUB,
            use_container_width=True
        )

    with col2:
        st.link_button(
            "in LinkedIn",
            LINKEDIN,
            use_container_width=True
        )

    with col3:
        st.link_button(
            "✉ Email",
            f"mailto:{EMAIL}",
            use_container_width=True
        )

    st.markdown(
        "<p style='text-align:center; color:#A995BB;"
        "font-size:11px; margin-top:20px;'>"
        "© 2026 TRACE Project | AI & Data Analytics"
        "<br>Research Prototype · Synthetic Telemetry"
        "</p>",
        unsafe_allow_html=True
    )


# ==============================================================
# 5. DATA LOADING
# ==============================================================

@st.cache_data
def load_data():

    detections = pd.read_csv(DETECTIONS_FILE)
    ranking = pd.read_csv(RANKING_FILE)

    detections["ml_anomaly"] = pd.to_numeric(
        detections["ml_anomaly"],
        errors="coerce"
    ).fillna(0)

    detections["minute"] = pd.to_numeric(
        detections["minute"],
        errors="coerce"
    )

    for column in [
        "latency_ms",
        "error_rate",
        "cpu_usage_pct",
    ]:
        detections[column] = pd.to_numeric(
            detections[column],
            errors="coerce"
        )

    ranking["root_cause_score"] = pd.to_numeric(
        ranking["root_cause_score"],
        errors="coerce"
    )

    return detections, ranking


# ==============================================================
# 6. GITHUB DOCUMENTATION FETCHER
# ==============================================================

@st.cache_data(ttl=300)
def github_files():

    url = f"{GITHUB_API}/git/trees/main?recursive=1"

    request = Request(
        url,
        headers={"User-Agent": "TRACE-Dashboard"}
    )

    with urlopen(request, timeout=15) as response:
        result = json.loads(response.read().decode("utf-8"))

    return [
        item["path"]
        for item in result.get("tree", [])
        if item.get("type") == "blob"
    ]


@st.cache_data(ttl=300)
def github_file_content(path):

    encoded = "/".join(
        quote(part, safe="")
        for part in path.split("/")
    )

    url = (
        f"https://raw.githubusercontent.com/"
        f"{REPO}/main/{encoded}"
    )

    request = Request(
        url,
        headers={"User-Agent": "TRACE-Dashboard"}
    )

    with urlopen(request, timeout=15) as response:
        return response.read().decode("utf-8")


# ==============================================================
# 7. SIDEBAR NAVIGATION
# ==============================================================

st.sidebar.markdown("""
<div style="padding:15px 0 22px;">
    <div style="
        font-size:29px;
        font-weight:800;
        color:#C49AFF;
        letter-spacing:2px;">
        TRACE 🔎
    </div>
    <div style="
        font-size:10px;
        letter-spacing:2px;
        color:#39D98A;">
        SYSTEM INTELLIGENCE
    </div>
    <div style="
        font-size:11px;
        color:#C5B4D8;
        margin-top:10px;">
        Investigate. Understand. Resolve.
    </div>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio(
    "EXPLORE TRACE",
    [
        "Home",
        "Platform",
        "Monitoring",
        "Anomaly Lab",
        "Root Cause",
        "Architecture",
        "Technology",
        "Documentation",
    ],
)

st.sidebar.divider()

st.sidebar.markdown("### Data Filters")


# ==============================================================
# 8. LOAD ANALYTICS DATA WHEN REQUIRED
# ==============================================================

data_pages = [
    "Platform",
    "Monitoring",
    "Anomaly Lab",
    "Root Cause",
    "Architecture",
]

detections = None
ranking = None
filtered = None

if page in data_pages:

    if not DETECTIONS_FILE.exists() or not RANKING_FILE.exists():

        st.error(
            "TRACE result files are missing. "
            "Run python src/pipeline.py first."
        )

        footer()
        st.stop()

    try:

        detections, ranking = load_data()

    except Exception as error:

        st.error(f"Unable to load TRACE results: {error}")

        footer()
        st.stop()

    required = {
        "service",
        "minute",
        "ml_anomaly",
        "latency_ms",
        "error_rate",
        "cpu_usage_pct",
    }

    missing = required - set(detections.columns)

    if missing:

        st.error(f"Missing columns: {sorted(missing)}")

        footer()
        st.stop()

    if "service" not in ranking.columns or "root_cause_score" not in ranking.columns:

        st.error(
            "The root-cause report does not contain the required "
            "service and root_cause_score columns."
        )

        footer()
        st.stop()

    services = sorted(
        detections["service"].dropna().unique().tolist()
    )

    selected = st.sidebar.multiselect(
        "Select services",
        services,
        default=services,
    )

    filtered = detections[
        detections["service"].isin(selected)
    ].copy()

    if filtered.empty:

        st.warning("Select at least one service.")

        footer()
        st.stop()

    total = len(filtered)
    anomalies = int(filtered["ml_anomaly"].sum())

    anomaly_rate = (
        100 * anomalies / total
        if total else 0
    )

    top_candidate = ranking.iloc[0]["service"]
    top_score = float(ranking.iloc[0]["root_cause_score"])


# ==============================================================
# 9. HOME PAGE
# ==============================================================

if page == "Home":

    hero(
        "Understand the system.<br>Find the possible cause.",
        "TRACE is an AI-powered root-cause intelligence prototype "
        "for distributed systems. It combines machine learning, "
        "telemetry analysis and service dependency intelligence "
        "to investigate unusual system behavior."
    )

    heading(
        "01",
        "Why TRACE?",
        "Modern applications rely on interconnected services. "
        "When one service behaves unusually, other dependent "
        "services may also be affected."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        card(
            "Complex Dependencies",
            "Multiple services communicate with each other. "
            "A problem in one component can influence downstream services.",
            "violet"
        )

    with c2:
        card(
            "Difficult Investigation",
            "Unusual latency, CPU usage and error rates can make "
            "it challenging to identify where an incident may have started.",
            "amber"
        )

    with c3:
        card(
            "Evidence-Based Analysis",
            "TRACE combines anomaly patterns, temporal evidence "
            "and service relationships to rank possible candidates.",
            "green"
        )

    st.divider()

    heading(
        "02",
        "What TRACE does",
        "A connected workflow from telemetry to investigation."
    )

    steps = [
        (
            "01",
            "Telemetry Analysis",
            "Examines service-level measurements such as latency, errors and CPU usage."
        ),
        (
            "02",
            "Feature Engineering",
            "Uses rolling statistics and z-scores to represent unusual behavior."
        ),
        (
            "03",
            "ML Anomaly Detection",
            "Uses Isolation Forest to identify records with unusual patterns."
        ),
        (
            "04",
            "Dependency Intelligence",
            "Examines the directed relationships between distributed services."
        ),
        (
            "05",
            "Root-Cause Ranking",
            "Combines evidence into a ranked list of candidate services."
        ),
    ]

    for number, title, description in steps:

        st.markdown(f"""
        <div class="info-card">
            <span style="color:#39D98A;font-weight:800;">
                {number}
            </span>
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    heading(
        "03",
        "Designed for investigation",
        "TRACE brings telemetry, machine learning and dependency "
        "information together."
    )

    a, b = st.columns(2)

    with a:
        card(
            "Detect unusual behavior",
            "Explore telemetry patterns and inspect records flagged "
            "by the anomaly detection model.",
            "green"
        )

    with b:
        card(
            "Investigate possible causes",
            "Compare candidate services using anomaly strength, "
            "volume, timing and dependency evidence.",
            "violet"
        )

    st.divider()

    heading(
        "04",
        "Explore the platform",
        "Choose a section from the navigation panel to investigate TRACE."
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Monitoring",
        "Machine Learning",
        "Root-Cause Intelligence",
        "Architecture",
    ])

    with tab1:
        st.write(
            "Explore latency, error rate and CPU utilization "
            "across the generated service telemetry."
        )

    with tab2:
        st.write(
            "Inspect unusual records detected by the Isolation Forest model."
        )

    with tab3:
        st.write(
            "Compare candidate services using the current heuristic ranking."
        )

    with tab4:
        st.write(
            "Understand the directed service dependency network."
        )

    st.markdown(f"[Visit the TRACE GitHub repository]({GITHUB})")


# ==============================================================
# 10. PLATFORM PAGE
# ==============================================================

elif page == "Platform":

    hero(
        "TRACE Platform",
        "Explore the generated telemetry, machine learning results "
        "and root-cause intelligence in one interactive workspace."
    )

    heading(
        "01",
        "System Overview",
        "The following figures are calculated from the selected services."
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric("Telemetry Records", f"{total:,}", "Selected records")

    with c2:
        metric("ML Anomalies", f"{anomalies:,}", "Detected records")

    with c3:
        metric("Anomaly Rate", f"{anomaly_rate:.1f}%", "Selected records")

    with c4:
        metric(
            "Top Candidate",
            str(top_candidate),
            f"Score: {top_score:.3f}"
        )

    st.divider()

    heading(
        "02",
        "Anomaly Distribution",
        "Compare the number of anomalous records across services."
    )

    summary = (
        filtered.groupby("service")["ml_anomaly"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        summary,
        x="service",
        y="ml_anomaly",
        color="service",
        title="Anomalies by service",
    )

    st.plotly_chart(
        chart_style(fig),
        use_container_width=True
    )

    heading(
        "03",
        "Root-Cause Candidate Ranking",
        "Compare the heuristic scores generated by TRACE."
    )

    fig = px.bar(
        ranking,
        x="service",
        y="root_cause_score",
        color="root_cause_score",
        color_continuous_scale=[
            "#493568",
            "#B58AFF",
            "#39D98A"
        ],
        title="Candidate heuristic scores",
    )

    st.plotly_chart(
        chart_style(fig),
        use_container_width=True
    )

    st.info(
        "Root-cause scores are heuristic ranking signals, "
        "not calibrated probabilities or proof of causality."
    )


# ==============================================================
# 11. MONITORING PAGE
# ==============================================================

elif page == "Monitoring":

    hero(
        "Service Monitoring",
        "Explore latency, error rate and CPU utilization "
        "across the generated distributed-service telemetry."
    )

    heading(
        "01",
        "Telemetry Explorer",
        "Select a metric and compare its behavior across services."
    )

    selected_metric = st.selectbox(
        "Choose a metric",
        [
            "latency_ms",
            "error_rate",
            "cpu_usage_pct"
        ],
    )

    time_data = filtered.pivot_table(
        index="minute",
        columns="service",
        values=selected_metric,
        aggfunc="mean",
    ).sort_index()

    fig = go.Figure()

    for service in time_data.columns:

        fig.add_trace(
            go.Scatter(
                x=time_data.index,
                y=time_data[service],
                mode="lines",
                name=service,
            )
        )

    fig.update_layout(
        title=f"{selected_metric} across time",
        xaxis_title="Minute",
        yaxis_title=selected_metric,
        hovermode="x unified",
    )

    st.plotly_chart(
        chart_style(fig, 450),
        use_container_width=True
    )

    heading(
        "02",
        "Service Performance",
        "Average telemetry measurements for each selected service."
    )

    performance = (
        filtered.groupby("service")[
            [
                "latency_ms",
                "error_rate",
                "cpu_usage_pct"
            ]
        ]
        .mean()
        .reset_index()
    )

    st.dataframe(
        performance,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "This is historical synthetic telemetry, "
        "not live production monitoring."
    )


# ==============================================================
# 12. ANOMALY LAB PAGE
# ==============================================================

elif page == "Anomaly Lab":

    hero(
        "Anomaly Detection Lab",
        "Investigate unusual service behavior identified by "
        "the Isolation Forest machine learning model."
    )

    anomaly_data = filtered[
        filtered["ml_anomaly"] == 1
    ].copy()

    heading(
        "01",
        "Detection Summary",
        "Review the records classified as anomalous."
    )

    c1, c2 = st.columns(2)

    with c1:
        metric(
            "Anomalous Records",
            f"{len(anomaly_data):,}",
            "Selected services"
        )

    with c2:
        metric(
            "Total Records",
            f"{len(filtered):,}",
            "Selected telemetry"
        )

    if not anomaly_data.empty:

        counts = (
            anomaly_data.groupby("service")
            .size()
            .reset_index(name="count")
        )

        fig = px.pie(
            counts,
            names="service",
            values="count",
            hole=0.55,
            title="Anomalies by service",
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

        heading(
            "02",
            "Anomaly Records",
            "Inspect the individual records flagged by the model."
        )

        st.dataframe(
            anomaly_data.sort_values(
                ["minute", "service"]
            ),
            use_container_width=True,
            hide_index=True,
        )

        csv = anomaly_data.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download anomaly report",
            csv,
            "trace_anomalies.csv",
            "text/csv",
        )

    else:

        st.info(
            "No anomalies were detected in the selected services."
        )

    st.divider()

    heading(
        "03",
        "Understanding the Model",
        "Isolation Forest identifies observations that are "
        "unusual relative to the data distribution."
    )

    card(
        "Isolation Forest",
        "An unsupervised anomaly detection algorithm. "
        "TRACE uses telemetry measurements and engineered "
        "z-score features to identify unusual records.",
        "violet"
    )

    st.caption(
        "An anomaly is an unusual observation, not automatically a failure."
    )


# ==============================================================
# 13. ROOT CAUSE PAGE
# ==============================================================

elif page == "Root Cause":

    hero(
        "Root-Cause Investigation",
        "Compare candidate services using anomaly evidence, "
        "temporal patterns and dependency relationships."
    )

    heading(
        "01",
        "Candidate Ranking",
        "Services are ranked using the scoring methodology implemented in TRACE."
    )

    fig = px.bar(
        ranking.sort_values("root_cause_score"),
        x="root_cause_score",
        y="service",
        orientation="h",
        color="root_cause_score",
        color_continuous_scale=[
            "#493568",
            "#B58AFF",
            "#39D98A"
        ],
    )

    st.plotly_chart(
        chart_style(fig),
        use_container_width=True
    )

    heading(
        "02",
        "Evidence Table",
        "Inspect the evidence fields available in the generated ranking report."
    )

    columns = [
        "rank",
        "service",
        "anomaly_count",
        "mean_anomaly_score",
        "first_anomaly_minute",
        "affected_anomalous_services",
        "strength_score",
        "volume_score",
        "temporal_score",
        "dependency_score",
        "root_cause_score",
        "evidence_label",
        "evidence_summary",
    ]

    available = [
        column for column in columns
        if column in ranking.columns
    ]

    st.dataframe(
        ranking[available],
        use_container_width=True,
        hide_index=True,
    )

    heading(
        "03",
        "Investigate a Candidate",
        "Select a service to inspect its available evidence."
    )

    candidate_name = st.selectbox(
        "Candidate service",
        ranking["service"].astype(str).tolist(),
    )

    candidate = ranking[
        ranking["service"].astype(str) == candidate_name
    ].iloc[0]

    metric(
        "Candidate Score",
        f"{float(candidate['root_cause_score']):.3f}",
        candidate_name
    )

    if "evidence_label" in ranking.columns:
        st.write(
            f"**Evidence label:** {candidate['evidence_label']}"
        )

    if "evidence_summary" in ranking.columns:
        st.info(str(candidate["evidence_summary"]))

    st.warning(
        "The score is heuristic. It does not prove that a service "
        "caused an incident."
    )


# ==============================================================
# 14. ARCHITECTURE PAGE
# ==============================================================

elif page == "Architecture":

    hero(
        "System Architecture",
        "Understand how TRACE connects telemetry analysis, "
        "machine learning, service dependencies and root-cause ranking."
    )

    heading(
        "01",
        "Service Dependency Network",
        "Explore the predefined directed service relationships."
    )

    graph = nx.DiGraph()

    graph.add_edges_from([
        ("api", "order"),
        ("order", "payment"),
        ("order", "inventory"),
    ])

    positions = {
        "api": (0, 1),
        "order": (1, 1),
        "payment": (2, 1.7),
        "inventory": (2, 0.3),
    }

    edge_x = []
    edge_y = []

    for source, target in graph.edges():

        x0, y0 = positions[source]
        x1, y1 = positions[target]

        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edges = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        line=dict(width=3, color="#B58AFF"),
        hoverinfo="none",
    )

    nodes = go.Scatter(
        x=[positions[n][0] for n in graph.nodes()],
        y=[positions[n][1] for n in graph.nodes()],
        mode="markers+text",
        text=list(graph.nodes()),
        textposition="bottom center",
        marker=dict(
            size=43,
            color=[
                "#39D98A",
                "#B58AFF",
                "#FFBE55",
                "#FF6B75"
            ],
            line=dict(width=2, color="#F5EFFA"),
        ),
        hovertemplate="%{text}<extra>Service node</extra>",
    )

    fig = go.Figure(data=[edges, nodes])

    fig.update_layout(
        showlegend=False,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        title="TRACE service dependency graph",
    )

    st.plotly_chart(
        chart_style(fig, 460),
        use_container_width=True
    )

    st.markdown("### Explore a service")

    selected_node = st.selectbox(
        "Select service",
        list(graph.nodes())
    )

    st.write(f"**Service:** `{selected_node}`")

    callers = list(graph.predecessors(selected_node))
    dependencies = list(graph.successors(selected_node))

    st.write(
        "**Services depending on this service:** "
        + (
            ", ".join(callers)
            if callers
            else "None in this graph"
        )
    )

    st.write(
        "**Direct dependencies:** "
        + (
            ", ".join(dependencies)
            if dependencies
            else "None"
        )
    )

    heading(
        "02",
        "TRACE Processing Workflow",
        "The stages used to produce the root-cause report."
    )

    workflow = [
        ("Telemetry", "Generated service measurements"),
        ("Feature Engineering", "Rolling statistics and z-scores"),
        ("ML Detection", "Isolation Forest anomaly predictions"),
        ("Dependency Analysis", "NetworkX service graph"),
        ("Root-Cause Ranking", "Evidence-based heuristic scoring"),
        ("Dashboard", "Interactive analysis and investigation"),
    ]

    for index, (name, description) in enumerate(workflow, 1):

        st.markdown(f"""
        <div class="info-card">
            <span style="color:#39D98A;font-weight:800;">
                STAGE {index}
            </span>
            <h3>{name}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)


# ==============================================================
# 15. TECHNOLOGY PAGE
# ==============================================================

elif page == "Technology":

    hero(
        "Technology & Methodology",
        "Explore the technologies, algorithms and engineering "
        "ideas used to build TRACE."
    )

    heading(
        "01",
        "Technology Stack",
        "Expand each technology to understand its role in the project."
    )

    technologies = [
        (
            "Python",
            "Core programming language used to implement the pipeline, "
            "data processing and dashboard.",
            "Core engineering"
        ),
        (
            "Pandas & NumPy",
            "Used for telemetry handling, feature engineering, "
            "rolling calculations and numerical operations.",
            "Data processing"
        ),
        (
            "Scikit-learn",
            "Provides the Isolation Forest anomaly detection model "
            "and its preprocessing pipeline.",
            "Machine learning"
        ),
        (
            "NetworkX",
            "Represents the distributed-service dependencies "
            "as a directed graph.",
            "Graph analysis"
        ),
        (
            "Plotly",
            "Creates interactive charts and the visual service "
            "dependency network.",
            "Visualization"
        ),
        (
            "Streamlit",
            "Powers the interactive TRACE web application.",
            "Application interface"
        ),
    ]

    for name, description, category in technologies:

        with st.expander(f"{name} · {category}"):

            st.write(description)

    st.divider()

    heading(
        "02",
        "Root-Cause Scoring Method",
        "TRACE combines four evidence dimensions."
    )

    st.markdown(r"""
    The current ranking implementation uses this weighted score:

    \[
    Score = 0.35S + 0.25V + 0.20T + 0.20D
    \]

    Where:

    - **S — Strength:** anomaly strength evidence.
    - **V — Volume:** anomaly volume evidence.
    - **T — Temporal:** timing of the first anomaly.
    - **D — Dependency:** dependency impact evidence.

    The resulting value is used to rank candidate services.
    It is not a probability of causation.
    """)

    heading(
        "03",
        "Research Scope",
        "The current prototype demonstrates a pipeline for "
        "investigating synthetic distributed-service telemetry."
    )

    card(
        "Current capability",
        "Synthetic telemetry analysis, feature engineering, "
        "Isolation Forest detection, predefined dependency analysis "
        "and heuristic candidate ranking.",
        "green"
    )

    card(
        "Future research directions",
        "Real telemetry integration, stronger evaluation, "
        "false-positive analysis, model comparison and "
        "more rigorous root-cause validation.",
        "amber"
    )


# ==============================================================
# 16. DOCUMENTATION PAGE
# ==============================================================

elif page == "Documentation":

    hero(
        "Project Documentation",
        "Explore the TRACE project, its repository, reports, "
        "implementation files and research limitations."
    )

    heading(
        "01",
        "Project Resources",
        "Open the original repository and inspect its project structure."
    )

    card(
        "TRACE GitHub Repository",
        "Access the original project files, README, source code, "
        "data, reports and tests.",
        "violet"
    )

    st.link_button(
        "Open TRACE GitHub Repository ↗",
        GITHUB,
        use_container_width=True
    )

    st.markdown("### Project structure")

    st.code("""
TRACE/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   ├── detections.csv
│   ├── features.csv
│   └── telemetry.csv
├── reports/
│   ├── model_validation.txt
│   └── root_cause_ranking.csv
├── src/
│   ├── anomaly_detector.py
│   ├── data_generator.py
│   ├── features.py
│   ├── pipeline.py
│   ├── root_cause.py
│   └── service_graph.py
└── tests/
    └── test_trace.py
""", language="text")

    st.divider()

    heading(
        "02",
        "Optional Source Code Viewer",
        "Source code is available here for technical inspection. "
        "It is not the main purpose of the TRACE website."
    )

    if st.button("Load GitHub source files"):

        st.session_state["show_source_viewer"] = True

    if st.session_state.get("show_source_viewer", False):

        try:

            files = github_files()

            selected_file = st.selectbox(
                "Choose a repository file",
                files,
            )

            content = github_file_content(selected_file)

            extension = Path(selected_file).suffix.lower()

            language = {
                ".py": "python",
                ".md": "markdown",
                ".json": "json",
                ".csv": "csv",
                ".txt": "text",
            }.get(extension, "text")

            st.code(
                content,
                language=language,
                line_numbers=True,
            )

            st.download_button(
                "Download selected file",
                content,
                file_name=Path(selected_file).name,
                mime="text/plain",
            )

        except Exception as error:

            st.error(
                "Unable to fetch repository files. "
                "Check your internet connection."
            )

            st.caption(str(error))

    st.divider()

    heading(
        "03",
        "Limitations & Responsible Interpretation",
        "Understand what the current prototype can and cannot establish."
    )

    st.markdown("""
    - The current demonstration uses synthetic telemetry.
    - The dependency graph is predefined.
    - The ranking algorithm uses heuristic evidence.
    - Anomaly detection does not establish a service failure.
    - A high candidate score does not prove causality.
    - The current dashboard does not ingest live production telemetry.

    TRACE is a research prototype and should not be treated as
    a validated production incident diagnosis system.
    """)

    st.markdown(
        f"[Open full project documentation on GitHub]({GITHUB})"
    )


# ==============================================================
# 17. GLOBAL FOOTER
# ==============================================================

footer()
