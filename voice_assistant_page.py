# voice_assistant_page.py
import streamlit as st
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

API_URL = "http://localhost:8000"

def api_post(endpoint, data):
    try:
        res = requests.post(f"{API_URL}{endpoint}", json=data, timeout=30)
        return res.json()
    except Exception as e:
        return None

def try_listen():
    try:
        from src.voice import VoiceHandler
        voice = VoiceHandler()
        return voice.listen(timeout=8)
    except Exception as e:
        st.warning(f"Microphone error: {e}")
        return None

def try_speak(text, blocking=False):
    try:
        import pyttsx3
        import threading
        def _speak():
            try:
                engine = pyttsx3.init()
                engine.setProperty("rate", 165)
                engine.say(text)
                engine.runAndWait()
            except Exception:
                pass
        if blocking:
            _speak()
        else:
            threading.Thread(target=_speak, daemon=True).start()
    except Exception:
        pass

def generate_diagnostics_summary(data, result):
    """Generate production-linked reasoning and explainable diagnostics for current report."""
    temp = data.get("temperature", 0)
    vib = data.get("vibration", 0)
    press = data.get("pressure", 0)
    runtime = data.get("runtime_hours", 0)
    downtime = data.get("downtime_minutes", 0)
    prediction = result.get("prediction", 0)
    confidence = result.get("confidence", 0)

    reasons = []
    actions = []

    if temp > 90:
        reasons.append(f"Critical temperature at {temp}°C — overheating detected.")
        actions.append("Immediately inspect the cooling system and check coolant levels.")
    elif temp > 75:
        reasons.append(f"Elevated temperature at {temp}°C — above normal operating range.")
        actions.append("Schedule a cooling system check within 24 hours.")
    else:
        reasons.append(f"Temperature at {temp}°C is within safe limits.")

    if vib > 1.5:
        reasons.append(f"Severe vibration at {vib} — likely bearing or shaft misalignment.")
        actions.append("Stop machine and inspect bearings, shaft alignment, and mounting bolts.")
    elif vib > 0.8:
        reasons.append(f"Moderate vibration at {vib} — early warning sign detected.")
        actions.append("Monitor vibration trend. Schedule bearing inspection.")
    else:
        reasons.append(f"Vibration at {vib} is stable and safe.")

    if press > 150:
        reasons.append(f"Dangerous pressure at {press} PSI — critical overload.")
        actions.append("Shut down immediately. Inspect pressure valves and regulators.")
    elif press > 45:
        reasons.append(f"Pressure at {press} PSI is above normal range.")
        actions.append("Check pressure relief valves and monitor closely.")
    else:
        reasons.append(f"Pressure at {press} PSI is within normal range.")

    if runtime > 500:
        reasons.append(f"Machine has been running for {runtime} hours — overdue for maintenance.")
        actions.append("Schedule a full preventive maintenance immediately.")
    elif runtime > 200:
        reasons.append(f"Runtime at {runtime} hours — approaching maintenance threshold.")
        actions.append("Plan maintenance within the next scheduled downtime.")

    if downtime > 500:
        reasons.append(f"Extended downtime of {downtime} minutes recorded — persistent issue.")
        actions.append("Investigate root cause of repeated downtime events.")

    status_text = "HIGH FAILURE RISK" if prediction == 1 else "SAFE TO OPERATE"

    summary = f"PRODUCTION-LINKED DIAGNOSTIC SUMMARY\n\n"
    summary += f"Overall Status: {status_text} ({confidence}% confidence)\n\n"
    summary += "Root Cause Analysis:\n"
    for i, r in enumerate(reasons, 1):
        summary += f"  {i}. {r}\n"
    if actions:
        summary += "\nRecommended Actions:\n"
        for i, a in enumerate(actions, 1):
            summary += f"  {i}. {a}\n"
    summary += "\nConclusion: "
    if prediction == 1:
        top_reasons = [r for r in reasons if "Critical" in r or "Severe" in r or "Dangerous" in r or "overdue" in r]
        if top_reasons:
            summary += f"Machine failure is likely due to: {top_reasons[0]} Immediate action is required to prevent production loss."
        else:
            summary += "Multiple sensor readings indicate abnormal operating conditions. Preventive maintenance is strongly recommended."
    else:
        summary += "All sensor readings are within acceptable limits. Machine is operating normally. Continue standard monitoring procedures."

    return summary, reasons, actions

