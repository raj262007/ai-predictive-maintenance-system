import sqlite3
import pandas as pd
import pickle
import json
import pyttsx3
import time

# Initialize engine with a slightly slower rate for clarity
engine = pyttsx3.init()
engine.setProperty('rate', 170) 

# Load feature names that model was trained with
with open("models/feature_names.json", "r") as f:
    FEATURE_NAMES = json.load(f)

def speak_clearly(text):
    """Utility to print and speak text, ensuring it finishes before continuing."""
    # print(f"🔊 {text}") # Already handled by calling functions
    engine.say(text)
    engine.runAndWait()
    time.sleep(0.5) # Small pause after speaking

def get_health_explanation(temp, vib, pressure):
    """Analyze sensor values to provide a human-friendly explanation."""
    explanations = []
    
    # Temperature analysis
    if temp > 95:
        explanations.append("Critical overheating detected. This is a severe failure risk.")
    elif temp > 85:
        explanations.append("Temperature is slightly elevated. You should check the cooling system soon.")
    else:
        explanations.append("Temperature is within optimal limits. Everything looks good there.")

    # Vibration analysis
    if vib > 1.5: # Adjusted threshold based on SQL data scales
        explanations.append("Excessive vibration detected. This often means bearing or alignment issues.")
    elif vib > 0.8:
        explanations.append("Vibration is nearing warning levels. Keep an eye on it.")
    else:
        explanations.append("Vibration levels are stable and safe.")

    # Pressure analysis
    if pressure > 150: # Adjusted based on SQL data (some records had 199+)
        explanations.append("Critical pressure levels detected. This is dangerous for the system.")
    elif pressure > 45:
        explanations.append("Pressure is above normal range but not yet critical.")
    else:
        explanations.append("Pressure levels are normal and safe.")
        
    return explanations

# ─── Previous Report (from DB) ────────────────────────────────────────────────
def get_previous_report(machine_id, factory_id):
    conn = sqlite3.connect("data/maintenance.db")

    query = f"""
    SELECT * FROM maintenance_records
    WHERE machine_id='{machine_id}' AND factory_id='{factory_id}'
    ORDER BY timestamp DESC
    LIMIT 1
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        msg = f"Sorry, no records were found for Machine {machine_id} in Factory {factory_id}."
        print(f" {msg}")
        speak_clearly(msg)
        return msg

    row = df.iloc[0]
    temp = row['temperature_celsius']
    vib = row['vibration_level']
    press = row['pressure_psi']
    
    # Handle NULLs (idle machines)
    temp_val = temp if pd.notna(temp) else 0
    vib_val = vib if pd.notna(vib) else 0
    press_val = press if pd.notna(press) else 0

    # Get detailed health explanation
    health_notes = get_health_explanation(temp_val, vib_val, press_val)

    result = f"""
📜 Previous Report Details
══════════════════════════
Machine ID  : {row['machine_id']}
Timestamp   : {row['timestamp']}
Status      : {row['operating_status'].upper()}
Temperature : {temp} °C
Vibration   : {vib}
Pressure    : {press} PSI
══════════════════════════
💡 Analysis:
- {health_notes[0]}
- {health_notes[1]}
- {health_notes[2]}
══════════════════════════
"""

    print(result)
    
    # Speak the full context for the worker
    speak_clearly(f"Found the last record for machine {row['machine_id']}.")
    speak_clearly(f"The machine status was {row['operating_status']}.")
    speak_clearly("Here is the condition analysis.")
    for note in health_notes:
        speak_clearly(note)
    
    return result


# ─── Current Report (live ML prediction) ──────────────────────────────────────
def get_current_report(machine_id):
    print(f"\n Gathering Real-time Data for Machine: {machine_id}")
    print("─" * 40)

    user_input = {}
    prompts = {
        'temperature':      'Temperature (°C)',
        'vibration':        'Vibration level',
        'pressure':         'Pressure (PSI)',
        'runtime_hours':    'Total Runtime (hrs)',
        'downtime_minutes': 'Last Downtime (min)'
    }

    for feat in FEATURE_NAMES:
        label = prompts.get(feat, feat)
        try:
            val_input = input(f"  {label}: ")
            user_input[feat] = float(val_input) if val_input.strip() else 0.0
        except ValueError:
            user_input[feat] = 0.0

    # Load model
    model = pickle.load(open("models/failure_model.pkl", "rb"))

    # Predict
    input_df = pd.DataFrame([user_input])
    prediction   = model.predict(input_df)[0]
    proba        = model.predict_proba(input_df)[0]

    # Analysis
    health_notes = get_health_explanation(
        user_input.get('temperature', 0), 
        user_input.get('vibration', 0), 
        user_input.get('pressure', 0)
    )

    status     = "FAILURE RISK HIGH " if prediction == 1 else "MACHINE IS SAFE"
    confidence = proba[1] * 100 if prediction == 1 else proba[0] * 100

    result = f"""
⚡ Live AI Diagnostic Report
══════════════════════════
Machine ID  : {machine_id}
AI Status   : {status}
Confidence  : {confidence:.1f}%
══════════════════════════
🔍 Analysis (Why?):
- {health_notes[0]}
- {health_notes[1]}
- {health_notes[2]}
══════════════════════════
"""

    print(result)
    
    # Detailed spoken explanation for the worker
    speak_clearly(f"Diagnostics complete for machine {machine_id}.")
    if prediction == 1:
        speak_clearly(f"Warning! The AI predicts a high risk of failure, with {confidence:.0f} percent confidence.")
    else:
        speak_clearly(f"The AI predicts the machine is currently safe, with {confidence:.0f} percent confidence.")
    
    speak_clearly("Here is the detailed reasoning.")
    for note in health_notes:
        speak_clearly(note)
        
    return result