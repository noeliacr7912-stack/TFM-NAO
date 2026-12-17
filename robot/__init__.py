"""Punto único para crear el robot (simulado o real) según la interfaz común."""
from __future__ import annotations

from robot.base import Robot


def crear_robot(tipo: str = "simulado", actitud: str | None = None, **kwargs) -> Robot:
    if tipo == "simulado":
        from robot.simulado import RobotSimulado

        if actitud:
            return RobotSimulado.para_actitud(actitud)
        return RobotSimulado(**kwargs)
    if tipo == "real":
        from robot.real import RobotReal

        return RobotReal(**kwargs)
    raise ValueError(f"Tipo de robot desconocido: {tipo!r} (usa 'simulado' o 'real')")