def generate_previous_diagnostics(latest):
    """Generate explainable diagnostics for previous report."""
    temp = latest.get("temperature_celsius", 0) or 0
    vib = latest.get("vibration_level", 0) or 0
    press = latest.get("pressure_psi", 0) or 0
    runtime = latest.get("runtime_hours", 0) or 0
    status = latest.get("operating_status", "N/A")
    failure_desc = latest.get("failure_description", "")

    reasons = []
    actions = []

    try:
        temp = float(temp)
        vib = float(vib)
        press = float(press)
        runtime = float(runtime)
    except:
        temp = vib = press = runtime = 0

    if status == "error":
        reasons.append("Machine was in ERROR state at last recorded timestamp.")
        actions.append("Review failure logs and conduct full diagnostic check.")
    elif status == "maintenance":
        reasons.append("Machine was under scheduled maintenance at last record.")
        actions.append("Verify maintenance was completed and sign-off was recorded.")
    else:
        reasons.append("Machine was in normal operating condition at last record.")

    if temp > 90:
        reasons.append(f"Historical temperature was {temp}°C — above safe threshold.")
        actions.append("Check if cooling issue has been resolved since last record.")
    elif temp > 0:
        reasons.append(f"Historical temperature was {temp}°C — within normal range.")

    if vib > 1.5:
        reasons.append(f"Historical vibration was {vib} — abnormally high.")
        actions.append("Confirm bearing and alignment issues were addressed.")
    elif vib > 0:
        reasons.append(f"Historical vibration was {vib} — within safe limits.")

    if press > 150:
        reasons.append(f"Historical pressure was {press} PSI — dangerously high.")
        actions.append("Verify pressure system was inspected and corrected.")
    elif press > 0:
        reasons.append(f"Historical pressure was {press} PSI — within normal range.")

    if failure_desc and failure_desc != "N/A" and failure_desc != "None":
        reasons.append(f"Recorded failure description: {failure_desc}")

    summary = f"EXPLAINABLE DIAGNOSTICS SUMMARY\n\n"
    summary += f"Last Known Status: {status.upper()}\n\n"
    summary += "Historical Analysis:\n"
    for i, r in enumerate(reasons, 1):
        summary += f"  {i}. {r}\n"
    if actions:
        summary += "\nFollow-up Actions:\n"
        for i, a in enumerate(actions, 1):
            summary += f"  {i}. {a}\n"
    summary += "\nConclusion: "
    if status == "error":
        summary += "This machine has a recorded failure event. Verify that corrective actions have been completed before resuming full production."
    elif status == "maintenance":
        summary += "Machine was under maintenance. Confirm all maintenance tasks are complete and the machine has been cleared for operation."
    else:
        summary += "Machine was operating normally at last record. Continue regular monitoring and preventive maintenance schedule."

    return summary, reasons, actions


