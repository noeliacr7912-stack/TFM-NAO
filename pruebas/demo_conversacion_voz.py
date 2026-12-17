"""Demo de conversación completa por voz: graba, transcribe y avanza el guion.

Integra lo ya hecho en B3 (audio/capture.py), B4 (stt/transcribe.py) y B5
(dialogo/guion.py): para cada turno, NAO "dice" su línea por pantalla, tú
respondes hablando al micrófono (Intro para empezar/terminar a grabar), el
sistema transcribe tu respuesta y el guion avanza (o se ramifica) según lo
que haya entendido.

Uso:
    python pruebas/demo_conversacion_voz.py --actitud respetuosa --dispositivo 0

Con --verificar-voz, además graba lo que dice el propio robot (necesita
altavoces, no auriculares, para que el micro pueda oírlo) y lo transcribe,
para comprobar que la voz simulada se entiende bien.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from audio.capture import grabar_mientras, record_turn
from dialogo.guion import Dialogo
from robot import crear_robot
from stt.transcribe import transcribe

ACTITUDES = ["respetuosa", "empatica", "autoritaria", "manipuladora"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Demo de conversación completa por voz (B3+B4+B5+B6)")
    parser.add_argument("--actitud", default="respetuosa", choices=ACTITUDES)
    parser.add_argument(
        "--dispositivo",
        type=int,
        default=0,
        help="Índice del micrófono a usar (ver: python audio/capture.py --listar)",
    )
    parser.add_argument("--modelo", default="small", help="Modelo de Whisper: tiny, base, small, medium...")
    parser.add_argument(
        "--salida",
        default="datos/conversacion_voz",
        help="Carpeta donde guardar los .wav de esta conversación",
    )
    parser.add_argument(
        "--robot",
        default="simulado",
        choices=["simulado", "real"],
        help="'simulado' usa la voz del ordenador; 'real' aún no está implementado (pendiente de B7)",
    )
    parser.add_argument(
        "--verificar-voz",
        action="store_true",
        help="Graba también lo que dice el robot con el micro y lo transcribe, "
        "para comprobar que se entiende bien (necesita altavoces, no auriculares).",
    )
    args = parser.parse_args()

    dialogo = Dialogo(args.actitud)
    robot = crear_robot(args.robot, actitud=args.actitud)
    carpeta = Path(args.salida)
    print(f"--- Actitud: {dialogo.actitud} ---\n")

    while not dialogo.ha_terminado():
        linea_robot = dialogo.linea_actual()
        if args.verificar_voz:
            audio_robot = grabar_mientras(lambda: robot.hablar(linea_robot), args.dispositivo, carpeta)
            texto_robot = transcribe(audio_robot, tamano=args.modelo)
            print(f"NAO (lo que ha entendido el micro): {texto_robot}")
        else:
            robot.hablar(linea_robot)

        audio_path = record_turn(args.dispositivo, carpeta)
        texto = transcribe(audio_path, tamano=args.modelo)
        print(f"Tú (transcrito): {texto}\n")
        dialogo.avanzar(texto)

    print("(Conversación terminada)")


if __name__ == "__main__":
    main()
