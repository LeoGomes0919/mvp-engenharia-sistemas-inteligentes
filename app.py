from pathlib import Path
import joblib
import pandas as pd
from flask import Flask, request

BASE = Path(__file__).resolve().parent
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096
model = joblib.load(BASE / "artefatos/modelo.joblib")
FIELDS = ["Area", "Perimeter", "Major_Axis_Length", "Minor_Axis_Length",
          "Eccentricity", "Convex_Area", "Extent"]


def valid(data):
    if not isinstance(data, dict) or set(data) != set(FIELDS):
        return False
    if not all(type(v) in (int, float) and 0 < v <= 1_000_000 for v in data.values()):
        return False
    return (data["Area"] <= data["Convex_Area"]
            and all(int(data[k]) == data[k] for k in ("Area", "Convex_Area"))
            and data["Major_Axis_Length"] >= data["Minor_Axis_Length"]
            and data["Extent"] <= 1 and data["Eccentricity"] < 1)


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.post("/api/classificar")
def predict():
    data = request.get_json(silent=True)
    if not valid(data):
        return {"erro": "Confira os valores, a ordem dos eixos e as áreas. A área convexa deve ser igual ou maior que a área."}, 400
    row = pd.DataFrame([data], columns=FIELDS)
    return {"variedade": str(model.predict(row)[0])}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050)
