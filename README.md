# TFM-NAO — Evaluación ética de las actitudes conversacionales de un robot NAO

Máster Universitario en Automática y Robótica (UA, curso 2026-27). Tutor: Andrés Úbeda Castellanos.

## Estructura del repositorio

- `audio/` — captura de voz (micrófono externo)
- `stt/` — transcripción (Whisper)
- `dialogo/` — guiones fijos por actitud y turno, lógica de selección de respuesta
- `robot/` — interfaz `Robot` (backend simulado y backend NAOqi real)
- `registro/` — generación del CSV de cada sesión
- `interfaz/` — menú de selección de actitud / interfaz Streamlit (opcional)
- `datos/` — datos de participantes (nunca se sube al repositorio)
- `pruebas/` — pruebas automáticas
- `docs/` — propuesta, requisitos y documentos de tutoría

## Estado

Ver `docs/Requisitos_TFM_NAO_categorias.docx` para la lista completa de requisitos básicos (B1-B19) y extras (E1-E30).
