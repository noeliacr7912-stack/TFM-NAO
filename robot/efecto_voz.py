"""Efecto de voz robótica (extensión de E18): para la actitud que debe sonar
claramente artificial (no como una persona).

pyttsx3 no permite cambiar el timbre de una voz de forma fiable, así que en
vez de eso se aplica un post-proceso sobre el audio ya generado: se modula
con una onda cuadrada (más metálica que una onda senoidal) y se recorta
suavemente la señal, lo que da un timbre claramente artificial.
"""
from __future__ import annotations

import numpy as np


def aplicar_efecto_robot(audio: np.ndarray, sample_rate: int, frecuencia_portadora: float = 60.0) -> np.ndarray:
    """Aplica modulación en anillo + recorte suave para un timbre robótico."""
    audio = audio.astype(np.float64)
    t = np.arange(len(audio)) / sample_rate
    portadora = np.sign(np.sin(2 * np.pi * frecuencia_portadora * t))
    if audio.ndim == 2:
        portadora = portadora[:, None]

    modulada = audio * portadora

    pico = np.max(np.abs(modulada))
    if pico > 0:
        modulada = np.clip(modulada / pico * 1.3, -1.0, 1.0) * pico

    return modulada
