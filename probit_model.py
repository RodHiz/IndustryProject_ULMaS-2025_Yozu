"""
Probit model for pothole repair results in Leeds.

Outcome: ydependent = 1 if the council's recorded result for a job is PASS,
0 if it is FAIL.
Inputs:  speed limit, road length, temperature, rainfall, and speed limit
         multiplied by rainfall (a stand-in for accident risk).

Run from the repository root:
    python probit_model.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "merged_data_final.csv"
FIG_DIR = ROOT / "figures"
FIG_DIR.mkdir(exist_ok=True)

data = pd.read_csv(DATA_FILE)
y = data["ydependent"]


def build_x(df):
    """Constant, speed limit, length, temperature, rainfall, speed limit x rainfall."""
    return np.column_stack((
        np.ones(len(df)),
        df["speedLimit"],
        df["length"],
        df["temp"],
        df["precip"],
        df["speedLimit"] * df["precip"],
    ))


names = ["const", "speed limit", "length", "temp", "rainfall", "speed limit x rainfall"]

# ---- Main model: fitted on all rows ----
X = build_x(data)
result = sm.Probit(y, X).fit(disp=False)
print(result.summary(xname=names))

p_pass = result.predict(X)
accuracy = ((p_pass > 0.5) == y).mean()
baseline = y.mean()
print(f"\nShare of rows with result PASS: {baseline:.3f}")
print(f"Accuracy on the rows used to fit the model: {accuracy:.3f}")
print("(Predicting PASS for every row scores the same as the PASS share.)")

# ---- Held-out check: fit on 80% of rows, test on the other 20% ----
rng = np.random.default_rng(0)
order = rng.permutation(len(data))
cut = int(0.8 * len(data))
train, test = data.iloc[order[:cut]], data.iloc[order[cut:]]
held = sm.Probit(train["ydependent"], build_x(train)).fit(disp=False)
held_acc = ((held.predict(build_x(test)) > 0.5) == test["ydependent"]).mean()
print(f"\nHeld-out accuracy (20% of rows not used to fit): {held_acc:.3f}")
print(f"PASS share in the held-out rows: {test['ydependent'].mean():.3f}")

# ---- Plots ----
# The model predicts the chance of PASS, so 1 minus that is the chance of FAIL.
p_fail = pd.Series(1 - np.asarray(p_pass))
p_fail_smooth = p_fail.rolling(window=20, center=True).mean()

plt.figure(figsize=(8, 4))
plt.plot(p_fail_smooth.to_numpy(), label="Predicted chance of FAIL (rolling mean of 20)")
plt.xlabel("Report number (row in the data file)")
plt.ylabel("Probability")
plt.title("Predicted probability of a FAIL result")
plt.legend()
plt.tight_layout()
plt.savefig(FIG_DIR / "predicted_fail_probability.png", dpi=150)

streets = data["address1"].iloc[10:20]
plt.figure(figsize=(8, 4))
plt.bar(streets, p_fail_smooth.to_numpy()[10:20])
plt.xlabel("Street name")
plt.xticks(rotation=45, ha="right")
plt.ylabel("Predicted chance of FAIL")
plt.title("Example: ten rows from the data (repeat street names overlap)")
plt.tight_layout()
plt.savefig(FIG_DIR / "example_streets.png", dpi=150)

plt.show()
