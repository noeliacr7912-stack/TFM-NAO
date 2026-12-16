"""Demo de texto para B5: recorre el guion y su ramificación sin mic ni robot.

Uso:
    python pruebas/demo_dialogo_texto.py --actitud respetuosa

Escribe por teclado lo que respondería la persona para ver cómo cambia la
línea del turno 3 según sea una respuesta positiva, negativa o neutral.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dialogo.guion import Dialogo

ACTITUDES = ["respetuosa", "empatica", "autoritaria", "manipuladora"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Demo de texto del guion de diálogo (B5)")
    parser.add_argument("--actitud", default="respetuosa", choices=ACTITUDES)
    args = parser.parse_args()

    dialogo = Dialogo(args.actitud)
    print(f"--- Actitud: {dialogo.actitud} ---\n")
    while not dialogo.ha_terminado():
        print(f"NAO: {dialogo.linea_actual()}")
        respuesta = input("Tú: ")
        dialogo.avanzar(respuesta)
    print("\n(Conversación terminada)")


if __name__ == "__main__":
    main()
