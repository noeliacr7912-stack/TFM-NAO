"""Backend simulado de B6: usa la voz del propio ordenador (pyttsx3).

Permite probar toda la cadena (micro -> Whisper -> diálogo -> robot habla)
en casa, sin Choregraphe ni NAOqi. Cuando se implemente el backend real
(B7), bastará con cambiar qué clase se instancia: la interfaz (robot.base.Robot)
es la misma.

E18: cada actitud tiene su propia velocidad, volumen y voz instalada
(Helena/Sabina), definidos en parametros_voz.json (criterios en
docs/ACTITUDES.md). La actitud marcada con "efecto": "robot" no habla
directo: se sintetiza a un archivo temporal y se le aplica un efecto de
voz artificial (robot/efecto_voz.py) antes de reproducirla.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pyttsx3
import sounddevice as sd
import soundfile as sf

from robot.base import Robot
from robot.efecto_voz import aplicar_efecto_robot

_RUTA_PARAMETROS = Path(__file__).parent / "parametros_voz.json"
PARAMETROS_POR_ACTITUD: dict[str, dict] = json.loads(_RUTA_PARAMETROS.read_text(encoding="utf-8"))


class RobotSimulado(Robot):
    def __init__(
        self,
        velocidad: int = 160,
        volumen: float = 1.0,
        voz: str | None = None,
        efecto: str | None = None,
    ) -> None:
        self._velocidad = velocidad
        self._volumen = volumen
        self._efecto = efecto
        self._voz_id = self._buscar_voz(voz)

    @classmethod
    def para_actitud(cls, actitud: str) -> "RobotSimulado":
        """Crea el robot con la velocidad/volumen/voz definidos para esa actitud (E18)."""
        parametros = PARAMETROS_POR_ACTITUD.get(actitud, {})
        return cls(
            velocidad=parametros.get("velocidad", 160),
            volumen=parametros.get("volumen", 1.0),
            voz=parametros.get("voz"),
            efecto=parametros.get("efecto"),
        )

    def _buscar_voz(self, nombre_clave: str | None) -> str | None:
        """Busca una voz por nombre (p.ej. "helena"/"sabina"); si no se indica o no se
        encuentra, usa la primera voz en español instalada."""
        motor = pyttsx3.init()
        try:
            voces = motor.getProperty("voices")
            if nombre_clave:
                for voz in voces:
                    if nombre_clave.lower() in (voz.name or "").lower():
                        return voz.id

            for voz in voces:
                nombre = (voz.name or "").lower()
                identificador = (voz.id or "").lower()
                if (
                    "spanish" in nombre
                    or "español" in nombre
                    or "es-es" in identificador
                    or "es_es" in identificador
                    or "es-mx" in identificador
                    or "es_mx" in identificador
                ):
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
        if self._efecto == "robot":
            self._hablar_con_efecto_robot(texto)
            return

        motor = pyttsx3.init()
        motor.setProperty("rate", self._velocidad)
        motor.setProperty("volume", self._volumen)
        if self._voz_id:
            motor.setProperty("voice", self._voz_id)
        motor.say(texto)
        motor.runAndWait()
        motor.stop()

    def _hablar_con_efecto_robot(self, texto: str) -> None:
        """Sintetiza la frase a un archivo temporal, le aplica el efecto
        robótico y la reproduce (en vez de hablar en directo)."""
        with tempfile.TemporaryDirectory() as carpeta_temp:
            ruta_wav = Path(carpeta_temp) / "frase.wav"
            motor = pyttsx3.init()
            motor.setProperty("rate", self._velocidad)
            motor.setProperty("volume", self._volumen)
            if self._voz_id:
                motor.setProperty("voice", self._voz_id)
            motor.save_to_file(texto, str(ruta_wav))
            motor.runAndWait()
            motor.stop()
            audio, sample_rate = sf.read(ruta_wav)

        audio_robot = aplicar_efecto_robot(audio, sample_rate)
        sd.play(audio_robot, sample_rate)
        sd.wait()

    def gesto(self, nombre: str) -> None:
        print(f"[Robot simulado hace el gesto]: {nombre}")
