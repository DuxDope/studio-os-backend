"""Capa mínima para hablar con el modelo de lenguaje.

Todo el código que depende del proveedor vive en este archivo. Para cambiar de
Gemini a OpenAI basta con definir LLM_PROVIDER=openai y OPENAI_API_KEY.
"""
import json
import os

import requests

TIMEOUT_SEGUNDOS = 25


class LLMError(Exception):
    """Falla al obtener una respuesta utilizable del modelo."""


def generar_json(system: str, historial: list[dict], esquema_gemini: dict) -> dict:
    """Devuelve un dict con la respuesta del modelo.

    historial: [{"rol": "user" | "assistant", "texto": str}, ...]
    esquema_gemini: esquema OpenAPI (subset) para forzar la forma del JSON en Gemini.
    """
    proveedor = os.getenv("LLM_PROVIDER", "gemini").lower()
    if proveedor == "openai":
        return _openai(system, historial)
    return _gemini(system, historial, esquema_gemini)


def _gemini(system: str, historial: list[dict], esquema: dict) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise LLMError("Falta GEMINI_API_KEY")
    modelo = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
    cuerpo = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [
            {
                "role": "user" if m["rol"] == "user" else "model",
                "parts": [{"text": m["texto"]}],
            }
            for m in historial
        ],
        "generationConfig": {
            "temperature": 0.3,
            "responseMimeType": "application/json",
            "responseSchema": esquema,
        },
    }
    try:
        r = requests.post(
            url,
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
            json=cuerpo,
            timeout=TIMEOUT_SEGUNDOS,
        )
        r.raise_for_status()
        texto = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(texto)
    except (requests.RequestException, KeyError, IndexError, ValueError) as e:
        raise LLMError(f"Gemini falló: {type(e).__name__}") from e


def _openai(system: str, historial: list[dict]) -> dict:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise LLMError("Falta OPENAI_API_KEY")
    modelo = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    mensajes = [{"role": "system", "content": system}] + [
        {"role": m["rol"], "content": m["texto"]} for m in historial
    ]
    try:
        r = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": modelo,
                "messages": mensajes,
                "temperature": 0.3,
                "response_format": {"type": "json_object"},
            },
            timeout=TIMEOUT_SEGUNDOS,
        )
        r.raise_for_status()
        return json.loads(r.json()["choices"][0]["message"]["content"])
    except (requests.RequestException, KeyError, IndexError, ValueError) as e:
        raise LLMError(f"OpenAI falló: {type(e).__name__}") from e
