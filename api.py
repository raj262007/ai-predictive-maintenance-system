# api.py - FastAPI Backend
# Run with: uvicorn api:app --reload

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pickle
import json
import pandas as pd
import sqlite3
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="AI Maintenance API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Load ML model once at startup ─────────────────────────────────────────────
with open("models/failure_model.pkl", "rb") as f:
    model = pickle.load(f)

with open("models/feature_names.json", "r") as f:
    FEATURE_NAMES = json.load(f)

DB_PATH = "data/maintenance.db"

# ── Lazy load LLM agent ────────────────────────────────────────────────────────
llm_agent = None

def get_llm_agent():
    global llm_agent
    if llm_agent is None:
        from src.llms_agent import LLMAgent
        llm_agent = LLMAgent()
    return llm_agent

# ── Pydantic Models ────────────────────────────────────────────────────────────
class PredictRequest(BaseModel):
    temperature: float
    vibration: float
    pressure: float
    runtime_hours: float
    downtime_minutes: float

class QueryRequest(BaseModel):
    question: str

class MachineRequest(BaseModel):
    machine_id: str
    factory_id: str

# ── Helper ─────────────────────────────────────────────────────────────────────
def get_health_explanation(temp, vib, pressure):
    notes = []
    if temp > 95:
        notes.append("Critical overheating detected — severe failure risk.")
    elif temp > 85:
        notes.append("Temperature elevated — check cooling system soon.")
    else:
        notes.append("Temperature within optimal limits.")

    if vib > 1.5:
        notes.append("Excessive vibration — likely bearing or alignment issues.")
    elif vib > 0.8:
        notes.append("Vibration nearing warning levels — monitor closely.")
    else:
        notes.append("Vibration levels stable and safe.")

    if pressure > 150:
        notes.append("Critical pressure levels — dangerous for the system.")
    elif pressure > 45:
        notes.append("Pressure above normal range but not yet critical.")
    else:
        notes.append("Pressure levels normal and safe.")

    return notes

# ── Routes ─────────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "AI Maintenance API is running!", "status": "ok"}


