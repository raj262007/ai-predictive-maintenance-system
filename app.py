from flask import Flask, render_template, request
import pickle
import pandas as pd
import json

app = Flask(__name__)

# model load
with open("models/failure_model.pkl", "rb") as f:
    model = pickle.load(f)

# Load historical data
try:
    historical_data = pd.read_csv("data/machine_data.csv")
    graphs_data = {
        "temperature": historical_data["temperature"].tolist(),
        "vibration": historical_data["vibration"].tolist(),
        "failure": historical_data["failure"].tolist()
    }
    graphs_data_json = json.dumps(graphs_data)
except Exception as e:
    graphs_data_json = "{}"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():

    temperature = float(request.form["temperature"])
    vibration = float(request.form["vibration"])
    pressure = float(request.form["pressure"])
    runtime = float(request.form["runtime"])

    prediction = model.predict([[temperature,vibration,pressure,runtime]])
    
    recommendations = []
    
    if prediction[0] == 1:
        result_status = "error"
        result_text = "⚠️ Machine Failure Risk HIGH!"
        
        # Determine specific recommendations
        if temperature > 80:
            recommendations.append("Temperature is critically high. Inspect cooling systems, check for blocked vents, and ensure coolant levels are optimal.")
        if vibration > 0.8:
            recommendations.append("High vibration detected. Check for loose components, misaligned shafts, or worn bearings immediately.")
        if pressure > 40:
            recommendations.append("Abnormal pressure levels. Inspect valves and pressure regulators for malfunctions or blockages.")
        if runtime > 120:
            recommendations.append("Extended runtime observed. Schedule a routine maintenance pause to prevent fatigue-related component failure.")
            
        if not recommendations:
            recommendations.append("Perform a comprehensive diagnostic check of all machine subsystems.")
    else:
        result_status = "success"
        result_text = "Machine working normally"
        
        # Even if normal, provide preventative tips based on nearing thresholds
        if temperature > 75:
            recommendations.append("Temperature is slightly elevated. Consider scheduling a preventative cooling system check.")
        if vibration > 0.6:
            recommendations.append("Vibration is increasing. Keep an eye on bearing alignment during next scheduled maintenance.")
            
        if not recommendations:
            recommendations.append("Continue standard operating procedures. All metrics are within optimal ranges.")

    user_data = {
        "temperature": temperature,
        "vibration": vibration,
        "pressure": pressure,
        "runtime": runtime
    }

    return render_template(
        "result.html",
        prediction_text=result_text,
        prediction_status=result_status,
        recommendations=recommendations,
        user_data=json.dumps(user_data),
        historical_data=graphs_data_json
    )

if __name__ == "__main__":
    app.run(debug=True)