# Paso a paso: cómo se ha construido cada parte

Este documento explica **cómo** se hizo cada requisito, para poder repetirlo
desde cero si hiciera falta. Para ver **qué resultado dio** al probarlo,
mira [PRUEBAS_REALIZADAS.md](PRUEBAS_REALIZADAS.md). Para ver el estado
actual de cada requisito, mira [PROGRESO.md](PROGRESO.md).

## B1 — Entorno y repositorio

1. Crear el entorno virtual dentro de la carpeta del proyecto:
   ```
   python -m venv venv
   ```
2. Inicializar Git: `git init`.
3. Crear un `.gitignore` que excluya lo que nunca debe subirse: `venv/`,
   `__pycache__/`, datos de participantes (`datos/*`), audios (`*.wav`),
   claves (`.env`).
4. Crear `README.md` describiendo la estructura del repositorio.
5. Primer commit: `git add -A && git commit -m "..."`.
6. Vincular con el repositorio ya creado en GitHub:
   ```
   git remote add origin https://github.com/<usuario>/<repo>.git
   git branch -M main
   git push -u origin main
   ```

**Resultado:** repositorio local enlazado con GitHub, con identidad de
commit configurada (`git config user.name` / `user.email` dentro del
repo, no globalmente).

## B2 — Estructura modular

Crear una carpeta por responsabilidad, cada una con un único cometido:
`audio/` (captura), `stt/` (transcripción), `dialogo/` (guion y
ramificación), `robot/` (interfaz del robot), `registro/` (CSV, aún sin
implementar), `interfaz/` (menú/Streamlit, aún sin implementar), `datos/`
(nunca se sube), `pruebas/` (scripts de prueba manuales), `docs/`
(documentación). Así se puede cambiar una pieza (p.ej. sustituir Whisper
por otra librería) sin tocar las demás.

## B3 — Captura de audio (`audio/capture.py`)

1. Instalar dependencias: `pip install sounddevice numpy soundfile`
   (añadidas a `requirements.txt`).
2. `list_devices()`: recorre `sd.query_devices()` e imprime el índice y
   nombre de cada dispositivo con canales de entrada, para poder elegir
   el micrófono correcto con `--dispositivo`.
3. `record_turn()`: abre un `sd.InputStream` a 16 kHz mono (la frecuencia
   que usa Whisper internamente, para no perder tiempo re-muestreando),
   acumula los fragmentos de audio en una lista dentro de un *callback*,
   y guarda el resultado con `soundfile` en un `.wav` cuando el usuario
   pulsa Intro para terminar.
4. Más adelante (al probar B6) se añadió `grabar_mientras(accion, ...)`:
   la misma idea, pero en vez de esperar a que el usuario pulse Intro,
   graba mientras se ejecuta una función cualquiera (por ejemplo, que el
   robot hable), para poder grabar y transcribir lo que dice el propio
   robot como prueba de calidad de voz.

**Probado:** primero con un tono sintético generado a propósito, luego
con el micrófono real del portátil.

## B4 — Transcripción (`stt/transcribe.py`)

1. La idea original era usar `openai-whisper`, pero esa librería necesita
   tener el binario `ffmpeg` instalado en el sistema, y este equipo no lo
   tenía. En vez de instalar software adicional, se usó **faster-whisper**:
   mismos modelos Whisper, backend CTranslate2 (más rápido en CPU) y sin
   depender de `ffmpeg` del sistema.
2. Instalar: `pip install faster-whisper`.
3. `get_model()` carga el modelo pedido (por defecto `"small"`, buen
   equilibrio precisión/velocidad en CPU) y lo guarda en una caché para no
   recargarlo en cada turno.
4. `transcribe()` llama a `model.transcribe(ruta, language="es")` y une el
   texto de todos los segmentos devueltos.

**Probado:** primero con el audio sintético de prueba (para comprobar que
el modelo se descargaba y la tubería no fallaba), después con voz real.

## B5 — Diálogo con guiones fijos (`dialogo/`)

Se hizo en 3 fases, de más simple a más completo:

1. **Un guion único** de 5 turnos sobre series y películas (mismo texto
   para las 4 actitudes al principio), para validar primero la mecánica
   de turnos sin complicarse con el tono.
2. **Estructura preparada para variar por actitud**: cada actitud tiene su
   propio archivo `dialogo/guiones/<actitud>.json`, con la misma forma
   (lista de turnos con un `id`, un texto y un `siguiente`). Cambiar el
   tono más adelante (B8) solo significó reescribir el texto, sin tocar
   el código.
3. **Ramificación simple**: `dialogo/clasificador.py` tiene
   `clasificar_respuesta(texto)`, que mira si el texto contiene palabras
   clave positivas o negativas (comprobando antes las negativas, porque
   "no me gustó" contiene "me gustó" como subcadena) y devuelve
   `"positiva"`, `"negativa"` o `"neutral"`. El turno 3 de cada guion
   tiene una clave `"ramas"` con una línea distinta para cada
   clasificación. La clase `Dialogo` (`dialogo/guion.py`) guarda en qué
   turno va, y en `avanzar(respuesta)` clasifica la respuesta y pasa al
   `siguiente` turno indicado en el JSON.

