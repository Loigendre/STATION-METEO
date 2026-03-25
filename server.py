from flask import Flask, jsonify
from flask_cors import CORS
import pandas as pd
import os

app = Flask(__name__)
CORS(app)

# ✅ Remplace par le chemin absolu si nécessaire
CSV_PATH = os.path.join(os.path.dirname(__file__), "ReceiverLocalBT.csv")

@app.route("/latest")
def latest():
    """Retourne la dernière ligne du fichier CSV (données en temps réel)"""
    try:
        df = pd.read_csv(CSV_PATH)
        last = df.iloc[-1]
        return jsonify({
            "timestamp": last["Timestamp"],
            "temperature": round(last["Temperature (C)"], 2),
            "humidity": round(last["Humidity (%)"], 2),
            "pressure": round(last["Pressure (hPa)"], 2)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/history/<int:lines>")
def history(lines):
    """Retourne les N dernières lignes du CSV pour affichage dans les graphiques"""
    try:
        df = pd.read_csv(CSV_PATH)
        df = df.tail(lines)
        return jsonify({
            "timestamps": df["Timestamp"].tolist(),
            "temperature": df["Temperature (C)"].round(2).tolist(),
            "humidity": df["Humidity (%)"].round(2).tolist(),
            "pressure": df["Pressure (hPa)"].round(2).tolist()
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Pas besoin de app.run() ici si tu utilises waitress ou gunicorn
# Exemple pour développement :
if __name__ == "__main__":
    app.run(debug=True)
