import os
import sqlite3
import joblib
from flask import Flask, request, jsonify

app = Flask(__name__)
DB_FILE = "predictions.db"

# 1. Load the pre-trained machine learning engine
MODEL_PATH = "phishing_email_classifier.joblib"
model = joblib.load(MODEL_PATH)

# 2. Automatically set up the SQLite database to store user logs
def init_db():
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email_text TEXT NOT NULL,
                prediction TEXT NOT NULL,
                confidence REAL NOT NULL
            )
        """)
        conn.commit()

init_db()

# 3. Create the API route for your mobile app to call
@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()
    if not data or "text" not in data:
        return jsonify({"error": "Missing email text content"}), 400
    
    email_text = data["text"]
    
    # Run inference math using our verified model
    pred = model.predict([email_text])[0]
    prob = model.predict_proba([email_text])[0]
    
    # Translate numeric 1 or 0 into clean human terms
    result_text = "Phishing" if pred == 1 else "Legitimate"
    confidence_score = round(max(prob) * 100, 1)
    
    # Save results to the database for historical lookups
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO history (email_text, prediction, confidence) VALUES (?, ?, ?)",
            (email_text, result_text, confidence_score)
        )
        conn.commit()
        
    return jsonify({
        "status": "success",
        "prediction": result_text,
        "confidence": f"{confidence_score}%"
    })

# 4. Route to view prediction logs in the app history window
@app.route("/history", methods=["GET"])
def get_history():
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, email_text, prediction, confidence FROM history ORDER BY id DESC")
        rows = cursor.fetchall()
        
    history_list = []
    for row in rows:
        history_list.append({
            "id": row[0],
            "text": row[1],
            "prediction": row[2],
            "confidence": f"{row[3]}%"
        })
    return jsonify(history_list)

if __name__ == "__main__":
    # Runs on port 5001 to sync cleanly with your app configuration
    app.run(host="127.0.0.1", port=5001, debug=True)
