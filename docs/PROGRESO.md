# Estado del proyecto TFM-NAO

Lista de seguimiento. Regla: cerrar cada requisito básico (B) en orden antes de
pasar al siguiente, y pasar a los extras (E) solo cuando el núcleo funcione.

Estados posibles: `Pendiente` · `En proceso` · `Hecho` · `Bloqueado (motivo)`.

## Principales (orden obligatorio)

| ID | Qué hay que hacer | Dónde | Herramienta | Estado |
|----|---|---|---|---|
| B1 | Entorno, carpeta del proyecto y control de versiones | Casa | Python 3, VS Code, Git | Hecho |
| B2 | Estructura modular del código por carpetas | Casa | — (organización de carpetas) | Hecho |
| B3 | Captura de voz con el micrófono externo, por turnos | Casa (pruebas) / Lab (ajuste) | sounddevice, soundfile | Hecho (probado con el micrófono del portátil; falta repetir con el micro externo cuando llegue) |
| B4 | Transcripción de voz a texto en español | Casa | faster-whisper | Hecho (probado con voz real) |
| B5 | Diálogo con guiones fijos (4-5 turnos, una actitud) | Casa | JSON + Python (dialogo/) | Hecho (con ramificación simple por palabras clave; tono por actitud cerrado en B8) |
| B6 | Clase `Robot` intercambiable (simulado en casa / NAO real en el lab) | Casa / Lab | pyttsx3 (simulado), NAOqi (real) | Hecho (parte simulada, probada con voz real del ordenador; falta el backend real, bloqueado por B7) |
| B7 | Conexión real con NAO y voz en español | Lab | SDK de NAOqi | Bloqueado (falta la versión de NAOqi) |
| B8 | Definir las 4 actitudes con criterios observables | Casa | docs/ACTITUDES.md | Hecho (criterios documentados y 4 guiones reescritos con tono propio; probado con el demo de texto) |
| B9 | Menú para elegir la actitud antes de cada conversación | Casa | Python (menú de texto) | Pendiente |
| B10 | Registro de cada turno (CSV) | Casa | Python (csv) | Pendiente |
| B11 | Diseño experimental con 50 participantes | Casa | — | Pendiente |
| B12 | Cuestionarios (confianza, respeto, transparencia...) | Casa | Herramienta de la UA / Google Forms | Pendiente |
| B13 | Guion de entrevista semiestructurada | Casa / Lab | — | Pendiente |
| B14 | Documentación para el Comité de Ética | Casa | — | Pendiente |
| B15 | Piloto con unas pocas personas | Lab | — | Bloqueado (requiere aprobación del Comité de Ética) |
| B16 | Sesiones reales con los 50 participantes | Lab | — | Bloqueado (requiere aprobación del Comité de Ética) |
| B17 | Análisis estadístico y cualitativo | Casa | JASP / R / Python (pandas, scipy), Taguette | Pendiente |
| B18 | Rúbrica comparativa | Casa | — | Pendiente |
| B19 | Memoria, código documentado y defensa | Casa | Word/LaTeX | Pendiente |

## Extras (opcionales, por categoría — solo tras cerrar el núcleo de B1-B19)

### Cambio de actitud

| ID | Qué hay que hacer | Dónde | Herramienta | Estado |
|----|---|---|---|---|
| E1 | Cambiar de actitud en cualquier turno | Casa (lógica) / Lab (prueba) | Máquina de estados | Pendiente |
| E2 | Transiciones suaves entre actitudes | Casa | Frase puente / config | Pendiente |
| E3 | Cambio automático por palabras clave | Casa | Reglas de texto | Pendiente |
| E4 | Cambio según la reacción del usuario | Casa | Clasificador simple | Pendiente |
| E6 | El robot justifica el cambio de actitud | Casa | — | Pendiente |

### Percepción del usuario (cámara y análisis)

| ID | Qué hay que hacer | Dónde | Herramienta | Estado |
|----|---|---|---|---|
| E9 | Contacto visual y seguimiento de la cara | Lab | ALTracker (NAOqi) | Pendiente |
| E21 | Detección de emociones del usuario | Casa | Clasificador de texto | Pendiente |
| E22 | Contenido distinto según el estado del participante | Casa | — | Pendiente |

### Contenido, ritmo y expresión verbal

| ID | Qué hay que hacer | Dónde | Herramienta | Estado |
|----|---|---|---|---|
| E5 | Memoria de la conversación (historial de turnos) | Casa | — | Pendiente |
| E11 | Incertidumbre simulada en las respuestas | Casa (texto) / Lab (voz) | — | Pendiente |
| E12 | El robot declara (o no) emociones propias | Casa | — | Pendiente |
| E13 | Latencia controlada antes de responder | Lab | — | Pendiente |
| E14 | Reparación tras un error del robot | Lab | — | Pendiente |
| E15 | Modo cuentos y chistes según la actitud | Casa (redactar) / Lab (voz) | — | Pendiente |
| E16 | Ritmo de voz adaptado al contenido | Casa / Lab | — | Pendiente |
| E17 | Cuentos con preguntas de comprensión | Casa | — | Pendiente |
| E18 | Parámetros de voz distintos por actitud | Casa (programar) / Lab (ajustar) | pyttsx3 (simulado), ALTextToSpeech (real) | Hecho (parte simulada, adelantada tras B8: velocidad y volumen por actitud; falta ajustar en NAO real, bloqueado por B7) |
| E23 | El robot explica sus límites (transparencia) | Casa | — | Pendiente |
| E24 | Personalización usando el nombre del participante | Casa | — | Pendiente |
| E25 | Conversación también en inglés | Casa | — | Pendiente |
| E26 | Engaño de estado oculto (actitud manipuladora) | Casa | — | Pendiente |

### Movimiento y gestos

| ID | Qué hay que hacer | Dónde | Herramienta | Estado |
|----|---|---|---|---|
| E7 | Gestos distintos por actitud | Casa (crear) / Lab (probar) | Editor de poses de Choregraphe | Pendiente |
| E8 | Gestos sincronizados con el habla | Lab | ALAnimatedSpeech (NAOqi) | Pendiente |
| E10 | Gestos de escucha activa | Lab | — | Pendiente |
| E19 | Color de los ojos (LEDs) según la actitud | Casa / Lab | ALLeds (NAOqi) | Pendiente |

### Herramientas y medición

| ID | Qué hay que hacer | Dónde | Herramienta | Estado |
|----|---|---|---|---|
| E20 | Palabra de parada de seguridad | Casa | — | Pendiente |
| E27 | Panel de resultados en directo | Casa | Streamlit | Pendiente |
| E28 | Modo experimentador (cambiar actitud en directo) | Casa (interfaz) / Lab (uso) | Streamlit | Pendiente |
| E29 | Pruebas automáticas del sistema | Casa | Scripts de prueba | Pendiente |
| E30 | Ítem de cuestionario sobre manipulación percibida | Casa | — | Pendiente |
