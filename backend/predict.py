# predict.py
# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import numpy as np
import logging
import os

# Setup
app = Flask(__name__)
CORS(app, origins=["http://localhost:5173", "http://localhost:3000", "http://localhost:5000"])  # adjust as needed

logging.basicConfig(
    filename='predict.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

BASE_DIR = "."
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
SCALER_PATH = os.path.join(BASE_DIR, "scaler.pkl")
LE_ATTACK_PATH = os.path.join(BASE_DIR, "le_attack_type.pkl")
FEATURES_PATH = os.path.join(BASE_DIR, "feature_names.pkl")
# Load saved artifacts
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. Train and save before running the server.")

with open(MODEL_PATH, 'rb') as f:
    model = pickle.load(f)

with open(SCALER_PATH, 'rb') as f:
    scaler = pickle.load(f)

if os.path.exists(LE_ATTACK_PATH):
    with open(LE_ATTACK_PATH, 'rb') as f:
        le_attack = pickle.load(f)
else:
    le_attack = None

with open(FEATURES_PATH, 'rb') as f:
    feature_names = pickle.load(f)

logging.info("Loaded model and preprocessing objects successfully.")

# Helper to map UI field names to expected feature names
FIELD_ALIASES = {
    # UI -> training feature name(s)
    'packet_length': 'packet_length',
    'duration': 'duration',
    'source_port': 'source_port',
    'destination_port': 'destination_port',
    'bytes_sent': 'bytes_sent',
    'bytes_received': 'bytes_received',
    'flow_packets': 'flow_packets/s',
    'flow_packets_s': 'flow_packets/s',
    'flow_packets/s': 'flow_packets/s',
    'flow_packets_per_s': 'flow_packets/s',
    'flow_packets_s': 'flow_packets/s',
    'total_forward_packets': 'total_fwd_packets',
    'total_fwd_packets': 'total_fwd_packets',
    'total_backward_packets': 'total_bwd_packets',
    'total_bwd_packets': 'total_bwd_packets',
    'sub_flow_forward_bytes': 'sub_flow_fwd_bytes',
    'sub_flow_fwd_bytes': 'sub_flow_fwd_bytes',
    'sub_flow_backward_bytes': 'sub_flow_bwd_bytes',
    'sub_flow_bwd_bytes': 'sub_flow_bwd_bytes',
    'attack_type': 'attack_type'
}

def map_input_to_feature(key):
    """Map various incoming keys to the canonical training feature name."""
    if key in FIELD_ALIASES:
        return FIELD_ALIASES[key]
    # try normalized variants
    k = key.lower().strip().replace(" ", "_").replace("-", "_")
    return FIELD_ALIASES.get(k, k)


def preprocess_input(data_dict):
    """
    Build a feature vector in the same order as feature_names.
    Handles missing and extra fields gracefully.
    """
    import pandas as pd

    expected_features = feature_names  # Loaded from feature_names.pkl

    # Map UI keys to canonical training feature names
    mapped_data = {}
    for key, val in data_dict.items():
        canonical = map_input_to_feature(key)
        mapped_data[canonical] = val

    # 🔧 Create DataFrame only with columns used in training
    df = pd.DataFrame([{f: mapped_data.get(f, 0.0) for f in expected_features}])

    # Convert all values to float safely
    for col in df.columns:
        try:
            df[col] = df[col].astype(float)
        except ValueError:
            df[col] = 0.0

    # ✅ Handle attack_type (frontend should not send it, but if it does)
    if 'attack_type' in data_dict and le_attack is not None:
        try:
            encoded = le_attack.transform([data_dict['attack_type']])[0]
        except Exception:
            encoded = 0
        if 'attack_type' in df.columns:
            df['attack_type'] = encoded

    # ✅ Reindex columns to match training order exactly
    df = df.reindex(columns=expected_features, fill_value=0.0)

    # ✅ Scale safely
    try:
        X_scaled = scaler.transform(df)
    except Exception as e:
        print("⚠️ Warning during scaling:", e)
        X_scaled = df.values  # fallback

    print("📋 Final input columns:", list(df.columns))
    print("📊 Final input shape:", X_scaled.shape)

    return X_scaled


@app.route('/', methods=['GET'])
def home():
    return jsonify({'status': 'up', 'message': 'Cyber Attack Predictor running'})

@app.route('/predict', methods=['POST'])
def predict():
    logging.info("Received request to /predict")
    try:
        data = request.get_json(force=True)
        logging.info(f"Request JSON: {data}")
        print("📥 Incoming JSON keys:", list(data.keys()))


        X = preprocess_input(data)

        logging.info(f"Processed features (scaled): {X.tolist()}")

        pred = model.predict(X)
        print("🧠 Prediction result:", pred)


        # Decode prediction if label encoder exists
        if le_attack is not None:
            try:
                pred_label = le_attack.inverse_transform([int(pred[0])])[0]
            except Exception as e:
                logging.warning(f"Label decoding failed: {e}")
                pred_label = str(pred[0])
        else:
            pred_label = str(pred[0])

        # Determine type: normal or attack
        if pred_label.lower() == "normal":
            attack_status = "Safe / Normal Traffic"
        else:
            attack_status = "Attack Detected (" + pred_label + ")"

        # Probability (optional)
        probability = None
        if hasattr(model, 'predict_proba'):
            try:
                probability = float(np.max(model.predict_proba(X)))
            except Exception as e:
                logging.warning("predict_proba failed: " + str(e))
                probability = None

        response = {
            'prediction': pred_label,
            'type': attack_status,
        }

        if probability is not None:
            response['probability'] = round(probability, 4)

        logging.info(f"Prediction response: {response}")
        return jsonify(response)

    except Exception as e:
        import traceback
        logging.exception("Error during prediction")
        print("❌ Backend error traceback:")
        print(traceback.format_exc())  # This prints the full error in the terminal
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("Starting Flask server...")
    app.run(host='0.0.0.0', port=5002, debug=False)