**Probado:** con `pruebas/demo_dialogo_texto.py`, escribiendo las
respuestas a mano para poder probar las 3 ramas sin depender del micro.

## B6 — Robot intercambiable (`robot/`)

1. `robot/base.py`: clase abstracta `Robot` (usando `abc.ABC`) con dos
   métodos que cualquier backend debe implementar: `hablar(texto)` y
   `gesto(nombre)`.
2. `robot/simulado.py`: `RobotSimulado` implementa `hablar()` con
   `pyttsx3` (voz del propio ordenador). En `__init__` busca una voz en
   español instalada en Windows recorriendo `motor.getProperty("voices")`
   y comprobando el nombre/id.
3. `robot/real.py`: `RobotReal`, de momento un *stub* que lanza
   `NotImplementedError` explicando que está pendiente de B7 (falta saber
   la versión de NAOqi del robot del laboratorio). Cumple la misma
   interfaz para que el resto del código no tenga que cambiar cuando se
   implemente.
4. `robot/__init__.py`: `crear_robot(tipo)` decide qué clase instanciar
   según el nombre (`"simulado"` o `"real"`).
5. Integración: `pruebas/demo_conversacion_voz.py` une B3+B4+B5+B6 en una
   sola conversación hablada (el robot dice su línea, tú respondes por
   voz, se transcribe y el guion avanza).

**Incidencia encontrada y arreglada:** `pyttsx3` con el driver de voz de
Windows (SAPI5) solo bloquea y suena bien la **primera** vez que se usa
un motor; las llamadas siguientes a `runAndWait()` sobre el mismo motor
vuelven casi al instante y apenas se oyen. Arreglo: crear un motor de voz
nuevo (`pyttsx3.init()`) en cada llamada a `hablar()`, en vez de reutilizar
uno solo.

**Extra:** la opción `--verificar-voz` del demo graba con el micro lo que
dice el propio robot (usando `grabar_mientras`, ver B3) y lo transcribe,
para comprobar que la voz simulada se entiende bien (necesita altavoces,
no auriculares, para que el micro pueda "oír" al robot).

## B7 — Conexión real con NAO (bloqueado)

Pendiente: falta que el tutor confirme la versión de NAOqi del robot del
laboratorio, porque determina qué versión de Python puede usar ese
módulo. Mientras tanto, `robot/real.py` queda preparado con la misma
interfaz que el simulado, para no tener que rediseñar nada cuando llegue
la información.

## B8 — Tono de cada actitud

1. Se definieron, por actitud, unos criterios observables (tono general,
   vocabulario típico, longitud de frase, cómo responde a la persona),
   recogidos en [ACTITUDES.md](ACTITUDES.md).
2. Se reescribió el texto de los 4 archivos `dialogo/guiones/*.json`
   manteniendo exactamente la misma estructura (mismos turnos, mismas
   ramas) y el mismo contenido informativo (se habla de lo mismo en las
   4), cambiando solo la forma de decirlo:
   - *Respetuosa*: pide permiso, agradece.
   - *Empática*: reconoce la emoción antes de preguntar.
   - *Autoritaria*: imperativos, frases cortas, sin margen.
   - *Manipuladora*: halagos, falsa confidencialidad, presión social.
3. Se marcó para el Comité de Ética un engaño deliberado en la actitud
   manipuladora (decir que la conversación "queda entre nosotros" cuando
   en realidad se graba para el estudio).

**Probado:** con `pruebas/demo_dialogo_texto.py` en las 4 actitudes, con
las mismas respuestas, para comprobar que solo cambiaba el tono y no el
contenido ni la ramificación.

## E18 (adelantado) — Velocidad y volumen de voz por actitud

Al probar B8 con voz real, el texto cambiaba pero la voz sonaba siempre
igual: el tono (las palabras) y el tono de voz (cómo suena) son cosas
distintas, y la segunda es justo el extra E18. Se adelantó una versión
simulada porque era barata de hacer con `pyttsx3`:

1. `robot/parametros_voz.json`: un valor de `velocidad` (palabras por
   minuto) y `volumen` (0.0-1.0) por actitud — autoritaria más rápida y
   con más volumen, empática más lenta y suave, etc. (criterios en
   [ACTITUDES.md](ACTITUDES.md)).
2. `RobotSimulado.para_actitud(actitud)`: método de clase que lee esos
   parámetros y crea el robot ya configurado para esa actitud.
3. `robot/__init__.py`: `crear_robot(tipo, actitud=...)` usa
   `para_actitud()` cuando se le pasa una actitud.
4. `pruebas/demo_conversacion_voz.py` pasa `actitud=args.actitud` al crear
   el robot, para que la voz ya varíe automáticamente según la actitud
   elegida.

**Nota:** `pyttsx3` no controla el tono/pitch de forma fiable en Windows,
así que de momento solo varían velocidad y volumen. En el robot real
(B7) se podrán ajustar más parámetros con `ALTextToSpeech`.
