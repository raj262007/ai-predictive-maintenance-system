import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import pickle
import os

# dataset load
data = pd.read_csv("data/machine_data.csv")

# features and target
X = data[["temperature","vibration","pressure","runtime_hours"]]
y = data["failure"]

# train test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# model training
model = RandomForestClassifier()
model.fit(X_train, y_train)

# accuracy
accuracy = model.score(X_test, y_test)
print("Model Accuracy:", accuracy)

# create models folder
os.makedirs("models", exist_ok=True)

# save model
with open("models/failure_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Model saved successfully")