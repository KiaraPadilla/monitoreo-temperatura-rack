"""Llamadas a APIs externas. Si cambian de proveedor, solo se edita este archivo."""
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
PROMPTS = Path(__file__).resolve().parent / "prompts"
MODELO = os.getenv("MODELO_LLM", "openai/gpt-4o-mini")  # modelo de OpenRouter


def _cliente_chat() -> OpenAI:
    return OpenAI(base_url="https://openrouter.ai/api/v1",
                  api_key=os.getenv("OPENROUTER_API_KEY"))


def llamar_llm(prompt: str) -> str:
    r = _cliente_chat().chat.completions.create(
        model=MODELO, temperature=0,
        messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content


def cargar_prompt(nombre: str, transcripcion: str, cola: str) -> str:
    txt = (PROMPTS / nombre).read_text(encoding="utf-8")
    return txt.replace("<<TRANSCRIPCION>>", transcripcion).replace("<<COLA>>", cola)


def extraer_json(texto: str) -> dict:
    """Toma el primer { ... } de la respuesta (por si el modelo agrega texto)."""
    i, j = texto.find("{"), texto.rfind("}")
    if i == -1 or j == -1:
        raise ValueError("La respuesta no contiene un JSON")
    return json.loads(texto[i:j + 1])


def transcribir(audio_bytes: bytes, nombre: str = "nota.wav") -> str:
    """Transcripcion por API con Whisper en Groq. Requiere GROQ_API_KEY en el .env.
    Si usan otro servicio, solo cambien el cuerpo de esta funcion."""
    r = requests.post(
        "https://api.groq.com/openai/v1/audio/transcriptions",
        headers={"Authorization": f"Bearer {os.getenv('GROQ_API_KEY')}"},
        files={"file": (nombre, audio_bytes)},
        data={"model": "whisper-large-v3-turbo", "language": "es",
              "response_format": "json", "temperature": "0"},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["text"]
