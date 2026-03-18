# streamlit_app.py — PRAGMA AI Professional Theme
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from datetime import datetime

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="PRAGMA AI",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Professional CSS ───────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=DM+Sans:wght@400;500;700&display=swap');

:root {
    --blue:       #1565c0;
    --blue-light: #1976d2;
    --blue-pale:  #e3f2fd;
    --teal:       #00838f;
    --teal-pale:  #e0f7fa;
    --red:        #c62828;
    --red-pale:   #ffebee;
    --amber:      #e65100;
    --amber-pale: #fff3e0;
    --green:      #2e7d32;
    --green-pale: #e8f5e9;
    --bg:         #f8fafd;
    --card:       #ffffff;
    --border:     #e0e8f0;
    --text:       #1a1a2e;
    --text-muted: #5a6478;
    --shadow:     0 2px 12px rgba(21,101,192,0.08);
    --shadow-md:  0 4px 24px rgba(21,101,192,0.12);
}

html, body, .stApp {
    background-color: var(--bg) !important;
    font-family: 'DM Sans', 'Inter', sans-serif !important;
    color: var(--text) !important;
}

#MainMenu, footer { visibility: hidden; }
.stDeployButton { display: none; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--card) !important;
    border-right: 1px solid var(--border) !important;
    box-shadow: 2px 0 12px rgba(21,101,192,0.06) !important;
}

/* ── Page titles ── */
h1 {
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 700 !important;
    font-size: 24px !important;
    color: var(--blue) !important;
    letter-spacing: -0.3px !important;
    padding-bottom: 10px !important;
    border-bottom: 2px solid var(--blue-pale) !important;
    margin-bottom: 20px !important;
}
h2, h3 {
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    color: var(--text) !important;
}

/* ── Metric cards ── */
div[data-testid="metric-container"] {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 20px !important;
    box-shadow: var(--shadow) !important;
    border-top: 3px solid var(--blue) !important;
    transition: box-shadow 0.2s, transform 0.2s !important;
}
div[data-testid="metric-container"]:hover {
    box-shadow: var(--shadow-md) !important;
    transform: translateY(-2px) !important;
}
div[data-testid="metric-container"] label {
    font-size: 12px !important;
    font-weight: 600 !important;
    color: var(--text-muted) !important;
    text-transform: uppercase !important;
    letter-spacing: 0.8px !important;
}
div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
    font-size: 32px !important;
    font-weight: 700 !important;
    color: var(--blue) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: var(--blue) !important;
    border: none !important;
    color: white !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    border-radius: 8px !important;
    padding: 10px 24px !important;
    transition: all 0.2s !important;
    box-shadow: 0 2px 8px rgba(21,101,192,0.25) !important;
}
.stButton > button:hover {
    background: var(--blue-light) !important;
    box-shadow: 0 4px 16px rgba(21,101,192,0.35) !important;
    transform: translateY(-1px) !important;
}
.stButton > button[kind="primary"] {
    background: var(--blue) !important;
}

