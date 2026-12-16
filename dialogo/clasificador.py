"""Clasificación simple por palabras clave de la respuesta de la persona.

Primera versión de la ramificación de B5: basta con distinguir si la
respuesta suena positiva, negativa o neutral para elegir la siguiente línea
del guion. No es un modelo de sentimiento (eso sería el extra E21/E4): es
una lista de palabras clave, pensada para ampliarse más adelante.
"""
from __future__ import annotations

_PALABRAS_NEGATIVAS = [
    "no me gustó",
    "no me ha gustado",
    "mal",
    "aburrid",
    "regular",
    "floja",
    "flojo",
    "mala",
]

_PALABRAS_POSITIVAS = [
    "me gustó",
    "me ha gustado",
    "me encanta",
    "me encantó",
    "genial",
    "increíble",
    "buena",
    "bien",
    "mucho",
    "fantástic",
]


def clasificar_respuesta(texto: str) -> str:
    """Devuelve 'positiva', 'negativa' o 'neutral' según palabras clave.

    Se comprueban antes las negativas porque frases como "no me gustó"
    contienen la palabra clave positiva "me gustó" como subcadena.
    """
    texto_normalizado = texto.lower()
    if any(palabra in texto_normalizado for palabra in _PALABRAS_NEGATIVAS):
        return "negativa"
    if any(palabra in texto_normalizado for palabra in _PALABRAS_POSITIVAS):
        return "positiva"
    return "neutral"
