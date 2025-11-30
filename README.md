Cyber Threat Detection Using Machine Learning

A Machine Learning–powered system to detect cyber threats in network traffic using a Random Forest classifier and a web interface built with React.js and Flask.

Overview

This project focuses on detecting cyber threats using machine learning techniques. By analyzing network traffic data, the system predicts whether the traffic is SAFE or ATTACK, and further identifies attack types such as:

DDoS

Brute Force

Ransomware

The dataset includes various network attributes such as packet length, duration, flow rate, bytes sent/received, and port details.
The model is integrated with a Flask backend API and a React frontend UI for near real-time predictions.

Problem Statement

With the rise of complex cyber-attacks, manual monitoring is inefficient and slow.
This project automates threat detection by:

Analyzing network traffic using ML

Identifying malicious patterns

Reducing manual effort and error

Improving overall network security

 Dataset Description

Dataset Name: cyberfeddefender_dataset.csv
Location: /backend/data/

Each row represents a network traffic entry with features such as:

Timestamp

Source_IP, Destination_IP

Protocol

Packet_Length

Bytes_Sent / Bytes_Received

Flow_Packets/s, Flow_Bytes/s

Ports (Source/Destination)

Attack_Type (Normal, DDoS, Ransomware)

Label (0 = Normal, 1 = Attack)

Steps Involved
1️.Data Preprocessing

Cleaned raw dataset

Removed irrelevant columns

Scaled continuous features

Encoded categorical variables

2️. Exploratory Data Analysis

Distribution plots

Correlation heatmaps

Analysis of attack behavior patterns

3️. Model Development

Tested multiple ML models:
✔ Random Forest
✔ Decision Tree
✔ SVM
✔ XGBoost

Final Model Used: Random Forest

Applied SMOTE to handle class imbalance

Evaluated using:

Accuracy

Precision

Recall

F1-Score

4️. Model Deployment

Model (model.pkl) and scaler (scaler.pkl) are loaded inside the Flask API

Prediction happens through a POST request to /predict

React frontend displays results instantly

Note: Docker is NOT used in this project.
All deployment happens locally using Python + Node.js.

Project Structure
cyber-threat-detection/
│
├── frontend/      → React.js UI
├── backend/       → Flask API + ML model
│   ├── data/
│   ├── model.py
│   ├── predict.py
│   ├── model.pkl
│   ├── scaler.pkl
│   └── features.pkl
└── README.md

Frontend (React.js)
✔ Functionality

Input network parameters

Send API request to backend

Display prediction, confidence, attack type, severity

Color-coded results (Green = SAFE, Red = ATTACK)

✔ Technologies Used

React.js

Axios

HTML5, CSS3

Vite (Development server)

▶ Frontend Setup
cd frontend
npm install
npm run dev


Frontend runs at:
 http://localhost:5173

 Backend (Flask + ML Model)
✔ Functionality

Load ML model

Preprocess input

Predict SAFE/ATTACK

Identify attack type using rule engine

Return JSON response

✔ Technologies Used

Python 3.x

Flask

Pandas

NumPy

Scikit-learn

Imbalanced-learn (SMOTE)

Pickle

▶ Backend Setup
cd backend
pip install -r requirements.txt
python predict.py


Backend runs at:
 http://localhost:5002/predict

▶ Testing API (Example using curl)
curl -X POST http://localhost:5002/predict -H "Content-Type: application/json" -d {
    "packet_length": 200,
    "duration": 10,
    "bytes_sent": 3000,
    "bytes_received": 2000,
    "flow_packets": 50
}

Screenshots



✔ Model training process

![alt text](image.png)

✔ Flask server running

![alt text](image-1.png)

✔ Prediction result

![alt text](image-2.png)

✔ UI input form

![alt text](image-3.png)

✔ SAFE prediction example

![alt text](image-4.png)

✔ ATTACK prediction example

![alt text](image-5.png)

✔ Error handling

![alt text](image-6.png)

Future Enhancements

Improved UI/UX in React

Higher accuracy with deep learning models

Real-time packet capturing

Integration with intrusion prevention systems

Cloud deployment

Visualization dashboards