/* ── Input fields ── */
.stTextInput input, .stNumberInput input {
    background: var(--card) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 14px !important;
    padding: 10px 14px !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stTextInput input:focus, .stNumberInput input:focus {
    border-color: var(--blue) !important;
    box-shadow: 0 0 0 3px rgba(21,101,192,0.1) !important;
    outline: none !important;
}

/* ── Sliders ── */
.stSlider div[data-baseweb="slider"] div[role="slider"] {
    background: var(--blue) !important;
    border-color: var(--blue) !important;
}

/* ── Dataframe ── */
.stDataFrame {
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    overflow: hidden !important;
    box-shadow: var(--shadow) !important;
}
.stDataFrame thead tr th {
    background: var(--blue-pale) !important;
    color: var(--blue) !important;
    font-weight: 600 !important;
    font-size: 12px !important;
    letter-spacing: 0.5px !important;
    text-transform: uppercase !important;
}

/* ── Alert boxes ── */
.stSuccess {
    background: var(--green-pale) !important;
    border-left: 4px solid var(--green) !important;
    border-radius: 8px !important;
    color: var(--green) !important;
}
.stError {
    background: var(--red-pale) !important;
    border-left: 4px solid var(--red) !important;
    border-radius: 8px !important;
    color: var(--red) !important;
}
.stWarning {
    background: var(--amber-pale) !important;
    border-left: 4px solid var(--amber) !important;
    border-radius: 8px !important;
    color: var(--amber) !important;
}
.stInfo {
    background: var(--blue-pale) !important;
    border-left: 4px solid var(--blue) !important;
    border-radius: 8px !important;
    color: var(--blue) !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 2px solid var(--border) !important;
    gap: 8px !important;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    color: var(--text-muted) !important;
    border-radius: 8px 8px 0 0 !important;
    padding: 10px 20px !important;
}
.stTabs [aria-selected="true"] {
    color: var(--blue) !important;
    background: var(--blue-pale) !important;
    border-bottom: 2px solid var(--blue) !important;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    color: var(--text-muted) !important;
}

/* ── Multiselect tags ── */
.stMultiSelect [data-baseweb="tag"] {
    background: var(--blue-pale) !important;
    color: var(--blue) !important;
    border: 1px solid rgba(21,101,192,0.2) !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
}

/* ── Chat messages ── */
.stChatMessage {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    box-shadow: var(--shadow) !important;
}

/* ── Download button ── */
.stDownloadButton > button {
    background: var(--teal) !important;
    border: none !important;
    color: white !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
.stDownloadButton > button:hover {
    background: #00697a !important;
    box-shadow: 0 4px 12px rgba(0,131,143,0.3) !important;
}

/* ── Progress bar ── */
.stProgress div[role="progressbar"] > div {
    background: linear-gradient(90deg, var(--blue), var(--teal)) !important;
    border-radius: 4px !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--blue); }

/* ── Radio buttons sidebar ── */
section[data-testid="stSidebar"] .stRadio label {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    color: var(--text-muted) !important;
    padding: 6px 8px !important;
    border-radius: 6px !important;
    transition: all 0.15s !important;
}
section[data-testid="stSidebar"] .stRadio label:hover {
    color: var(--blue) !important;
    background: var(--blue-pale) !important;
}

/* ── Spinner ── */
.stSpinner > div {
    border-top-color: var(--blue) !important;
}

/* ── HR divider ── */
hr {
    border-color: var(--border) !important;
    margin: 20px 0 !important;
}

/* ── Caption ── */
.stCaption {
    color: var(--text-muted) !important;
    font-size: 12px !important;
}
</style>
""", unsafe_allow_html=True)

# ── Session state ──────────────────────────────────────────────────────────────
if "ml_history"          not in st.session_state: st.session_state.ml_history = []
if "chat_history"        not in st.session_state: st.session_state.chat_history = []
if "chat_log"            not in st.session_state: st.session_state.chat_log = []
if "machine_history_log" not in st.session_state: st.session_state.machine_history_log = []
if "voice_history_log"   not in st.session_state: st.session_state.voice_history_log = []

# ── Sidebar ────────────────────────────────────────────────────────────────────
st.sidebar.markdown("""
<div style='padding:20px 4px 24px;'>
  <div style='display:flex;align-items:center;gap:10px;margin-bottom:6px;'>
    <div style='width:36px;height:36px;background:#1565c0;border-radius:8px;
    display:flex;align-items:center;justify-content:center;font-size:18px;'>⚙️</div>
    <div>
      <div style='font-family:"DM Sans",sans-serif;font-size:20px;font-weight:700;
      color:#1565c0;letter-spacing:-0.5px;'>PRAGMA AI</div>
      <div style='font-size:10px;color:#5a6478;font-weight:500;letter-spacing:1px;
      text-transform:uppercase;'>Predictive Maintenance</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio("Navigation", [
    "📊 Dashboard",
    "📅 Maintenance Schedule",
    "🤖 ML Prediction",
    "🧠 AI Query (LLM+RAG)",
    "🔍 Machine History",
    "🎤 Voice Assistant",
    "🚨 Alert & Priority",
])

st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style='padding:8px 4px;'>
  <div style='font-size:11px;color:#5a6478;font-weight:500;line-height:2;'>
    <div>🏆SRIJAN 2026</div>
    <div>🤖 GenAI Agent | Predictive Maintenance</div>
    <div style='color:#2e7d32;font-weight:600;'>● System Online</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Helpers ────────────────────────────────────────────────────────────────────
