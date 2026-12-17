"""Backend real de B7: NAO físico, controlado por NAOqi.

Pendiente de implementar hasta confirmar la versión de NAOqi del robot del
laboratorio (ver docs/PROGRESO.md, B7). Cuando se confirme, esta clase
deberá cumplir la misma interfaz que RobotSimulado (robot.base.Robot):
hablar(texto) llamará a ALTextToSpeech y gesto(nombre) a los gestos creados
en Choregraphe.
"""
from __future__ import annotations

from robot.base import Robot


class RobotReal(Robot):
    def __init__(self, ip: str, puerto: int = 9559) -> None:
        raise NotImplementedError(
            "RobotReal pendiente de B7: falta confirmar la version de NAOqi "
            "del robot del laboratorio antes de implementar la conexion real."
        )

    def hablar(self, texto: str) -> None:
        raise NotImplementedError

    def gesto(self, nombre: str) -> None:
        raise NotImplementedError
