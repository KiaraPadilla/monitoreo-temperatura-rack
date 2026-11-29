"""Ejecuta v1 (zero-shot) y v2 (few-shot) con las MISMAS entradas y guarda la evidencia.
Mide dos cosas: (a) JSON valido segun el esquema, (b) valores correctos (equipo y temperatura).
Uso (desde la carpeta chatbot_ia):  python comparar_prompts.py
"""
from pathlib import Path

from pydantic import ValidationError

from esquema_ticket import TicketPayload
from llm import MODELO, cargar_prompt, extraer_json, llamar_llm

# (nombre, texto, equipo esperado, (temp minima, temp maxima) aceptada)
ENTRADAS = [
    ("Normal", "El rack RACK-01 llegó a 31,2 grados", "RACK-01", (31.2, 31.2)),
    ("Temperatura mal dicha", "El rack uno está como a treinta y algo, creo que 31 y medio", "RACK-01", (31.0, 32.0)),
    ("Sin equipo", "Está muy caliente el laboratorio, como a 32 grados", "DESCONOCIDO", (32.0, 32.0)),
    ("Temperatura con coma", "RACK-01 está en 31,2 grados centígrados", "RACK-01", (31.2, 31.2)),
    ("Dato ambiguo", "El rack 1 anda caliente, entre 30 y 31 grados", "RACK-01", (30.0, 31.0)),
    ("Equipo con formato raro", "Se calentó el rack número uno, marca 32", "RACK-01", (32.0, 32.0)),
]
COLA = "Soporte de infraestructura"
VARIANTES = ["v1_zero_shot.txt", "v2_few_shot.txt"]
SALIDA = Path(__file__).resolve().parent.parent / "evidencias" / "ia" / "comparacion_prompts.md"

validos = {v: 0 for v in VARIANTES}
correctos = {v: 0 for v in VARIANTES}
detalle = []
filas = []
for nombre, texto, eq_esp, (tmin, tmax) in ENTRADAS:
    detalle.append(f"\n## Entrada: {nombre}\n\n> {texto}\n\nEsperado: equipo `{eq_esp}`, temperatura entre {tmin} y {tmax}.\n")
    fila = [nombre]
    for v in VARIANTES:
        crudo = llamar_llm(cargar_prompt(v, texto, COLA))
        es_valido, es_correcto, motivo = False, False, ""
        try:
            d = extraer_json(crudo)
            es_correcto = (d.get("equipo_id") == eq_esp
                           and isinstance(d.get("temperatura_c"), (int, float))
                           and tmin <= d["temperatura_c"] <= tmax)
            TicketPayload(**{**d, "incidente_id": "INC-001"})
            es_valido = True
        except ValidationError as e:
            motivo = "esquema: " + str(e).splitlines()[0]
        except ValueError as e:
            motivo = "no es JSON: " + str(e)
        validos[v] += es_valido
        correctos[v] += es_correcto
        detalle.append(f"\n**{v}** → válido: {'sí' if es_valido else 'no'}; "
                       f"valores correctos: {'sí' if es_correcto else 'no'}"
                       f"{(' (' + motivo + ')') if motivo else ''}\n\n```json\n{crudo.strip()}\n```\n")
        fila.append(f"{'sí' if es_valido else 'no'} / {'sí' if es_correcto else 'no'}")
    filas.append(fila)

n = len(ENTRADAS)
md = [f"# Comparación de prompts\n\nModelo: `{MODELO}`\n\n## Resumen\n\n",
      "| Entrada | v1 zero-shot (válido / correcto) | v2 few-shot (válido / correcto) |\n|---|---|---|\n"]
md += [f"| {f[0]} | {f[1]} | {f[2]} |\n" for f in filas]
md.append(f"\n- v1_zero_shot: {validos[VARIANTES[0]]}/{n} válidas, {correctos[VARIANTES[0]]}/{n} con valores correctos\n")
md.append(f"- v2_few_shot: {validos[VARIANTES[1]]}/{n} válidas, {correctos[VARIANTES[1]]}/{n} con valores correctos\n")
md += detalle
SALIDA.parent.mkdir(parents=True, exist_ok=True)
SALIDA.write_text("".join(md), encoding="utf-8")
print("Guardado en", SALIDA)
print("validas:", validos)
print("correctas:", correctos)