@app.post("/predict")
def predict(req: PredictRequest):
    """ML failure prediction from sensor data."""
    try:
        input_data = {
            "temperature": req.temperature,
            "vibration": req.vibration,
            "pressure": req.pressure,
            "runtime_hours": req.runtime_hours,
            "downtime_minutes": req.downtime_minutes,
        }
        input_df = pd.DataFrame([{feat: input_data.get(feat, 0.0) for feat in FEATURE_NAMES}])

        prediction = model.predict(input_df)[0]
        proba = model.predict_proba(input_df)[0]

        health_notes = get_health_explanation(req.temperature, req.vibration, req.pressure)

        status = "FAILURE RISK HIGH" if prediction == 1 else "MACHINE IS SAFE"
        confidence = round(float(proba[1]) * 100 if prediction == 1 else float(proba[0]) * 100, 1)

        recommendations = []
        if prediction == 1:
            if req.temperature > 80:
                recommendations.append("Inspect cooling systems and check coolant levels.")
            if req.vibration > 0.8:
                recommendations.append("Check for loose components, misaligned shafts, or worn bearings.")
            if req.pressure > 40:
                recommendations.append("Inspect valves and pressure regulators.")
            if req.runtime_hours > 120:
                recommendations.append("Schedule a maintenance pause to prevent fatigue failure.")
            if not recommendations:
                recommendations.append("Perform a comprehensive diagnostic check.")
        else:
            recommendations.append("Continue standard operating procedures. All metrics are within range.")

        return {
            "status": status,
            "prediction": int(prediction),
            "confidence": confidence,
            "health_analysis": health_notes,
            "recommendations": recommendations,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/maintenance")
def get_maintenance_schedule():
    """Get maintenance schedule from database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        query = """
            SELECT machine_id, factory_id, timestamp, operating_status,
                   maintenance_type, scheduled_maintenance_date, maintenance_description
            FROM maintenance_records
            ORDER BY scheduled_maintenance_date ASC
            LIMIT 100
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        return {"data": df.fillna("N/A").to_dict(orient="records")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/machine-history")
def machine_history(req: MachineRequest):
    """Get last 10 records for a specific machine."""
    try:
        conn = sqlite3.connect(DB_PATH)
        query = """
            SELECT machine_id, factory_id, timestamp, operating_status,
                   temperature_celsius, vibration_level, pressure_psi,
                   runtime_hours, downtime_minutes, failure_description
            FROM maintenance_records
            WHERE machine_id=? AND factory_id=?
            ORDER BY timestamp DESC
            LIMIT 10
        """
        df = pd.read_sql_query(query, conn, params=(req.machine_id, req.factory_id))
        conn.close()
        if df.empty:
            return {"data": [], "message": f"No records found for machine {req.machine_id}"}
        return {"data": df.fillna("N/A").to_dict(orient="records")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats")
def get_stats():
    """Dashboard summary stats."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM maintenance_records")
        total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM maintenance_records WHERE operating_status='error'")
        failures = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(DISTINCT machine_id) FROM maintenance_records")
        machines = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM maintenance_records WHERE maintenance_event=1")
        events = cursor.fetchone()[0]

        conn.close()
        return {
            "total_records": total,
            "total_failures": failures,
            "total_machines": machines,
            "maintenance_events": events,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query")
def query_llm(req: QueryRequest):
    """Ask the LLM+RAG system a maintenance question."""
    try:
        agent = get_llm_agent()
        response = agent.generate_response(req.question)
        return {"answer": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── AUTO SCAN — checks all machines for failure risk ──────────────────────────
@app.get("/auto-scan")
def auto_scan():
    """Scan all machines latest sensor data and predict failure risk."""
    try:
        conn = sqlite3.connect(DB_PATH)

        # Get latest record for each machine
        query = """
            SELECT m1.machine_id, m1.factory_id, m1.timestamp,
                   m1.operating_status,
                   m1.temperature_celsius, m1.vibration_level,
                   m1.pressure_psi, m1.runtime_hours,
                   m1.downtime_minutes, m1.failure_description,
                   m1.scheduled_maintenance_date
            FROM maintenance_records m1
            INNER JOIN (
                SELECT machine_id, MAX(timestamp) as max_ts
                FROM maintenance_records
                GROUP BY machine_id
            ) m2 ON m1.machine_id = m2.machine_id AND m1.timestamp = m2.max_ts
            ORDER BY m1.machine_id
        """
        df = pd.read_sql_query(query, conn)
        conn.close()

        results = []
        for _, row in df.iterrows():
            temp  = float(row["temperature_celsius"]) if pd.notna(row["temperature_celsius"]) else 0.0
            vib   = float(row["vibration_level"])     if pd.notna(row["vibration_level"])     else 0.0
            press = float(row["pressure_psi"])        if pd.notna(row["pressure_psi"])        else 0.0
            rtime = float(row["runtime_hours"])       if pd.notna(row["runtime_hours"])       else 0.0
            dtime = float(row["downtime_minutes"])    if pd.notna(row["downtime_minutes"])    else 0.0

            input_df = pd.DataFrame([{
                "temperature":      temp,
                "vibration":        vib,
                "pressure":         press,
                "runtime_hours":    rtime,
                "downtime_minutes": dtime,
            }])[FEATURE_NAMES]

            prediction = model.predict(input_df)[0]
            proba      = model.predict_proba(input_df)[0]
            fail_prob  = round(float(proba[1]) * 100, 1)

            # Risk level
            if fail_prob >= 70:
                risk = "HIGH"
            elif fail_prob >= 40:
                risk = "MEDIUM"
            else:
                risk = "LOW"

            results.append({
                "machine_id":    row["machine_id"],
                "factory_id":    row["factory_id"],
                "risk_level":    risk,
                "failure_prob":  fail_prob,
                "status":        str(row["operating_status"]),
                "temperature":   temp,
                "vibration":     vib,
                "pressure":      press,
                "runtime_hours": rtime,
                "last_updated":  str(row["timestamp"]),
                "scheduled_maintenance": str(row["scheduled_maintenance_date"]),
            })

        # Sort: HIGH first, then MEDIUM, then LOW
        order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
        results.sort(key=lambda x: (order[x["risk_level"]], -x["failure_prob"]))

        high   = sum(1 for r in results if r["risk_level"] == "HIGH")
        medium = sum(1 for r in results if r["risk_level"] == "MEDIUM")
        low    = sum(1 for r in results if r["risk_level"] == "LOW")

        return {
            "machines": results,
            "summary": {
                "total":  len(results),
                "high":   high,
                "medium": medium,
                "low":    low,
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── PRIORITY SCORE — maintenance priority for all machines ────────────────────
@app.get("/priority-scores")
def priority_scores():
    """Calculate maintenance priority score (0-100) for all machines."""
    try:
        from datetime import datetime

        conn = sqlite3.connect(DB_PATH)

        # Latest record per machine
        query = """
            SELECT m1.machine_id, m1.factory_id, m1.timestamp,
                   m1.operating_status,
                   m1.temperature_celsius, m1.vibration_level,
                   m1.pressure_psi, m1.runtime_hours,
                   m1.downtime_minutes, m1.scheduled_maintenance_date,
                   m1.maintenance_type
            FROM maintenance_records m1
            INNER JOIN (
                SELECT machine_id, MAX(timestamp) as max_ts
                FROM maintenance_records
                GROUP BY machine_id
            ) m2 ON m1.machine_id = m2.machine_id AND m1.timestamp = m2.max_ts
        """
        df = pd.read_sql_query(query, conn)

        # Days since last maintenance per machine
        maint_query = """
            SELECT machine_id, MAX(timestamp) as last_maint
            FROM maintenance_records
            WHERE maintenance_event = 1
            GROUP BY machine_id
        """
        maint_df = pd.read_sql_query(maint_query, conn)
        conn.close()

        maint_map = {}
        for _, row in maint_df.iterrows():
            try:
                maint_map[row["machine_id"]] = row["last_maint"]
            except:
                pass

        results = []
        today = datetime.now()

        for _, row in df.iterrows():
            temp  = float(row["temperature_celsius"]) if pd.notna(row["temperature_celsius"]) else 0.0
            vib   = float(row["vibration_level"])     if pd.notna(row["vibration_level"])     else 0.0
            press = float(row["pressure_psi"])        if pd.notna(row["pressure_psi"])        else 0.0
            rtime = float(row["runtime_hours"])       if pd.notna(row["runtime_hours"])       else 0.0
            dtime = float(row["downtime_minutes"])    if pd.notna(row["downtime_minutes"])    else 0.0

            # ML failure probability
            input_df = pd.DataFrame([{
                "temperature":      temp,
                "vibration":        vib,
                "pressure":         press,
                "runtime_hours":    rtime,
                "downtime_minutes": dtime,
            }])[FEATURE_NAMES]

            proba    = model.predict_proba(input_df)[0]
            fail_prob = float(proba[1]) * 100

            # Days since last maintenance
            machine_id = row["machine_id"]
            days_since = 30  # default
            if machine_id in maint_map and maint_map[machine_id]:
                try:
                    last_dt = datetime.strptime(
                        str(maint_map[machine_id])[:10], "%Y-%m-%d")
                    days_since = max(0, (today - last_dt).days)
                except:
                    days_since = 30

            # Sensor danger level (0-100)
            sensor_danger = 0
            if temp > 90:   sensor_danger += 40
            elif temp > 75: sensor_danger += 20
            if vib > 1.5:   sensor_danger += 35
            elif vib > 0.8: sensor_danger += 15
            if press > 150: sensor_danger += 25
            elif press > 45: sensor_danger += 10
            sensor_danger = min(sensor_danger, 100)

            # Days factor — capped at 60 days = max contribution
            days_factor = min(days_since / 60, 1.0) * 30

            # Priority Score formula
            priority = round(
                (fail_prob * 0.50) +
                (sensor_danger * 0.20) +
                days_factor
            , 1)
            priority = min(priority, 100)

            # Priority label
            if priority >= 70:
                label = "CRITICAL"
                action = "Immediate maintenance required"
            elif priority >= 50:
                label = "HIGH"
                action = "Schedule maintenance within 48 hours"
            elif priority >= 30:
                label = "MEDIUM"
                action = "Plan maintenance this week"
            else:
                label = "LOW"
                action = "Continue monitoring — next scheduled maintenance"

            # Days until scheduled maintenance
            days_until = "N/A"
            sched = str(row["scheduled_maintenance_date"])
            if sched and sched != "N/A" and sched != "None":
                try:
                    sched_dt = datetime.strptime(sched[:10], "%Y-%m-%d")
                    days_until = max(0, (sched_dt - today).days)
                except:
                    days_until = "N/A"

            results.append({
                "machine_id":         machine_id,
                "factory_id":         str(row["factory_id"]),
                "priority_score":     priority,
                "priority_label":     label,
                "action":             action,
                "failure_probability": round(fail_prob, 1),
                "sensor_danger":      sensor_danger,
                "days_since_maintenance": days_since,
                "days_until_scheduled":   days_until,
                "operating_status":   str(row["operating_status"]),
                "temperature":        temp,
                "vibration":          vib,
                "pressure":           press,
                "runtime_hours":      rtime,
                "scheduled_date":     sched,
            })

        # Sort by priority score descending
        results.sort(key=lambda x: -x["priority_score"])

        critical = sum(1 for r in results if r["priority_label"] == "CRITICAL")
        high     = sum(1 for r in results if r["priority_label"] == "HIGH")
        medium   = sum(1 for r in results if r["priority_label"] == "MEDIUM")
        low      = sum(1 for r in results if r["priority_label"] == "LOW")

        return {
            "machines": results,
            "summary": {
                "total":    len(results),
                "critical": critical,
                "high":     high,
                "medium":   medium,
                "low":      low,
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))