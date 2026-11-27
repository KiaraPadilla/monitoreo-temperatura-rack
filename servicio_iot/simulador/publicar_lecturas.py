"""Publica las 5 lecturas de prueba al servicio (HTTP)."""
import json
import os
import urllib.request

API_URL = os.getenv("API_URL", "http://localhost:8000")

with open("data/lecturas_prueba.json", encoding="utf-8") as f:
    lecturas = json.load(f)

for lec in lecturas:
    req = urllib.request.Request(
        f"{API_URL}/lecturas",
        data=json.dumps(lec).encode(),
        headers={"Content-Type": "application/json"},
    )
    print(urllib.request.urlopen(req).read().decode())
