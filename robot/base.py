"""Interfaz común del robot (requisito B6).

Tanto la versión simulada (en casa, con la voz del ordenador) como la
versión real (en el laboratorio, con NAOqi) deben implementar estos dos
métodos, para que el resto del sistema (diálogo, registro...) no necesite
saber con cuál de las dos está hablando.
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class Robot(ABC):
    @abstractmethod
    def hablar(self, texto: str) -> None:
        """Hace que el robot diga el texto en voz alta."""

    @abstractmethod
    def gesto(self, nombre: str) -> None:
        """Hace que el robot realice el gesto indicado."""
