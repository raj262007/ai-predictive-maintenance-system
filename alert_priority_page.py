# alert_priority_page.py
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

API_URL = "http://localhost:8000"

def api_get(endpoint):
    try:
        res = requests.get(f"{API_URL}{endpoint}", timeout=30)
        return res.json()
    except Exception as e:
        st.error(f"API Error: {e}")
        return None

def render_alert_priority():

    tab1, tab2 = st.tabs(["🚨 Auto Alert Scan", "📊 Maintenance Priority Score"])

    # ══════════════════════════════════════════════════════════════
    # TAB 1 — AUTO ALERT SCAN
    # ══════════════════════════════════════════════════════════════
    with tab1:
        st.markdown("### 🚨 Auto Alert Scan")
        st.markdown("Scan all machines at once — instantly see which ones are at risk of failure.")

        col1, col2 = st.columns([1, 3])
        with col1:
            scan_btn = st.button("🔍 Run Auto Scan", type="primary", use_container_width=True)
        with col2:
            st.info("💡 Click 'Run Auto Scan' to check every machine's latest sensor data against the ML model.")

        if scan_btn:
            with st.spinner("Scanning all machines... please wait"):
                data = api_get("/auto-scan")

            if data:
                summary = data["summary"]
                machines = data["machines"]

                # Summary metrics
                st.markdown("---")
                st.markdown("#### Scan Results Summary")
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Total Machines", summary["total"])
                c2.metric("🔴 High Risk", summary["high"],
                    delta=f"{summary['high']} need attention" if summary["high"] > 0 else "All clear",
                    delta_color="inverse")
                c3.metric("🟡 Medium Risk", summary["medium"])
                c4.metric("🟢 Low Risk", summary["low"])

                # Risk distribution pie chart
                st.markdown("---")
                col_chart, col_list = st.columns([1, 2])

                with col_chart:
                    st.markdown("#### Risk Distribution")
                    fig = go.Figure(go.Pie(
                        labels=["High Risk", "Medium Risk", "Low Risk"],
                        values=[summary["high"], summary["medium"], summary["low"]],
                        marker_colors=["#e53935", "#fb8c00", "#43a047"],
                        hole=0.4,
                    ))
                    fig.update_layout(height=280, margin=dict(t=10, b=10, l=10, r=10),
                        showlegend=True)
                    st.plotly_chart(fig, use_container_width=True)

                with col_list:
                    st.markdown("#### High Risk Machines — Immediate Action Required")
                    high_risk = [m for m in machines if m["risk_level"] == "HIGH"]
                    if high_risk:
                        for m in high_risk:
                            with st.container():
                                st.markdown(f"""
                                <div style='background:#ffebee;border-left:4px solid #e53935;
                                padding:10px 14px;border-radius:6px;margin-bottom:8px;'>
                                <b style='color:#b71c1c;font-size:14px;'>
                                {m['machine_id']} — {m['factory_id']}</b><br>
                                <span style='color:#c62828;font-size:12px;'>
                                Failure Probability: {m['failure_prob']}% &nbsp;|&nbsp;
                                Status: {m['status'].upper()} &nbsp;|&nbsp;
                                Temp: {m['temperature']}°C &nbsp;|&nbsp;
                                Vibration: {m['vibration']}
                                </span>
                                </div>""", unsafe_allow_html=True)
                    else:
                        st.success("✅ No high risk machines found!")

                # Full results table
                st.markdown("---")
                st.markdown("#### All Machines — Full Scan Results")

                # Filter by risk
                risk_filter = st.multiselect(
                    "Filter by Risk Level",
                    ["HIGH", "MEDIUM", "LOW"],
                    default=["HIGH", "MEDIUM", "LOW"],
                    key="scan_filter"
                )

                filtered = [m for m in machines if m["risk_level"] in risk_filter]
                df = pd.DataFrame(filtered)

                if not df.empty:
                    # Color-code the risk level column
                    def color_risk(val):
                        if val == "HIGH":
                            return "background-color: #ffcdd2; color: #b71c1c; font-weight: bold"
                        elif val == "MEDIUM":
                            return "background-color: #fff3e0; color: #e65100; font-weight: bold"
                        else:
                            return "background-color: #e8f5e9; color: #1b5e20; font-weight: bold"

                    display_cols = ["machine_id", "factory_id", "risk_level",
                                    "failure_prob", "status", "temperature",
                                    "vibration", "pressure", "runtime_hours"]

                    styled = df[display_cols].rename(columns={
                        "machine_id": "Machine",
                        "factory_id": "Factory",
                        "risk_level": "Risk Level",
                        "failure_prob": "Failure %",
                        "status": "Status",
                        "temperature": "Temp (°C)",
                        "vibration": "Vibration",
                        "pressure": "Pressure (PSI)",
                        "runtime_hours": "Runtime (hrs)",
                    }).style.applymap(color_risk, subset=["Risk Level"])

                    st.dataframe(styled, use_container_width=True, hide_index=True)

                    # Download
                    csv = df.to_csv(index=False)
                    st.download_button("⬇️ Download Scan Report", csv,
                        f"auto_scan_{datetime.now().strftime('%Y%m%d_%H%M')}.csv", "text/csv")

                # Save to history
                if "ml_history" not in st.session_state:
                    st.session_state.ml_history = []
                st.session_state.ml_history.append({
                    "time": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
                    "Type": "Auto Scan",
                    "Status": f"High:{summary['high']} Medium:{summary['medium']} Low:{summary['low']}",
                    "Confidence": f"{summary['total']} machines scanned",
                })

        else:
            # Empty state
            st.markdown("---")
            st.markdown("""
            <div style='text-align:center;padding:40px;color:var(--color-text-secondary);'>
            <div style='font-size:48px;margin-bottom:16px;'>🔍</div>
            <div style='font-size:16px;font-weight:500;'>Ready to scan</div>
            <div style='font-size:13px;margin-top:8px;'>
            Click "Run Auto Scan" to instantly check all machines</div>
            </div>""", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════
    # TAB 2 — MAINTENANCE PRIORITY SCORE
    # ══════════════════════════════════════════════════════════════
    with tab2:
        st.markdown("### 📊 Maintenance Priority Score")
        st.markdown("Every machine gets a score from 0-100. Higher score = needs maintenance sooner.")

        # Score formula explanation
        with st.expander("ℹ️ How is the Priority Score calculated?", expanded=False):
            st.markdown("""
            **Priority Score Formula:**
            ```
            Priority Score =
              (ML Failure Probability × 50%) +
              (Sensor Danger Level    × 20%) +
              (Days Since Maintenance × 30%)
            ```
            - **ML Failure Probability** — Random Forest model prediction (0-100%)
            - **Sensor Danger Level** — Based on temperature, vibration, pressure thresholds
            - **Days Since Maintenance** — More days without maintenance = higher score

            **Score Labels:**
            - 🔴 CRITICAL (70-100) — Immediate maintenance required
            - 🟠 HIGH (50-69) — Schedule within 48 hours
            - 🟡 MEDIUM (30-49) — Plan this week
            - 🟢 LOW (0-29) — Continue monitoring
            """)

        load_btn = st.button("📊 Load Priority Scores", type="primary", use_container_width=False)

        if load_btn:
            with st.spinner("Calculating priority scores for all machines..."):
                data = api_get("/priority-scores")

            if data:
                summary = data["summary"]
                machines = data["machines"]

                # Summary cards
                st.markdown("---")
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Total Machines", summary["total"])
                c2.metric("🔴 Critical", summary["critical"],
                    delta="Immediate action" if summary["critical"] > 0 else None,
                    delta_color="inverse")
                c3.metric("🟠 High", summary["high"])
                c4.metric("🟡 Medium + 🟢 Low",
                    summary["medium"] + summary["low"])

                st.markdown("---")

                # Top 5 critical machines — visual cards
                critical_machines = [m for m in machines
                    if m["priority_label"] in ["CRITICAL", "HIGH"]][:5]

                if critical_machines:
                    st.markdown("#### Top Machines Needing Immediate Attention")
                    for m in critical_machines:
                        score = m["priority_score"]
                        label = m["priority_label"]
                        color = "#b71c1c" if label == "CRITICAL" else "#e65100"
                        bg    = "#ffebee" if label == "CRITICAL" else "#fff3e0"
                        border= "#e53935" if label == "CRITICAL" else "#fb8c00"

                        # Score bar
                        bar_pct = int(score)
                        st.markdown(f"""
                        <div style='background:{bg};border-left:4px solid {border};
                        padding:12px 16px;border-radius:8px;margin-bottom:10px;'>
                        <div style='display:flex;justify-content:space-between;align-items:center;'>
                            <div>
                                <b style='color:{color};font-size:14px;'>
                                {m['machine_id']} — {m['factory_id']}</b>
                                <span style='background:{border};color:white;font-size:10px;
                                padding:2px 8px;border-radius:99px;margin-left:8px;'>
                                {label}</span>
                            </div>
                            <b style='color:{color};font-size:20px;'>{score}/100</b>
                        </div>
                        <div style='background:#e0e0e0;border-radius:4px;height:6px;
                        margin:8px 0 6px;'>
                            <div style='background:{border};width:{bar_pct}%;
                            height:6px;border-radius:4px;'></div>
                        </div>
                        <div style='font-size:12px;color:{color};'>
                        Failure: {m['failure_probability']}% &nbsp;|&nbsp;
                        Temp: {m['temperature']}°C &nbsp;|&nbsp;
                        Vibration: {m['vibration']} &nbsp;|&nbsp;
                        Runtime: {m['runtime_hours']} hrs &nbsp;|&nbsp;
                        Days since maintenance: {m['days_since_maintenance']}
                        </div>
                        <div style='font-size:12px;color:#555;margin-top:4px;'>
                        Action: {m['action']}
                        </div>
                        </div>""", unsafe_allow_html=True)

                # Bar chart — all machines
                st.markdown("---")
                st.markdown("#### All Machines — Priority Score Chart")

                df = pd.DataFrame(machines)
                color_map = {
                    "CRITICAL": "#e53935",
                    "HIGH":     "#fb8c00",
                    "MEDIUM":   "#fdd835",
                    "LOW":      "#43a047",
                }
                df["color"] = df["priority_label"].map(color_map)

                # Show top 20 only for readability
                df_chart = df.head(20)
                fig = px.bar(
                    df_chart,
                    x="machine_id",
                    y="priority_score",
                    color="priority_label",
                    color_discrete_map=color_map,
                    labels={"machine_id": "Machine", "priority_score": "Priority Score",
                            "priority_label": "Priority"},
                    title="Top 20 Machines by Priority Score"
                )
                fig.update_layout(height=380, xaxis_tickangle=-45)
                fig.add_hline(y=70, line_dash="dash", line_color="#e53935",
                    annotation_text="Critical threshold (70)")
                fig.add_hline(y=50, line_dash="dash", line_color="#fb8c00",
                    annotation_text="High threshold (50)")
                st.plotly_chart(fig, use_container_width=True)

                # Full table with filters
                st.markdown("---")
                st.markdown("#### Full Priority List")

                col_f1, col_f2 = st.columns(2)
                with col_f1:
                    label_filter = st.multiselect(
                        "Filter by Priority",
                        ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
                        default=["CRITICAL", "HIGH", "MEDIUM", "LOW"],
                        key="priority_filter"
                    )
                with col_f2:
                    factory_filter = st.multiselect(
                        "Filter by Factory",
                        df["factory_id"].unique().tolist(),
                        default=df["factory_id"].unique().tolist(),
                        key="priority_factory"
                    )

                filtered_df = df[
                    df["priority_label"].isin(label_filter) &
                    df["factory_id"].isin(factory_filter)
                ]

                display = filtered_df[[
                    "machine_id", "factory_id", "priority_score", "priority_label",
                    "failure_probability", "temperature", "vibration", "pressure",
                    "days_since_maintenance", "days_until_scheduled", "action"
                ]].rename(columns={
                    "machine_id": "Machine",
                    "factory_id": "Factory",
                    "priority_score": "Score",
                    "priority_label": "Priority",
                    "failure_probability": "Failure %",
                    "temperature": "Temp (°C)",
                    "vibration": "Vibration",
                    "pressure": "PSI",
                    "days_since_maintenance": "Days Since Maint.",
                    "days_until_scheduled": "Days Until Sched.",
                    "action": "Recommended Action",
                })

                def color_priority(val):
                    if val == "CRITICAL":
                        return "background-color:#ffcdd2;color:#b71c1c;font-weight:bold"
                    elif val == "HIGH":
                        return "background-color:#ffe0b2;color:#e65100;font-weight:bold"
                    elif val == "MEDIUM":
                        return "background-color:#fff9c4;color:#f57f17;font-weight:bold"
                    else:
                        return "background-color:#e8f5e9;color:#1b5e20;font-weight:bold"

                styled = display.style.applymap(color_priority, subset=["Priority"])
                st.dataframe(styled, use_container_width=True, hide_index=True)

                # Download
                csv = filtered_df.to_csv(index=False)
                st.download_button(
                    "⬇️ Download Priority Report",
                    csv,
                    f"priority_scores_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                    "text/csv"
                )

        else:
            st.markdown("---")
            st.markdown("""
            <div style='text-align:center;padding:40px;color:var(--color-text-secondary);'>
            <div style='font-size:48px;margin-bottom:16px;'>📊</div>
            <div style='font-size:16px;font-weight:500;'>Priority scores ready</div>
            <div style='font-size:13px;margin-top:8px;'>
            Click "Load Priority Scores" to see which machines need maintenance most urgently
            </div>
            </div>""", unsafe_allow_html=True)