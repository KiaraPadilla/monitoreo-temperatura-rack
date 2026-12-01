from pathlib import Path

import pytest
from fastapi.testclient import TestClient

RAIZ = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.skipif(
    not (RAIZ / "chatbot_ia" / "tickets.py").exists(),
    reason="chatbot_ia/tickets.py de Persona B todavia no esta en esta rama",
)

APROBADOR = "encargado-demo"


@pytest.fixture()
def api(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("UMBRAL_C", "30")
    from servicio_iot.app import integracion
    from servicio_iot.app.main import app

    integracion.cargar()
    import tickets

    fichas = tmp_path / "fichas.csv"
    fichas.write_text(
        "equipo_id,ubicacion,cola_atencion\nRACK-01,LAB-02,Soporte de infraestructura\n",
        encoding="utf-8")
    monkeypatch.setattr(tickets, "RUTA_TICKETS", tmp_path / "tickets.csv")
    monkeypatch.setattr(tickets, "RUTA_EXCEPCIONES", tmp_path / "excepciones.csv")
    monkeypatch.setattr(tickets, "RUTA_FICHAS", fichas)
    return TestClient(app), tmp_path


def _payload(equipo="RACK-01", incidente="INC-001", temp=31.2):
    return {"equipo_id": equipo, "incidente_id": incidente, "temperatura_c": temp,
            "resumen": f"{equipo} reporta {temp} C, sobre el umbral de 30 C.",
            "cola_atencion": "Soporte de infraestructura"}


def _lectura(client, equipo="RACK-01", temp=31.2):
    return client.post("/lecturas", json={"equipo_id": equipo, "temperatura_c": temp}).json()


def test_p02_lectura_alerta_incidente_y_ticket_con_aprobacion(api):
    client, tmp = api
    assert _lectura(client)["incidente_id"] == "INC-001"
    r = client.post("/tickets", json={"payload": _payload(), "aprobado_por": APROBADOR})
    assert r.status_code == 200
    cuerpo = r.json()
    assert cuerpo["estado"] == "CREADO" and cuerpo["ticket_id"] == "TCK-001"
    assert cuerpo["incidente_id"] == "INC-001"
    fila = (tmp / "tickets.csv").read_text(encoding="utf-8")
    assert "TCK-001" in fila and "RACK-01" in fila and APROBADOR in fila


def test_sin_aprobacion_no_crea_ticket(api):
    client, tmp = api
    _lectura(client)
    for aprobado in ("", "   "):
        r = client.post("/tickets", json={"payload": _payload(), "aprobado_por": aprobado})
        assert r.status_code == 403
    r = client.post("/tickets", json={"payload": _payload()})
    assert r.status_code == 403
    assert not (tmp / "tickets.csv").exists()


def test_payload_con_campo_extra_se_rechaza(api):
    client, _ = api
    _lectura(client)
    malo = {**_payload(), "extra": "no permitido"}
    r = client.post("/tickets", json={"payload": malo, "aprobado_por": APROBADOR})
    assert r.status_code == 422


def test_incidente_inexistente_devuelve_404(api):
    client, _ = api
    r = client.post("/tickets", json={"payload": _payload(), "aprobado_por": APROBADOR})
    assert r.status_code == 404


def test_equipo_distinto_al_del_incidente_devuelve_409(api):
    client, _ = api
    _lectura(client, equipo="RACK-01")
    r = client.post("/tickets", json={"payload": _payload(equipo="RACK-02"),
                                      "aprobado_por": APROBADOR})
    assert r.status_code == 409


def test_p03_equipo_sin_ficha_va_a_revision_y_no_crea_ticket(api):
    client, tmp = api
    assert _lectura(client, equipo="RACK-99")["incidente_id"] == "INC-001"
    r = client.post("/tickets", json={"payload": _payload(equipo="RACK-99"),
                                      "aprobado_por": APROBADOR})
    assert r.status_code == 200
    assert r.json()["estado"] == "REVISION" and r.json()["motivo"] == "FICHA_NO_ENCONTRADA"
    assert not (tmp / "tickets.csv").exists()
    assert "FICHA_NO_ENCONTRADA" in (tmp / "excepciones.csv").read_text(encoding="utf-8")
