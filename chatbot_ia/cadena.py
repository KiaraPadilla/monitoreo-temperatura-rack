"""Cadena de 3 pasos: extraer/resumir -> clasificar -> accion sugerida."""
from esquema_ticket import TicketPayload
from llm import llamar_llm, cargar_prompt, extraer_json
from tickets import buscar_ficha, motivo_ficha


def paso1_extraer(transcripcion: str, equipo_hint: str, version: str = "v2_few_shot.txt"):
    ficha = buscar_ficha(equipo_hint) if equipo_hint else None
    if motivo_ficha(ficha):        # no encontrada o incompleta: no se usa
        ficha = None
    cola = ficha["cola_atencion"] if ficha else "SIN_FICHA"
    salida = extraer_json(llamar_llm(cargar_prompt(version, transcripcion, cola)))
    return salida, ficha


def paso2_clasificar(resumen: str, temperatura_c: float) -> str:
    p = ("Clasifica el incidente en UNA palabra: CRITICO, ADVERTENCIA o NORMAL.\n"
         "Criterio: CRITICO si supera 30 C; ADVERTENCIA si esta entre 28 y 30; NORMAL si menos de 28.\n"
         f"###INCIDENTE###\n{resumen} (temperatura: {temperatura_c} C)\n###FIN###")
    return llamar_llm(p).strip().upper()


def paso3_accion(resumen: str, clasificacion: str, cola: str) -> str:
    p = ("Sugiere en UNA frase la accion inmediata para el equipo de soporte.\n"
         f"###INCIDENTE###\n{resumen}\nSeveridad: {clasificacion}\nCola: {cola}\n###FIN###")
    return llamar_llm(p).strip()


def procesar(transcripcion: str, incidente_id: str, equipo_hint: str):
    """Devuelve (payload_validado, clasificacion, accion, ficha)."""
    bruto, ficha = paso1_extraer(transcripcion, equipo_hint)
    if ficha:                      # la cola sale de la ficha, no de la IA
        bruto["cola_atencion"] = ficha["cola_atencion"]
    bruto["incidente_id"] = incidente_id
    payload = TicketPayload(**bruto)
    clasif = paso2_clasificar(payload.resumen, payload.temperatura_c)
    accion = paso3_accion(payload.resumen, clasif, payload.cola_atencion)
    return payload, clasif, accion, ficha