def api_get(endpoint):
    try:
        res = requests.get(f"{API_URL}{endpoint}", timeout=10)
        return res.json()
    except Exception as e:
        st.error(f"API Error: {e}")
        return None

def api_post(endpoint, data):
    try:
        res = requests.post(f"{API_URL}{endpoint}", json=data, timeout=60)
        return res.json()
    except Exception as e:
        st.error(f"API Error: {e}")
        return None

def now():
    return datetime.now().strftime("%d-%m-%Y %H:%M:%S")

def show_history_panel(title, history_list, clear_key):
    with st.expander(f"🕐 History — {title} ({len(history_list)} records)", expanded=False):
        if not history_list:
            st.info("No history yet.")
        else:
            if st.button("🗑️ Clear History", key=clear_key):
                history_list.clear()
                st.rerun()
            for i, item in enumerate(reversed(history_list)):
                st.markdown(f"**{i+1}. {item['time']}**")
                for k, v in item.items():
                    if k != "time":
                        st.markdown(f"&nbsp;&nbsp;&nbsp;• **{k}:** {v}")
                st.markdown("---")

def pro_chart_layout():
    return dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#1a1a2e", size=12),
        xaxis=dict(gridcolor="#e0e8f0", linecolor="#e0e8f0",
                   tickfont=dict(size=11, color="#5a6478")),
        yaxis=dict(gridcolor="#e0e8f0", linecolor="#e0e8f0",
                   tickfont=dict(size=11, color="#5a6478")),
        margin=dict(t=30, b=30, l=10, r=10),
    )

