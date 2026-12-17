"""Punto único para crear el robot (simulado o real) según la interfaz común."""
from __future__ import annotations

from robot.base import Robot


def crear_robot(tipo: str = "simulado", **kwargs) -> Robot:
    if tipo == "simulado":
        from robot.simulado import RobotSimulado

        return RobotSimulado(**kwargs)
    if tipo == "real":
        from robot.real import RobotReal

        return RobotReal(**kwargs)
    raise ValueError(f"Tipo de robot desconocido: {tipo!r} (usa 'simulado' o 'real')")
