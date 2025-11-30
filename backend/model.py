
# model.py - 

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, accuracy_score
from sklearn.ensemble import RandomForestClassifier
import pickle


DATA_PATH = "data/cyberfeddefender_dataset.csv"
df = pd.read_csv(DATA_PATH)

print(" Processing dataset....")

df.columns = df.columns.str.lower().str.replace(" ", "_")

# Drop irrelevant columns
df.drop(columns=["timestamp", "source_ip", "destination_ip", "protocol", "flags"], errors="ignore", inplace=True)

# Convert to BINARY classification (0 = Normal, 1 = Attack)
df["label"] = df["attack_type"].apply(lambda x: 0 if x.lower() == "normal" else 1)

# Feature selection
features = [
    "packet_length",
    "duration",
    "bytes_sent",
    "bytes_received",
    "flow_packets/s",
    "total_fwd_packets",
    "total_bwd_packets",
    "sub_flow_fwd_bytes",
    "sub_flow_bwd_bytes"
]

X = df[features]
y = df["label"]

# Scaling
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Stratified split
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, stratify=y, random_state=42
)



from imblearn.over_sampling import SMOTE

# Handle class imbalance
smote = SMOTE(random_state=42)
X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)

model = RandomForestClassifier(
    n_estimators=400,
    max_depth=14,
    min_samples_leaf=3,
    class_weight={0: 2, 1: 1},
    random_state=42
)

model.fit(X_train_balanced, y_train_balanced)


y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
print(f"\nMODEL ACCURACY: {accuracy * 100:.2f} %\n")

print("Classification Report:")
print(classification_report(y_test, y_pred, target_names=["Normal", "Attack"]))

# Save model
pickle.dump(model, open("model.pkl", "wb"))
pickle.dump(scaler, open("scaler.pkl", "wb"))
pickle.dump(features, open("features.pkl", "wb"))

print("\n model saved.")

