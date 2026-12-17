"""Backend simulado de B6: usa la voz del propio ordenador (pyttsx3).

Permite probar toda la cadena (micro -> Whisper -> diálogo -> robot habla)
en casa, sin Choregraphe ni NAOqi. Cuando se implemente el backend real
(B7), bastará con cambiar qué clase se instancia: la interfaz (robot.base.Robot)
es la misma.

Adelanto de E18: cada actitud puede tener su propia velocidad y volumen de
voz, definidos en parametros_voz.json (criterios en docs/ACTITUDES.md).
"""
from __future__ import annotations

import json
from pathlib import Path

import pyttsx3

from robot.base import Robot

_RUTA_PARAMETROS = Path(__file__).parent / "parametros_voz.json"
PARAMETROS_POR_ACTITUD: dict[str, dict] = json.loads(_RUTA_PARAMETROS.read_text(encoding="utf-8"))


class RobotSimulado(Robot):
    def __init__(self, velocidad: int = 160, volumen: float = 1.0) -> None:
        self._velocidad = velocidad
        self._volumen = volumen
        self._voz_id = self._buscar_voz_espanola()

    @classmethod
    def para_actitud(cls, actitud: str) -> "RobotSimulado":
        """Crea el robot con la velocidad/volumen definidos para esa actitud (E18)."""
        parametros = PARAMETROS_POR_ACTITUD.get(actitud, {})
        return cls(velocidad=parametros.get("velocidad", 160), volumen=parametros.get("volumen", 1.0))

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
        motor.setProperty("volume", self._volumen)
        if self._voz_id:
            motor.setProperty("voice", self._voz_id)
        motor.say(texto)
        motor.runAndWait()
        motor.stop()

    def gesto(self, nombre: str) -> None:
        print(f"[Robot simulado hace el gesto]: {nombre}")
