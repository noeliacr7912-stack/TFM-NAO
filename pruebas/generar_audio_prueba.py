"""Genera un audio sintético (tono, no voz) para probar la tubería de audio/STT
sin depender de una grabación real. Útil para comprobar que capture.py y
transcribe.py funcionan de punta a punta.
"""
from pathlib import Path

import numpy as np
import soundfile as sf

SAMPLE_RATE = 16000


def generar_tono(out_path: Path, duracion_s: float = 2.0, frecuencia_hz: float = 440.0) -> Path:
    t = np.linspace(0, duracion_s, int(SAMPLE_RATE * duracion_s), endpoint=False)
    tono = (0.1 * np.sin(2 * np.pi * frecuencia_hz * t)).astype(np.float32)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out_path, tono, SAMPLE_RATE)
    return out_path


if __name__ == "__main__":
    ruta = generar_tono(Path("pruebas/audio_sintetico_tono.wav"))
    print(f"Generado: {ruta}")
