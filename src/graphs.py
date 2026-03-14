import pandas as pd
import matplotlib.pyplot as plt

data = pd.read_csv("data/machine_data.csv")

# temperature vs failure
plt.scatter(data["temperature"], data["failure"])
plt.xlabel("Temperature")
plt.ylabel("Failure")
plt.title("Temperature vs Machine Failure")

plt.savefig("static/temp_failure.png")
plt.close()

# vibration vs failure
plt.scatter(data["vibration"], data["failure"])
plt.xlabel("Vibration")
plt.ylabel("Failure")
plt.title("Vibration vs Machine Failure")

plt.savefig("static/vibration_failure.png")
plt.close()

print("Graphs created")