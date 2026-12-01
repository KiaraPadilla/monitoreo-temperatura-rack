"""Valida la IaC (iac/rack-monitor.yaml) sin necesitar un clúster. Sale con código 1 si falla."""
import sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
MANIFIESTO = RAIZ / "iac" / "rack-monitor.yaml"
errores = []


def verificar(condicion, mensaje):
    print(("OK    " if condicion else "FALLA ") + mensaje)
    if not condicion:
        errores.append(mensaje)


def umbral_de_env_example():
    for linea in (RAIZ / ".env.example").read_text(encoding="utf-8").splitlines():
        if linea.startswith("UMBRAL_C="):
            return linea.split("=", 1)[1].strip()
    return None


docs = [d for d in yaml.safe_load_all(MANIFIESTO.read_text(encoding="utf-8")) if d]
por_tipo = {d["kind"]: d for d in docs}
verificar({"ConfigMap", "Deployment", "Service"} <= set(por_tipo),
          "define ConfigMap, Deployment y Service")

umbral_iac = por_tipo["ConfigMap"]["data"].get("UMBRAL_C")
verificar(umbral_iac is not None and umbral_iac == umbral_de_env_example(),
          f"UMBRAL_C de la IaC ({umbral_iac}) coincide con .env.example")

contenedor = por_tipo["Deployment"]["spec"]["template"]["spec"]["containers"][0]
imagen = contenedor["image"]
verificar(":" in imagen and not imagen.endswith(":latest"), f"imagen con etiqueta fija ({imagen})")
verificar("limits" in contenedor.get("resources", {}), "define límites de recursos")
verificar("readinessProbe" in contenedor, "define readinessProbe")
verificar(contenedor["ports"][0]["containerPort"] == 8000, "expone el puerto 8000")

if errores:
    print(f"\nIaC invalida: {len(errores)} control(es) fallaron")
    sys.exit(1)
print("\nIaC valida")