def render_voice_assistant():
    st.title("🎤 Voice Assistant")
    st.markdown("AI-powered maintenance assistant for factory workers.")

    if "va_step" not in st.session_state:
        st.session_state.va_step = "choose_report"
    if "va_mode" not in st.session_state:
        st.session_state.va_mode = None
    if "va_sensor_data" not in st.session_state:
        st.session_state.va_sensor_data = {}
    if "va_sensor_index" not in st.session_state:
        st.session_state.va_sensor_index = 0
    if "va_machine_id" not in st.session_state:
        st.session_state.va_machine_id = ""
    if "va_factory_id" not in st.session_state:
        st.session_state.va_factory_id = ""
    if "va_result" not in st.session_state:
        st.session_state.va_result = None

    FEATURES = [
        {"key": "temperature",      "label": "Temperature (°C)",   "prompt": "Please say the temperature in Celsius."},
        {"key": "vibration",        "label": "Vibration Level",     "prompt": "Please say the vibration level between 0 and 3."},
        {"key": "pressure",         "label": "Pressure (PSI)",      "prompt": "Please say the pressure in PSI."},
        {"key": "runtime_hours",    "label": "Runtime Hours",       "prompt": "How many hours has the machine been running?"},
        {"key": "downtime_minutes", "label": "Downtime (minutes)",  "prompt": "What was the last downtime in minutes?"},
    ]

    # ── STEP 1: Choose report type ─────────────────────────────────────────────
    if st.session_state.va_step == "choose_report":
        st.markdown("---")
        st.subheader("What would you like to do?")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            <div style='background:#e8f4fd;padding:20px;border-radius:12px;text-align:center;border:2px solid #2196F3'>
            <h2>📊</h2><h3>Current Report</h3>
            <p>Enter live sensor data to check machine health</p>
            </div>""", unsafe_allow_html=True)
            if st.button("📊 Current Report", use_container_width=True, type="primary"):
                st.session_state.va_step = "current_collect"
                st.session_state.va_sensor_index = 0
                st.session_state.va_sensor_data = {}
                try_speak("For the current report, I need sensor data. I will ask you one by one.")
                st.rerun()

        with col2:
            st.markdown("""
            <div style='background:#fff3e0;padding:20px;border-radius:12px;text-align:center;border:2px solid #FF9800'>
            <h2>📜</h2><h3>Previous Report</h3>
            <p>View machine history from the database</p>
            </div>""", unsafe_allow_html=True)
            if st.button("📜 Previous Report", use_container_width=True):
                st.session_state.va_step = "previous_collect"
                try_speak("For the previous report, I need the Machine ID and Factory ID.")
                st.rerun()

        st.markdown("---")
        st.info("💡 You can also use the voice button below to choose a report type.")
        if st.button("🎤 Choose by Voice", use_container_width=True):
            with st.spinner("Listening... Please say 'current' or 'previous'"):
                text = try_listen()
            if text:
                st.write(f"**You said:** {text}")
                if "current" in text.lower():
                    st.session_state.va_step = "current_collect"
                    st.session_state.va_sensor_index = 0
                    st.session_state.va_sensor_data = {}
                    st.rerun()
                elif "previous" in text.lower():
                    st.session_state.va_step = "previous_collect"
                    st.rerun()
                else:
                    st.warning("Could not understand. Please say 'current' or 'previous'.")
            else:
                st.warning("No voice detected. Please use the buttons.")

    # ── STEP 2: Current report — collect sensor data ───────────────────────────
    elif st.session_state.va_step == "current_collect":
        st.markdown("---")
        idx = st.session_state.va_sensor_index
        total = len(FEATURES)
        st.subheader(f"📊 Current Report — Sensor Data ({idx}/{total} complete)")
        st.progress(idx / total)

        if st.session_state.va_sensor_data:
            st.markdown("**Data entered so far:**")
            for feat in FEATURES[:idx]:
                val = st.session_state.va_sensor_data.get(feat["key"], 0.0)
                edited = st.number_input(feat["label"], value=float(val), key=f"edit_{feat['key']}")
                st.session_state.va_sensor_data[feat["key"]] = edited
            st.markdown("---")

        if idx < total:
            current_feat = FEATURES[idx]
            st.markdown(f"### ➡️ {current_feat['label']}")
            try_speak(current_feat["prompt"])

            col1, col2 = st.columns([2, 1])
            with col1:
                manual_val = st.number_input(f"Enter {current_feat['label']}", value=0.0, key=f"manual_{current_feat['key']}")
            with col2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🎤 Speak Value", use_container_width=True, key=f"voice_btn_{idx}"):
                    with st.spinner(f"Listening... Please say the {current_feat['label']}"):
                        text = try_listen()
                    if text:
                        import re
                        nums = re.findall(r"[-+]?\d*\.?\d+", text)
                        if nums:
                            st.session_state.va_sensor_data[current_feat["key"]] = float(nums[0])
                            st.session_state.va_sensor_index += 1
                            try_speak(f"{current_feat['label']} {nums[0]} has been recorded.")
                            st.rerun()
                        else:
                            st.warning(f"Could not understand: '{text}'. Please say a number.")
                    else:
                        st.warning("No voice detected. Please try again.")

            col_save, col_skip = st.columns(2)
            with col_save:
                if st.button("✅ Save & Next", use_container_width=True, type="primary", key=f"save_{idx}"):
                    st.session_state.va_sensor_data[current_feat["key"]] = manual_val
                    st.session_state.va_sensor_index += 1
                    st.rerun()
            with col_skip:
                if st.button("⏭️ Skip (use 0)", use_container_width=True, key=f"skip_{idx}"):
                    st.session_state.va_sensor_data[current_feat["key"]] = 0.0
                    st.session_state.va_sensor_index += 1
                    st.rerun()

        else:
            st.success("✅ All sensor data has been collected!")
            st.markdown("### Review & Edit — Make changes if needed:")
            edited_data = {}
            for feat in FEATURES:
                val = st.session_state.va_sensor_data.get(feat["key"], 0.0)
                edited_data[feat["key"]] = st.number_input(feat["label"], value=float(val), key=f"final_{feat['key']}")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔮 Generate Report", type="primary", use_container_width=True):
                    st.session_state.va_sensor_data = edited_data
                    st.session_state.va_step = "current_result"
                    st.rerun()
            with col2:
                if st.button("🔄 Start Over", use_container_width=True):
                    st.session_state.va_step = "current_collect"
                    st.session_state.va_sensor_index = 0
                    st.session_state.va_sensor_data = {}
                    st.rerun()

    # ── STEP 3: Current report — show result ───────────────────────────────────
    elif st.session_state.va_step == "current_result":
        st.markdown("---")
        st.subheader("📊 Current Report — AI Prediction Result")

        data = st.session_state.va_sensor_data
        with st.spinner("Running AI analysis..."):
            result = api_post("/predict", {
                "temperature":      data.get("temperature", 0),
                "vibration":        data.get("vibration", 0),
                "pressure":         data.get("pressure", 0),
                "runtime_hours":    data.get("runtime_hours", 0),
                "downtime_minutes": data.get("downtime_minutes", 0),
            })

        if result:
            from datetime import datetime
            if "voice_history_log" not in st.session_state:
                st.session_state.voice_history_log = []
            st.session_state.voice_history_log.append({
                "time": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
                "Type": "Current Report",
                "Status": result.get("status", "N/A"),
                "Confidence": f"{result.get('confidence', 0)}%",
            })

            if result["prediction"] == 1:
                st.error(f"⚠️ {result['status']} — {result['confidence']}% confidence")
            else:
                st.success(f"✅ {result['status']} — {result['confidence']}% confidence")

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 🔍 Health Analysis")
                for note in result.get("health_analysis", []):
                    st.write(f"• {note}")
                st.markdown("### 📋 Recommendations")
                for rec in result.get("recommendations", []):
                    st.info(f"💡 {rec}")

            with col2:
                st.markdown("### 📥 Sensor Data Summary")
                import pandas as pd
                summary_df = pd.DataFrame([{
                    "Sensor": feat["label"],
                    "Value": data.get(feat["key"], 0)
                } for feat in [
                    {"key": "temperature",      "label": "Temperature (°C)"},
                    {"key": "vibration",        "label": "Vibration"},
                    {"key": "pressure",         "label": "Pressure (PSI)"},
                    {"key": "runtime_hours",    "label": "Runtime (hrs)"},
                    {"key": "downtime_minutes", "label": "Downtime (min)"},
                ]])
                st.dataframe(summary_df, use_container_width=True, hide_index=True)

            # ── PRODUCTION-LINKED REASONING & EXPLAINABLE DIAGNOSTICS ──────────
            st.markdown("---")
            st.markdown("### 🏭 Production-Linked Reasoning & Explainable Diagnostics")

            diag_summary, reasons, actions = generate_diagnostics_summary(data, result)

            st.markdown("**Root Cause Analysis:**")
            for i, r in enumerate(reasons, 1):
                if "Critical" in r or "Severe" in r or "Dangerous" in r or "overdue" in r:
                    st.error(f"🔴 {i}. {r}")
                elif "Elevated" in r or "Moderate" in r or "above" in r or "approaching" in r:
                    st.warning(f"🟡 {i}. {r}")
                else:
                    st.success(f"🟢 {i}. {r}")

            if actions:
                st.markdown("**Recommended Actions:**")
                for i, a in enumerate(actions, 1):
                    st.info(f"⚡ {i}. {a}")

            # Conclusion box
            conclusion_color = "#ffebee" if result["prediction"] == 1 else "#e8f5e9"
            conclusion_border = "#e53935" if result["prediction"] == 1 else "#43a047"
            conclusion_lines = diag_summary.split("Conclusion: ")
            conclusion_text = conclusion_lines[1] if len(conclusion_lines) > 1 else ""
            st.markdown(f"""
            <div style='background:{conclusion_color};border-left:4px solid {conclusion_border};
            padding:14px 18px;border-radius:8px;margin-top:10px;'>
            <b>📌 Conclusion:</b><br>{conclusion_text}
            </div>""", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Speak Summary Button
            col_speak, col_dummy = st.columns([1, 2])
            with col_speak:
                if st.button("🔊 Speak Full Diagnostic Summary", use_container_width=True):
                    with st.spinner("Speaking... please wait"):
                        try_speak(diag_summary, blocking=True)
                    st.success("Done speaking!")

        else:
            st.error("Could not get response from API. Please check if api.py is running.")

        st.markdown("---")
        if st.button("🏠 Back to Main Menu", type="primary", use_container_width=True):
            st.session_state.va_step = "choose_report"
            st.session_state.va_sensor_data = {}
            st.session_state.va_sensor_index = 0
            st.rerun()

    # ── STEP 4: Previous report — collect machine + factory ID ─────────────────
    elif st.session_state.va_step == "previous_collect":
        st.markdown("---")
        st.subheader("📜 Previous Report — Enter Machine ID & Factory ID")
        try_speak("Please say your Machine ID and Factory ID.")
        st.markdown("**Speak or type the IDs below:**")

        col1, col2 = st.columns(2)
        with col1:
            machine_id = st.text_input("Machine ID (e.g. MCH-101)", value=st.session_state.va_machine_id, key="prev_machine")
        with col2:
            factory_id = st.text_input("Factory ID (e.g. FCT-01)", value=st.session_state.va_factory_id, key="prev_factory")

        if st.button("🎤 Speak Machine ID & Factory ID", use_container_width=True):
            with st.spinner("Listening... Please say your Machine ID and Factory ID"):
                text = try_listen()
            if text:
                st.write(f"**You said:** {text}")
                from src.assistant import extract_machine_factory
                m_id, f_id = extract_machine_factory(text)
                if m_id:
                    st.session_state.va_machine_id = m_id
                if f_id:
                    st.session_state.va_factory_id = f_id
                if not m_id and not f_id:
                    st.warning("Could not detect Machine ID or Factory ID. Please type them.")
                st.rerun()
            else:
                st.warning("No voice detected. Please try again.")

        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔎 Get Report", type="primary", use_container_width=True):
                m = machine_id.strip()
                f = factory_id.strip()
                if m and f:
                    st.session_state.va_machine_id = m
                    st.session_state.va_factory_id = f
                    st.session_state.va_step = "previous_result"
                    st.rerun()
                else:
                    st.warning("Both Machine ID and Factory ID are required.")
        with col2:
            if st.button("🏠 Main Menu", use_container_width=True):
                st.session_state.va_step = "choose_report"
                st.rerun()

    # ── STEP 5: Previous report — show result from DB ──────────────────────────
    elif st.session_state.va_step == "previous_result":
        st.markdown("---")
        machine_id = st.session_state.va_machine_id
        factory_id = st.session_state.va_factory_id
        st.subheader(f"📜 Previous Report — Machine: {machine_id} | Factory: {factory_id}")

        with st.spinner("Fetching records from database..."):
            result = api_post("/machine-history", {
                "machine_id": machine_id,
                "factory_id": factory_id,
            })

        if result and result.get("data"):
            import pandas as pd
            from datetime import datetime
            df = pd.DataFrame(result["data"])
            latest = df.iloc[0]

            if "voice_history_log" not in st.session_state:
                st.session_state.voice_history_log = []
            st.session_state.voice_history_log.append({
                "time": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
                "Type": "Previous Report",
                "Machine ID": machine_id,
                "Factory ID": factory_id,
                "Status": latest.get("operating_status", "N/A"),
            })

            spoken = (
                f"Previous report for machine {machine_id}. "
                f"Status: {latest.get('operating_status', 'N/A')}. "
                f"Temperature: {latest.get('temperature_celsius', 'N/A')} degrees celsius. "
                f"Vibration: {latest.get('vibration_level', 'N/A')}. "
                f"Pressure: {latest.get('pressure_psi', 'N/A')} PSI. "
                f"Runtime: {latest.get('runtime_hours', 'N/A')} hours."
            )
            if latest.get("failure_description") and latest.get("failure_description") != "N/A":
                spoken += f" Failure: {latest['failure_description']}."
            try_speak(spoken)

            st.markdown("### 🕐 Latest Record")
            status = latest.get("operating_status", "N/A")
            if status == "error":
                st.error(f"⚠️ Status: {status.upper()}")
            elif status == "maintenance":
                st.warning(f"🔧 Status: {status.upper()}")
            else:
                st.success(f"✅ Status: {status.upper()}")

            col1, col2, col3 = st.columns(3)
            col1.metric("🌡️ Temperature", f"{latest.get('temperature_celsius', 'N/A')} °C")
            col2.metric("📳 Vibration", latest.get("vibration_level", "N/A"))
            col3.metric("💨 Pressure", f"{latest.get('pressure_psi', 'N/A')} PSI")

            col4, col5 = st.columns(2)
            col4.metric("⏱️ Runtime", f"{latest.get('runtime_hours', 'N/A')} hrs")
            col5.metric("⏸️ Downtime", f"{latest.get('downtime_minutes', 'N/A')} min")

            if latest.get("failure_description") and latest.get("failure_description") != "N/A":
                st.error(f"**Failure:** {latest['failure_description']}")
            if latest.get("maintenance_description") and latest.get("maintenance_description") != "N/A":
                st.info(f"**Maintenance Note:** {latest['maintenance_description']}")

            st.markdown("### 📋 Full History (last 10 records)")
            st.dataframe(df, use_container_width=True, hide_index=True)

            # ── EXPLAINABLE DIAGNOSTICS FOR PREVIOUS REPORT ────────────────────
            st.markdown("---")
            st.markdown("### 🏭 Production-Linked Reasoning & Explainable Diagnostics")

            diag_summary, reasons, actions = generate_previous_diagnostics(dict(latest))

            st.markdown("**Historical Analysis:**")
            for i, r in enumerate(reasons, 1):
                if "ERROR" in r or "failure" in r.lower() or "Critical" in r or "abnormally" in r or "dangerously" in r:
                    st.error(f"🔴 {i}. {r}")
                elif "maintenance" in r.lower() or "Elevated" in r or "approaching" in r or "above" in r:
                    st.warning(f"🟡 {i}. {r}")
                else:
                    st.success(f"🟢 {i}. {r}")

            if actions:
                st.markdown("**Follow-up Actions:**")
                for i, a in enumerate(actions, 1):
                    st.info(f"⚡ {i}. {a}")

            # Conclusion box
            status_val = latest.get("operating_status", "N/A")
            conclusion_color = "#ffebee" if status_val == "error" else "#fff8e1" if status_val == "maintenance" else "#e8f5e9"
            conclusion_border = "#e53935" if status_val == "error" else "#fb8c00" if status_val == "maintenance" else "#43a047"
            conclusion_lines = diag_summary.split("Conclusion: ")
            conclusion_text = conclusion_lines[1] if len(conclusion_lines) > 1 else ""
            st.markdown(f"""
            <div style='background:{conclusion_color};border-left:4px solid {conclusion_border};
            padding:14px 18px;border-radius:8px;margin-top:10px;'>
            <b>📌 Conclusion:</b><br>{conclusion_text}
            </div>""", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Speak Summary Button
            col_speak, col_dummy = st.columns([1, 2])
            with col_speak:
                if st.button("🔊 Speak Full Diagnostic Summary", use_container_width=True, key="speak_prev"):
                    with st.spinner("Speaking... please wait"):
                        try_speak(diag_summary, blocking=True)
                    st.success("Done speaking!")

        else:
            msg = f"No records found for Machine {machine_id} in the database."
            st.warning(msg)
            try_speak(msg)

        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Search Another Machine", use_container_width=True):
                st.session_state.va_step = "previous_collect"
                st.session_state.va_machine_id = ""
                st.session_state.va_factory_id = ""
                st.rerun()
        with col2:
            if st.button("🏠 Main Menu", type="primary", use_container_width=True):
                st.session_state.va_step = "choose_report"
                st.session_state.va_machine_id = ""
                st.session_state.va_factory_id = ""
                st.rerun()


if __name__ == "__main__":
    st.set_page_config(page_title="Voice Assistant", page_icon="🎤", layout="wide")
    render_voice_assistant()