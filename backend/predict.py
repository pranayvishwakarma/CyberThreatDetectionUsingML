
# predict.py

from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import pandas as pd
import numpy as np

app = Flask(__name__)
CORS(app)

# Load trained files
model = pickle.load(open("model.pkl", "rb"))
scaler = pickle.load(open("scaler.pkl", "rb"))
features = pickle.load(open("features.pkl", "rb"))

# ================= NORMAL SAFETY OVERRIDE =================

def is_safe_pattern(data):
    flow_rate = float(data.get("flow_packets", 0))
    bytes_sent = float(data.get("bytes_sent", 0))
    bytes_received = float(data.get("bytes_received", 0))

    # Typical normal traffic behaviour
    if flow_rate < 100 and abs(bytes_sent - bytes_received) < 5000:
        return True
    return False


# ================= RULE ENGINE =================

def determine_attack_type(data):
    flow_rate = float(data.get("flow_packets", 0))
    bytes_sent = float(data.get("bytes_sent", 0))
    bytes_received = float(data.get("bytes_received", 0))
    dst_port = int(data.get("destination_port", 0))

    if flow_rate > 3000 and bytes_received < 500:
        return "DDoS"
    if dst_port in [21, 22, 23] and flow_rate > 50:
        return "Brute Force"
    if bytes_sent > 40000 and bytes_received > 30000:
        return "Ransomware"

    return "Suspicious Activity"


# ================= PREPROCESS =================

def preprocess_input(data_dict):
    df = pd.DataFrame([data_dict])

    for col in features:
        if col not in df.columns:
            df[col] = 0

    df = df[features]
    df = df.apply(pd.to_numeric, errors='coerce').fillna(0)

    df_scaled = scaler.transform(df)
    return df_scaled

def validate_inputs(data):
    try:
        if float(data.get("packet_length", 0)) <= 0:
            return "Packet Length must be greater than 0"

        if float(data.get("flow_packets", 0)) < 0:
            return "Flow Packets/s cannot be negative"

        if int(data.get("source_port", 0)) > 65535 or int(data.get("destination_port", 0)) > 65535:
            return "Port number must be between 0 and 65535"

        if float(data.get("bytes_sent", 0)) < 0 or float(data.get("bytes_received", 0)) < 0:
            return "Bytes values cannot be negative"

        # All zero check
        if all(float(v) == 0 for v in data.values()):
            return "All fields cannot be zero"

        return None
    except:
        return "Invalid data format"



# ================= PREDICT API =================

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()

        error = validate_inputs(data)
        if error:
            print("INVALID INPUT:", error)
            return jsonify({
            "prediction": "INVALID INPUT",
            "message": error
    }), 400

        print("RAW INPUT DATA:", data)

        X = preprocess_input(data)
        attack_probability = model.predict_proba(X)[0][1]

        print("Model Attack Probability:", round(float(attack_probability), 4))

        THRESHOLD = 0.65

        # ================= SAFE OVERRIDE =================
        if is_safe_pattern(data):
            print("SAFE")

            response = {
                "prediction": "SAFE",
                "attack_type": "None",
                "severity": "None",
                "confidence": round(float(1 - attack_probability), 2)
            }

            print("RESPONSE:", response)
            return jsonify(response)

        # ================= ATTACK LOGIC =================
        if attack_probability >= THRESHOLD:
            attack_type = determine_attack_type(data)

            if attack_type == "Suspicious Activity":
                attack_type = "Unknown Threat Pattern"

            severity = "HIGH" if attack_type == "DDoS" else "MEDIUM"

            response = {
                "prediction": "ATTACK DETECTED",
                "attack_type": attack_type,
                "severity": severity,
                "confidence": round(float(attack_probability), 2)
            }

            print("ATTACK IDENTIFIED")
            print("RESPONSE:", response)
            return jsonify(response)

        # ================= FINAL SAFE FALLBACK =================
        response = {
            "prediction": "SAFE",
            "attack_type": "None",
            "severity": "None",
            "confidence": round(float(1 - attack_probability), 2)
        }

        print("SAFE FALLBACK USED")
        print("RESPONSE:", response)
        return jsonify(response)

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(port=5002)