def stat_card(title, value, color="#1565c0", bg="#e3f2fd"):
    return f"""
    <div style='background:{bg};border-radius:12px;padding:20px 24px;
    border-left:4px solid {color};box-shadow:0 2px 8px rgba(0,0,0,0.06);'>
    <div style='font-size:11px;font-weight:600;color:#5a6478;
    text-transform:uppercase;letter-spacing:0.8px;margin-bottom:6px;'>{title}</div>
    <div style='font-size:30px;font-weight:700;color:{color};'>{value}</div>
    </div>"""

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1: DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
if page == "📊 Dashboard":
    st.markdown("# 🏭 AI Maintenance Dashboard")
    st.markdown("<p style='color:#5a6478;font-size:14px;margin-top:-12px;margin-bottom:20px;'>Real-time overview of your factory maintenance system</p>", unsafe_allow_html=True)

    stats = api_get("/stats")
    if stats:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("📋 Total Records",     stats.get("total_records", 0))
        c2.metric("❌ Total Failures",    stats.get("total_failures", 0))
        c3.metric("🔧 Machines Tracked",  stats.get("total_machines", 0))
        c4.metric("🛠️ Maintenance Events",stats.get("maintenance_events", 0))

    st.markdown("---")
    data = api_get("/maintenance")
    if data and data.get("data"):
        df = pd.DataFrame(data["data"])
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Machine Status Distribution")
            if "operating_status" in df.columns:
                counts = df["operating_status"].value_counts().reset_index()
                counts.columns = ["Status", "Count"]
                fig = px.pie(counts, values="Count", names="Status",
                    color_discrete_sequence=["#1565c0","#00838f","#2e7d32","#e65100","#c62828"])
                fig.update_layout(**pro_chart_layout(), height=300)
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("### Maintenance Type Breakdown")
            if "maintenance_type" in df.columns:
                tcounts = df["maintenance_type"].value_counts().reset_index()
                tcounts.columns = ["Type", "Count"]
                fig2 = px.bar(tcounts, x="Type", y="Count",
                    color="Count",
                    color_continuous_scale=["#bbdefb","#1565c0"])
                fig2.update_layout(**pro_chart_layout(), height=300)
                st.plotly_chart(fig2, use_container_width=True)

        st.markdown("### Recent Records")
        st.dataframe(df.head(20), use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2: MAINTENANCE SCHEDULE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📅 Maintenance Schedule":
    st.markdown("# 📅 Maintenance Schedule")
    st.markdown("<p style='color:#5a6478;font-size:14px;margin-top:-12px;margin-bottom:20px;'>View and filter upcoming maintenance events across all factories</p>", unsafe_allow_html=True)

    data = api_get("/maintenance")
    if data and data.get("data"):
        df = pd.DataFrame(data["data"])
        col1, col2, col3 = st.columns(3)
        with col1:
            status_filter = st.multiselect("Filter by Status",
                options=df["operating_status"].unique().tolist(),
                default=df["operating_status"].unique().tolist())
        with col2:
            factory_filter = st.multiselect("Filter by Factory",
                options=df["factory_id"].unique().tolist(),
                default=df["factory_id"].unique().tolist())
        with col3:
            type_opts = df["maintenance_type"].dropna().unique().tolist()
            type_filter = st.multiselect("Filter by Maintenance Type",
                options=type_opts, default=type_opts)

        filtered = df[
            df["operating_status"].isin(status_filter) &
            df["factory_id"].isin(factory_filter) &
            df["maintenance_type"].isin(type_filter)
        ]
        st.markdown(f"<p style='color:#1565c0;font-weight:600;font-size:13px;'>Showing {len(filtered)} records</p>", unsafe_allow_html=True)
        st.dataframe(
            filtered[["machine_id","factory_id","operating_status",
                       "maintenance_type","scheduled_maintenance_date",
                       "maintenance_description"]],
            use_container_width=True)
        csv = filtered.to_csv(index=False)
        st.download_button("⬇️ Download as CSV", csv, "maintenance_schedule.csv", "text/csv")
    else:
        st.warning("No data available. Check API connection.")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3: ML PREDICTION
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🤖 ML Prediction":
    st.markdown("# 🤖 ML Failure Prediction")
    st.markdown("<p style='color:#5a6478;font-size:14px;margin-top:-12px;margin-bottom:20px;'>Enter live sensor data to predict machine failure probability</p>", unsafe_allow_html=True)

    show_history_panel("ML Predictions", st.session_state.ml_history, "clear_ml")
    st.markdown("---")

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("### Enter Sensor Values")
        temperature   = st.slider("🌡️ Temperature (°C)", 0.0, 120.0, 72.0, 0.5)
        vibration     = st.slider("📳 Vibration Level",  0.0, 3.0, 0.5, 0.01)
        pressure      = st.slider("💨 Pressure (PSI)",   0.0, 200.0, 35.0, 0.5)
        runtime_hours = st.number_input("⏱️ Runtime Hours",    0.0, 10000.0, 80.0)
        downtime_min  = st.number_input("⏸️ Downtime Minutes", 0.0, 2000.0, 100.0)
        predict_btn   = st.button("🔮 Run Prediction", type="primary", use_container_width=True)

    with col2:
        st.markdown("### Prediction Result")
        if predict_btn:
            with st.spinner("Analyzing sensor data..."):
                result = api_post("/predict", {
                    "temperature": temperature, "vibration": vibration,
                    "pressure": pressure, "runtime_hours": runtime_hours,
                    "downtime_minutes": downtime_min,
                })
            if result:
                if result["prediction"] == 1:
                    st.error(f"⚠️ {result['status']}")
                else:
                    st.success(f"✅ {result['status']}")

                gauge_color = "#c62828" if result["prediction"] == 1 else "#2e7d32"
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=result["confidence"],
                    title={"text": "Confidence %",
                           "font": {"family": "DM Sans", "color": "#5a6478", "size": 13}},
                    number={"font": {"family": "DM Sans", "color": gauge_color, "size": 38},
                            "suffix": "%"},
                    gauge={
                        "axis": {"range": [0, 100],
                                 "tickfont": {"family": "DM Sans", "size": 11}},
                        "bar": {"color": gauge_color, "thickness": 0.25},
                        "bgcolor": "white",
                        "bordercolor": "#e0e8f0",
                        "borderwidth": 1,
                        "steps": [
                            {"range": [0, 40],  "color": "#e8f5e9"},
                            {"range": [40, 70], "color": "#fff3e0"},
                            {"range": [70, 100],"color": "#ffebee"},
                        ],
                    }
                ))
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    font={"color": "#1a1a2e"},
                    height=260, margin=dict(t=30, b=10, l=20, r=20))
                st.plotly_chart(fig, use_container_width=True)

                st.markdown("### 🔍 Health Analysis")
                for note in result.get("health_analysis", []):
                    st.write(f"• {note}")
                st.markdown("### 📋 Recommendations")
                for rec in result.get("recommendations", []):
                    st.info(f"💡 {rec}")

                st.session_state.ml_history.append({
                    "time": now(), "Status": result["status"],
                    "Confidence": f"{result['confidence']}%",
                    "Temp": f"{temperature}°C",
                    "Vibration": vibration,
                    "Pressure": f"{pressure} PSI",
                })
        else:
            st.info("Adjust the sliders and click Run Prediction.")
            col_a, col_b = st.columns(2)
            with col_a:
                if os.path.exists("static/temp_failure.png"):
                    st.image("static/temp_failure.png", caption="Temperature vs Failure")
            with col_b:
                if os.path.exists("static/vibration_failure.png"):
                    st.image("static/vibration_failure.png", caption="Vibration vs Failure")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4: AI QUERY
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🧠 AI Query (LLM+RAG)":
    st.markdown("# 🧠 AI Maintenance Assistant")
    st.markdown("<p style='color:#5a6478;font-size:14px;margin-top:-12px;margin-bottom:20px;'>Ask any maintenance question — powered by <b>Groq LLaMA 3 + RAG</b> — Hindi & English supported</p>", unsafe_allow_html=True)

    show_history_panel("AI Queries", st.session_state.chat_log, "clear_chat_log")
    st.markdown("---")

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    user_q = st.chat_input("Ask about machine failures, maintenance procedures...")
    if user_q:
        st.session_state.chat_history.append({"role": "user", "content": user_q})
        with st.chat_message("user"):
            st.write(user_q)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = api_post("/query", {"question": user_q})
            if result:
                answer = result.get("answer", "Sorry, could not generate a response.")
                st.write(answer)
                st.session_state.chat_history.append(
                    {"role": "assistant", "content": answer})
                st.session_state.chat_log.append({
                    "time": now(), "Query": user_q,
                    "Answer": answer[:100] + "..." if len(answer) > 100 else answer,
                })

    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5: MACHINE HISTORY
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔍 Machine History":
    st.markdown("# 🔍 Machine History Lookup")
    st.markdown("<p style='color:#5a6478;font-size:14px;margin-top:-12px;margin-bottom:20px;'>Look up the last 10 records for any specific machine</p>", unsafe_allow_html=True)

    show_history_panel("Machine Lookups", st.session_state.machine_history_log, "clear_machine_log")
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        machine_id = st.text_input("Machine ID (e.g. MCH-101)", "MCH-101")
    with col2:
        factory_id = st.text_input("Factory ID (e.g. FCT-01)", "FCT-01")

    if st.button("🔎 Fetch History", type="primary"):
        with st.spinner("Fetching records..."):
            result = api_post("/machine-history", {
                "machine_id": machine_id, "factory_id": factory_id,
            })
        if result and result.get("data"):
            df = pd.DataFrame(result["data"])
            st.success(f"Found {len(df)} records for {machine_id}")

            if "temperature_celsius" in df.columns:
                st.markdown("### Sensor Trends")
                fig = px.line(df,
                    y=["temperature_celsius","vibration_level","pressure_psi"],
                    color_discrete_sequence=["#1565c0","#e65100","#c62828"],
                    labels={"value": "Reading", "variable": "Sensor"})
                fig.update_layout(**pro_chart_layout(), height=300)
                st.plotly_chart(fig, use_container_width=True)

            st.dataframe(df, use_container_width=True)

            latest = result["data"][0]
            st.session_state.machine_history_log.append({
                "time": now(), "Machine ID": machine_id,
                "Factory ID": factory_id,
                "Status": latest.get("operating_status","N/A"),
                "Records Found": len(df),
            })
        else:
            msg = result.get("message","No records found.") if result else "No records found."
            st.warning(msg)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6: VOICE ASSISTANT
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🎤 Voice Assistant":
    show_history_panel("Voice Commands", st.session_state.voice_history_log, "clear_voice_log")
    st.markdown("---")
    from voice_assistant_page import render_voice_assistant
    render_voice_assistant()

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 7: ALERT & PRIORITY
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🚨 Alert & Priority":
    st.markdown("# 🚨 Alert & Priority System")
    st.markdown("<p style='color:#5a6478;font-size:14px;margin-top:-12px;margin-bottom:20px;'>Proactive monitoring — detect failures <b>before</b> they happen</p>", unsafe_allow_html=True)
    from alert_priority_page import render_alert_priority
    render_alert_priority()