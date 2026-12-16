"""Transcripción de audio a texto en español (requisito B4).

Usa faster-whisper: misma familia de modelos que OpenAI Whisper, con
backend CTranslate2 (más rápido en CPU) y sin necesitar el binario de
ffmpeg instalado en el sistema, que openai-whisper sí exige.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from faster_whisper import WhisperModel

_model_cache: dict[str, WhisperModel] = {}


def get_model(tamano: str = "small", device: str = "cpu", compute_type: str = "int8") -> WhisperModel:
    """Carga (y cachea) el modelo Whisper pedido, para no recargarlo en cada turno."""
    key = f"{tamano}-{device}-{compute_type}"
    if key not in _model_cache:
        _model_cache[key] = WhisperModel(tamano, device=device, compute_type=compute_type)
    return _model_cache[key]


def transcribe(audio_path: Path, tamano: str = "small", idioma: str = "es") -> str:
    """Transcribe un archivo de audio y devuelve el texto completo (todos los segmentos)."""
    model = get_model(tamano)
    segments, _info = model.transcribe(str(audio_path), language=idioma)
    return " ".join(segment.text.strip() for segment in segments)


def main() -> None:
    parser = argparse.ArgumentParser(description="Transcribe un .wav a texto (B4)")
    parser.add_argument("audio", type=str, help="Ruta al archivo .wav a transcribir")
    parser.add_argument("--modelo", type=str, default="small", help="tiny, base, small, medium, large-v3")
    parser.add_argument("--idioma", type=str, default="es")
    args = parser.parse_args()

    texto = transcribe(Path(args.audio), tamano=args.modelo, idioma=args.idioma)
    print(texto)


if __name__ == "__main__":
    main()
