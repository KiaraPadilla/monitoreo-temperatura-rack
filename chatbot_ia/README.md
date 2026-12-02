# Chatbot IA (Persona B): audio, prompts, validación JSON y `registrar_ticket()`

Módulo de prompt engineering e IA del prototipo de monitoreo de temperatura (Caso 1, RACK-01, alerta si la temperatura supera 30 °C).

A partir de una nota de voz o de un texto, el chatbot prepara un JSON validado con el contrato del proyecto, clasifica la urgencia, sugiere una acción y registra el ticket **solo después de la aprobación humana**.

## Qué hace

1. **Entrada:** nota de voz corta (se transcribe por API) o texto editable. Ejemplo: «El rack RACK-01 llegó a 31,2 grados».
2. **Cadena de prompts** (`cadena.py`):
   - Paso 1: extrae `equipo_id`, `temperatura_c` y `resumen` (variante few-shot por defecto).
   - Paso 2: clasifica en CRITICO, ADVERTENCIA o NORMAL.
   - Paso 3: sugiere una acción.
3. **Validación JSON** (`esquema_ticket.py`, Pydantic): rechaza formatos que no cumplan el contrato (por ejemplo `equipo_id` distinto de `RACK-NN`).
4. **Cola de atención:** se toma de la ficha del equipo (`data/ficha_rack_ejemplo.csv`), nunca la inventa el modelo.
5. **Aprobación humana y registro** (`tickets.py`): `registrar_ticket()` exige el nombre de quien aprueba.
   - Con ficha: crea el ticket (`TCK-NNN`) y lo guarda en `data/tickets.csv`.
   - Sin ficha: no crea ticket, registra la excepción `FICHA_NO_ENCONTRADA` en `data/excepciones.csv` y deriva a revisión. Nunca se usa la ficha de otro equipo.

JSON de salida (ver `CONTRATO.md`):

```json
{
  "equipo_id": "RACK-01",
  "incidente_id": "INC-001",
  "temperatura_c": 31.2,
  "resumen": "El rack RACK-01 ha alcanzado 31.2 grados, lo que requiere atención inmediata.",
  "cola_atencion": "Soporte de infraestructura"
}
```

## Archivos

| Archivo | Función |
|---|---|
| `app.py` | Interfaz Streamlit |
| `cadena.py` | Cadena de prompts (extraer, clasificar, acción) |
| `llm.py` | Llamadas al modelo (OpenRouter) y transcripción de audio (Groq) |
| `esquema_ticket.py` | Esquema Pydantic del JSON |
| `tickets.py` | `registrar_ticket()` con aprobación y excepciones |
| `prompts/v1_zero_shot.txt`, `prompts/v2_few_shot.txt` | Variantes de prompt |
| `comparar_prompts.py` | Compara zero-shot y few-shot con las mismas entradas |

## Requisitos

- Python 3.11 o superior
- Clave de **OpenRouter** (modelo de lenguaje, por defecto `openai/gpt-4o-mini`)
- Clave de **Groq** (transcripción de audio con Whisper; tiene plan gratuito)

## Instalación y ejecución

Desde la carpeta `chatbot_ia`:

```bash
pip install -r requirements.txt
```

Crea un archivo `.env` en esta carpeta (no se sube al repositorio) con tus claves:

```
OPENROUTER_API_KEY=tu-clave-de-openrouter
GROQ_API_KEY=tu-clave-de-groq
```

Variables opcionales: `MODELO_LLM` (otro modelo de OpenRouter), `FICHA_CSV`, `TICKETS_CSV` y `EXCEPCIONES_CSV` (rutas de los CSV).

Inicia la app:

```bash
streamlit run app.py
```

Se abre en http://localhost:8501.

## Cómo usarla

1. Escribe el ID del incidente (por ejemplo `INC-001`) y el ID del equipo (`RACK-01`).
2. Graba una nota de voz y pulsa **Transcribir audio**, o escribe el texto directamente.
3. Pulsa **Procesar con IA**: se muestran el JSON validado, la clasificación y la acción sugerida.
4. Escribe el nombre de quien aprueba y pulsa **Aprobar y registrar**.
   - Sin nombre, el registro se rechaza («Falta la aprobacion humana»).
   - Con un equipo sin ficha (por ejemplo `RACK-99`), el resultado es `REVISION` y no se crea ticket.

## Comparación zero-shot vs few-shot

```bash
python comparar_prompts.py
```

Ejecuta las dos variantes con las mismas seis entradas y guarda el resultado en `../evidencias/ia/comparacion_prompts.md`. En la prueba realizada ambas dieron 5 respuestas válidas de 6 y 6 correctas de 6; se eligió few-shot por su robustez ante errores de transcripción.

## Pruebas

Desde la raíz del repositorio:

```bash
pip install -r chatbot_ia/requirements.txt
pytest
```

Incluyen el esquema JSON (`tests/test_esquema_json.py`), el registro de tickets con aprobación y excepciones (`tests/test_ticket.py`) y la regla de umbral (`tests/test_umbral.py`).

## Evidencias

Capturas y resultados en `../evidencias/ia/`: JSON validado, ticket creado, rechazo sin aprobación, equipo sin ficha, revisión, CSV de tickets y excepciones, transcripción de audio y comparación de prompts.

## Ejecutar con Docker

Desde la raíz del repositorio, con el archivo `.env` creado a partir de `.env.example` y tus claves reales de OpenRouter y Groq:

```bash
docker compose up --build chatbot_ia
```

La app queda en http://localhost:8501. Los archivos `data/tickets.csv` y `data/excepciones.csv` se escriben en tu carpeta `data/` (volumen montado). Para levantar el servicio IoT y el chatbot juntos: `docker compose up --build`.
