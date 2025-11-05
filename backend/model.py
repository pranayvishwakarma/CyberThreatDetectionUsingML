# model.py
# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.svm import SVC
from sklearn.metrics import classification_report, roc_auc_score
from imblearn.over_sampling import SMOTE
import pickle
import os

RND = 42
DATA_PATH = "data/cyberfeddefender_dataset.csv"

def load_and_preprocess(csv_path):
    df = pd.read_csv(csv_path)

    # normalize column names
    df.columns = df.columns.str.lower().str.replace(' ', '_')

    # drop timestamp and IPs and other unnecessary raw columns
    insignificant_columns = ['timestamp', 'source_ip', 'destination_ip', 'flow_bytes/s']
    for c in insignificant_columns:
        if c in df.columns:
            df.drop(columns=[c], inplace=True)

    # ✨ Encode 'attack_type' if it exists
    if 'attack_type' in df.columns:
        le_attack = LabelEncoder()
        df['attack_type'] = le_attack.fit_transform(df['attack_type'].astype(str))
    else:
        le_attack = None

    continuous_features = [
        'packet_length', 'source_port', 'destination_port', 'bytes_sent', 'bytes_received',
        'flow_packets/s', 'avg_packet_size', 'total_fwd_packets', 'total_bwd_packets',
        'fwd_header_length', 'bwd_header_length', 'sub_flow_fwd_bytes', 'sub_flow_bwd_bytes'
    ]

    continuous_features = [c for c in continuous_features if c in df.columns]

    scaler = StandardScaler()
    if continuous_features:
        df[continuous_features] = scaler.fit_transform(df[continuous_features])

    cols_to_drop = ["inbound", "protocol", "bwd_header_length", "fwd_header_length", "flags", "avg_packet_size"]
    cols_to_drop = [c for c in cols_to_drop if c in df.columns]
    if cols_to_drop:
        df = df.drop(columns=cols_to_drop)

    if 'label' not in df.columns:
        raise ValueError("Target column 'label' not found in dataset")

    X = df.drop(columns=['label'])
    y = df['label']

    feature_names = X.columns.tolist()

    return X, y, scaler, le_attack, feature_names


def train_and_save():
    print("Loading and preprocessing dataset...")
    X, y, scaler, le_attack, feature_names = load_and_preprocess(DATA_PATH)

    # split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=RND)

    print(f"Training samples: {len(X_train)}, Test samples: {len(X_test)}")

    # handle class imbalance
    smote = SMOTE(random_state=RND)
    X_res, y_res = smote.fit_resample(X_train, y_train)

    print("Resampled training shape:", X_res.shape, y_res.shape)

    svc = SVC(kernel='poly', C=10, degree=3, gamma='auto', probability=True,
              class_weight='balanced', random_state=RND)
    svc.fit(X_res, y_res)

    y_pred = svc.predict(X_test)
    if hasattr(svc, "predict_proba"):
        y_prob = svc.predict_proba(X_test)[:, 1]
    else:
        y_prob = None

    print("Classification Report:\n", classification_report(y_test, y_pred))
    if y_prob is not None:
        try:
            auc = roc_auc_score(y_test, y_prob)
            print("AUC-ROC:", auc)
        except Exception as e:
            print("Could not compute AUC-ROC:", e)

    # --- Saving section ---
    out_dir = "."
    print("Saving model and scaler to:", os.path.abspath(out_dir))

    with open(os.path.join(out_dir, 'model.pkl'), 'wb') as f:
        pickle.dump(svc, f)
    print("✅ Model saved as model.pkl")

    with open(os.path.join(out_dir, 'scaler.pkl'), 'wb') as f:
        pickle.dump(scaler, f)
    print("✅ Scaler saved as scaler.pkl")

    # ✨ Save LabelEncoder if it was created
    if le_attack is not None:
        with open(os.path.join(out_dir, 'le_attack_type.pkl'), 'wb') as f:
            pickle.dump(le_attack, f)
        print("✅ LabelEncoder saved as le_attack_type.pkl")

    # Save feature names
    with open('feature_names.pkl', 'wb') as f:
        pickle.dump(feature_names, f)
    print("✅ Feature names saved as feature_names.pkl")


if __name__ == "__main__":
    try:
        print("🚀 Starting training and saving process...")
        train_and_save()
        print("🎉 Done! Model, Scaler, LabelEncoder, and feature names are saved.")
    except Exception as e:
        print("❌ ERROR OCCURRED:")
        import traceback
        traceback.print_exc()
