# Contrato entre componentes

## IDs
| Dato | Formato | Ejemplo |
|---|---|---|
| Equipo | RACK-NN | RACK-01 |
| Lectura | LEC-NNN | LEC-005 |
| Incidente | INC-NNN | INC-001 |
| Ticket | TCK-NNN | TCK-001 |

Fechas en ISO 8601 con zona horaria: `2026-12-01T10:15:00-05:00`.

## JSON de la IA (todos los campos obligatorios, sin campos extra)
```json
{
  "equipo_id": "RACK-01",
  "incidente_id": "INC-001",
  "temperatura_c": 31.2,
  "resumen": "RACK-01 reporta 31,2 °C, sobre el umbral de 30 °C.",
  "cola_atencion": "Soporte de infraestructura"
}
```
Nota: la clave va sin tilde (`cola_atencion`). La cola sale de la ficha extraída por el bot RPA.

## registrar_ticket()
```python
def registrar_ticket(payload: dict, aprobado_por: str) -> dict:
    # Sin aprobación (aprobado_por vacío) => error, no crea ticket.
    # Equipo sin ficha => {"estado": "REVISION"} y se registra la excepción.
    # Devuelve {"ticket_id","incidente_id","estado","fecha"} y escribe en tickets.csv
```

## Endpoints (servicio_iot)
| Endpoint | Quién lo usa | Para qué |
|---|---|---|
| POST /lecturas | simulador | recibe la lectura y aplica `temperatura > UMBRAL_C` |
| GET /lecturas | tablero | historial con estado de alerta |
| GET /incidentes/{id} | chatbot y n8n | contexto del incidente |
| POST /tickets | chatbot y n8n | llama a registrar_ticket() |

## Reglas
- Umbral solo en `.env` (`UMBRAL_C=30`). Regla: `temperatura > UMBRAL_C` (30,0 NO alerta).
- Códigos de excepción: `FICHA_NO_ENCONTRADA`, `FICHA_INCOMPLETA`.
- Datos de prueba fijos en `data/`.
- Nunca usar la ficha de otro equipo como reemplazo.
