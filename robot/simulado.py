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
        self._velocidad = velocidad
        self._voz_id = self._buscar_voz_espanola()

    def _buscar_voz_espanola(self) -> str | None:
        motor = pyttsx3.init()
        try:
            for voz in motor.getProperty("voices"):
                nombre = (voz.name or "").lower()
                identificador = (voz.id or "").lower()
                if "spanish" in nombre or "español" in nombre or "es-es" in identificador or "es_es" in identificador:
                    return voz.id
            print("Aviso: no se ha encontrado una voz en español instalada; se usará la voz por defecto.")
            return None
        finally:
            motor.stop()

    def hablar(self, texto: str) -> None:
        """Crea un motor de voz nuevo para cada frase.

        pyttsx3 con el driver SAPI5 de Windows tiene un fallo conocido: si se
        reutiliza el mismo motor para varias llamadas a say()/runAndWait(),
        solo la primera frase se reproduce bien y las siguientes casi no
        suenan. Crear un motor por frase es más lento pero fiable.
        """
        print(f"[Robot simulado dice]: {texto}")
        motor = pyttsx3.init()
        motor.setProperty("rate", self._velocidad)
        if self._voz_id:
            motor.setProperty("voice", self._voz_id)
        motor.say(texto)
        motor.runAndWait()
        motor.stop()

    def gesto(self, nombre: str) -> None:
        print(f"[Robot simulado hace el gesto]: {nombre}")
