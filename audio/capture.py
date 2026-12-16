"""Captura de audio por turnos (requisito B3).

Lista los dispositivos de entrada disponibles para poder elegir el micrófono
externo, y graba cada turno de conversación guardándolo en un archivo .wav
dentro de la carpeta de sesión indicada.

Uso:
    python audio/capture.py --listar
    python audio/capture.py --dispositivo 3 --salida datos/sesion_01
"""
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import numpy as np
import sounddevice as sd
import soundfile as sf

SAMPLE_RATE = 16000  # Hz, suficiente para voz y lo que espera Whisper


def list_devices() -> None:
    """Imprime los dispositivos de entrada de audio disponibles con su índice."""
    for idx, dev in enumerate(sd.query_devices()):
        if dev["max_input_channels"] > 0:
            print(f"[{idx}] {dev['name']} (canales de entrada: {dev['max_input_channels']})")


def record_turn(device_index: int, out_dir: Path, sample_rate: int = SAMPLE_RATE) -> Path:
    """Graba un turno de conversación: Intro para empezar, Intro para terminar."""
    out_dir.mkdir(parents=True, exist_ok=True)
    frames: list[np.ndarray] = []

    def callback(indata, frame_count, time_info, status) -> None:
        if status:
            print(f"Aviso del stream de audio: {status}")
        frames.append(indata.copy())

    input("Pulsa Intro para EMPEZAR a grabar...")
    with sd.InputStream(
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
        device=device_index,
        callback=callback,
    ):
        input("Grabando... pulsa Intro para TERMINAR.")

    audio = np.concatenate(frames, axis=0) if frames else np.zeros((0, 1), dtype="int16")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = out_dir / f"turno_{timestamp}.wav"
    sf.write(out_path, audio, sample_rate)
    duracion_s = len(audio) / sample_rate
    print(f"Guardado: {out_path} ({duracion_s:.1f} s)")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Captura de audio por turnos (B3)")
    parser.add_argument("--listar", action="store_true", help="Lista los dispositivos de entrada disponibles")
    parser.add_argument("--dispositivo", type=int, help="Índice del dispositivo de entrada (micrófono externo)")
    parser.add_argument(
        "--salida",
        type=str,
        default="datos/audio_sesion",
        help="Carpeta donde guardar los .wav de esta sesión",
    )
    args = parser.parse_args()

    if args.listar or args.dispositivo is None:
        list_devices()
        if args.dispositivo is None:
            raise SystemExit("\nIndica --dispositivo <índice> con el micrófono externo para grabar.")

    record_turn(args.dispositivo, Path(args.salida))


if __name__ == "__main__":
    main()
