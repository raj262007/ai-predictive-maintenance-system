import pickle

with open("models/failure_model.pkl", "rb") as f:
    model = pickle.load(f)

prediction = model.predict([[70,0.5,35,115]])
print("Prediction:", prediction)

