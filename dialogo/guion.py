"""Gestión del guion de diálogo fijo, con ramificación simple (B5).

Cada actitud tiene su propio archivo JSON en dialogo/guiones/, con la misma
estructura: una lista de turnos. Un turno normal tiene una única línea
("robot"). Un turno con ramas ("ramas") tiene una línea distinta según cómo
se haya clasificado la respuesta anterior de la persona (ver
clasificador.py). De momento los 4 archivos de actitud tienen el mismo
contenido; cuando se cierre B8 se reescribirá el texto de cada uno
manteniendo esta misma estructura.
"""
from __future__ import annotations

import json
from pathlib import Path

from dialogo.clasificador import clasificar_respuesta

CARPETA_GUIONES = Path(__file__).parent / "guiones"


class Dialogo:
    def __init__(self, actitud: str):
        ruta = CARPETA_GUIONES / f"{actitud}.json"
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        self.actitud = datos["actitud"]
        self.turnos = {turno["id"]: turno for turno in datos["turnos"]}
        self.turno_actual_id: int | None = min(self.turnos)
        self._ultima_clasificacion = "neutral"

    def linea_actual(self) -> str:
        """Lo que debe decir el robot en el turno actual."""
        turno = self.turnos[self.turno_actual_id]
        if "ramas" in turno:
            return turno["ramas"].get(self._ultima_clasificacion, turno["ramas"]["neutral"])
        return turno["robot"]

    def avanzar(self, respuesta_persona: str = "") -> None:
        """Clasifica la respuesta de la persona y pasa al siguiente turno."""
        self._ultima_clasificacion = clasificar_respuesta(respuesta_persona)
        turno = self.turnos[self.turno_actual_id]
        self.turno_actual_id = turno.get("siguiente")

    def ha_terminado(self) -> bool:
        return self.turno_actual_id is None
