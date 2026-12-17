"""Backend simulado de B6: usa la voz del propio ordenador (pyttsx3).

Permite probar toda la cadena (micro -> Whisper -> diálogo -> robot habla)
en casa, sin Choregraphe ni NAOqi. Cuando se implemente el backend real
(B7), bastará con cambiar qué clase se instancia: la interfaz (robot.base.Robot)
es la misma.
"""
from __future__ import annotations

import pyttsx3

from robot.base import Robot


class RobotSimulado(Robot):
    def __init__(self, velocidad: int = 160) -> None:
        self._motor = pyttsx3.init()
        self._motor.setProperty("rate", velocidad)
        self._usar_voz_espanola()

    def _usar_voz_espanola(self) -> None:
        for voz in self._motor.getProperty("voices"):
            nombre = (voz.name or "").lower()
            identificador = (voz.id or "").lower()
            if "spanish" in nombre or "español" in nombre or "es-es" in identificador or "es_es" in identificador:
                self._motor.setProperty("voice", voz.id)
                return
        print("Aviso: no se ha encontrado una voz en español instalada; se usará la voz por defecto.")

    def hablar(self, texto: str) -> None:
        print(f"[Robot simulado dice]: {texto}")
        self._motor.say(texto)
        self._motor.runAndWait()

    def gesto(self, nombre: str) -> None:
        print(f"[Robot simulado hace el gesto]: {nombre}")
