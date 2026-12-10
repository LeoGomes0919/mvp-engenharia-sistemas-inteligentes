import hashlib

import pandas as pd
import pytest
from sklearn.metrics import accuracy_score, f1_score, recall_score

from app import BASE, FIELDS, app, model

FILE = BASE / "artefatos/teste.csv"
LABELS = ["Cammeo", "Osmancik"]
SAMPLE = dict(zip(FIELDS, [15231, 525.579, 229.75, 85.094, .92888, 15617, .5729]))


def test_performance():
    assert hashlib.sha256(FILE.read_bytes()).hexdigest() == (
        "31d71947e6df066fb8eb067a41c79f423fdf4c3fbbd4b5a3543204c99cb43541"
    )
    data = pd.read_csv(FILE)
    y = data["Class"]
    pred = model.predict(data[FIELDS])
    assert set(pred) == set(LABELS)
    assert accuracy_score(y, pred) >= 0.90
    assert f1_score(y, pred, average="macro") >= 0.90
    for label, score in zip(LABELS, recall_score(y, pred, labels=LABELS, average=None)):
        assert score >= 0.85, f"Recall de {label} insuficiente ({score:.4f})"


def test_page_and_prediction():
    client = app.test_client()
    assert client.get("/").status_code == 200
    response = client.post("/api/classificar", json=SAMPLE)
    assert response.status_code == 200
    assert response.json == {"variedade": "Cammeo"}


@pytest.mark.parametrize("data", [
    {}, [], SAMPLE | {"Area": True}, SAMPLE | {"Extent": 1.2},
    SAMPLE | {"Area": 18000}, SAMPLE | {"extra": 1}, SAMPLE | {"Perimeter": "abc"},
])
def test_invalid_input(data):
    assert app.test_client().post("/api/classificar", json=data).status_code == 400
