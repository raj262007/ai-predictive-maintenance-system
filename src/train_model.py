import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import pickle
import json
import os

print("🤖 Starting Model Training...")

# 1️⃣ Load processed data (output of data_analysis.py)
df = pd.read_csv("data/processed_data.csv")

print(f"✅ Data Loaded — {df.shape[0]} rows")
print(f"   Available columns: {df.columns.tolist()}\n")

# 2️⃣ Dynamically select only available feature columns
DESIRED_FEATURES = ['temperature', 'vibration', 'pressure', 'runtime_hours', 'downtime_minutes']
features = [col for col in DESIRED_FEATURES if col in df.columns]

print(f"📋 Features being used: {features}")

X = df[features].dropna()
y = df.loc[X.index, 'failure']

# 3️⃣ Train-Test Split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
print(f"   Train: {len(X_train)} | Test: {len(X_test)}")

# 4️⃣ Train Model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
print("✅ Model Trained")

# 5️⃣ Accuracy
accuracy = model.score(X_test, y_test)
print(f"🎯 Accuracy: {accuracy * 100:.2f}%")

# 6️⃣ Save model + feature names
os.makedirs("models", exist_ok=True)
with open("models/failure_model.pkl", "wb") as f:
    pickle.dump(model, f)

# Save feature names so predict.py always matches training
with open("models/feature_names.json", "w") as f:
    json.dump(features, f)

print("💾 Model saved: models/failure_model.pkl")
print(f"💾 Feature names saved: models/feature_names.json → {features}")