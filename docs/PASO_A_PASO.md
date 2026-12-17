# Paso a paso: cómo se ha construido cada parte

Este documento explica **cómo** se hizo cada requisito, con el código usado
y una explicación de cada línea, para poder repetirlo desde cero si hiciera
falta. Para ver **qué resultado dio** al probarlo, mira
[PRUEBAS_REALIZADAS.md](PRUEBAS_REALIZADAS.md). Para ver el estado actual
de cada requisito, mira [PROGRESO.md](PROGRESO.md).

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

Instalar dependencias primero: `pip install sounddevice numpy soundfile`
(ya están en `requirements.txt`).

```python
SAMPLE_RATE = 16000  # Hz, suficiente para voz y lo que espera Whisper


def list_devices() -> None:
    """Imprime los dispositivos de entrada de audio disponibles con su índice."""
    for idx, dev in enumerate(sd.query_devices()):
        if dev["max_input_channels"] > 0:
            print(f"[{idx}] {dev['name']} (canales de entrada: {dev['max_input_channels']})")


def _grabar_con_stream(device_index: int, sample_rate: int, durante) -> np.ndarray:
    """Abre el stream de entrada, ejecuta durante() mientras está abierto y devuelve el audio grabado."""
    frames: list[np.ndarray] = []

    def callback(indata, frame_count, time_info, status) -> None:
        if status:
            print(f"Aviso del stream de audio: {status}")
        frames.append(indata.copy())

    with sd.InputStream(
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
        device=device_index,
        callback=callback,
    ):
        durante()

    return np.concatenate(frames, axis=0) if frames else np.zeros((0, 1), dtype="int16")


def _guardar(audio: np.ndarray, out_dir: Path, sample_rate: int, prefijo: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = out_dir / f"{prefijo}_{timestamp}.wav"
    sf.write(out_path, audio, sample_rate)
    duracion_s = len(audio) / sample_rate
    print(f"Guardado ({prefijo}): {out_path} ({duracion_s:.1f} s)")
    return out_path


def record_turn(device_index: int, out_dir: Path, sample_rate: int = SAMPLE_RATE) -> Path:
    """Graba un turno de conversación: Intro para empezar, Intro para terminar."""
    input("Pulsa Intro para EMPEZAR a grabar...")
    audio = _grabar_con_stream(
        device_index, sample_rate, lambda: input("Grabando... pulsa Intro para TERMINAR.")
    )
    return _guardar(audio, out_dir, sample_rate, prefijo="turno")


def grabar_mientras(accion, device_index: int, out_dir: Path, sample_rate: int = SAMPLE_RATE) -> Path:
    """Graba audio mientras se ejecuta accion() (p.ej. que el robot hable) y lo guarda."""
    audio = _grabar_con_stream(device_index, sample_rate, accion)
    return _guardar(audio, out_dir, sample_rate, prefijo="robot")
```

**`list_devices()` — en general:** enseña por pantalla qué micrófonos ve
Windows, con un número delante, para poder elegir el correcto.
- `for idx, dev in enumerate(sd.query_devices())`: `sd.query_devices()`
  devuelve la lista de TODOS los dispositivos de audio (entrada y salida)
  que tiene el ordenador; `enumerate` añade el número de posición `idx` a
  cada uno.
- `if dev["max_input_channels"] > 0`: cada `dev` es un diccionario con
  datos del dispositivo; esta línea descarta los que no sirven para
  grabar (altavoces puros, por ejemplo), quedándose solo con micrófonos.
- `print(f"[{idx}] ...")`: muestra el índice (el número que luego se pasa
  con `--dispositivo`) y el nombre del micrófono.

**`_grabar_con_stream(device_index, sample_rate, durante)` — en general:**
es la pieza común que de verdad abre el micrófono y graba; tanto
`record_turn` como `grabar_mientras` la usan por debajo, cada una con una
forma distinta de decidir *cuándo parar*.
- `frames: list[np.ndarray] = []`: lista vacía donde se van acumulando
  "trocitos" de audio a medida que llegan del micrófono.
- `def callback(indata, frame_count, time_info, status)`: una función que
  `sounddevice` llama sola, muchas veces por segundo, cada vez que tiene
  un trocito nuevo de audio grabado (`indata`).
- `if status: print(...)`: si el micrófono avisa de algún problema (por
  ejemplo, que se ha perdido algún trocito), lo muestra en pantalla.
- `frames.append(indata.copy())`: guarda ese trocito en la lista (se copia
  porque `sounddevice` reutiliza el mismo trozo de memoria en la siguiente
  llamada).
- `with sd.InputStream(...)`: abre el micrófono con esos parámetros
  (16 kHz, 1 canal, enteros de 16 bits) y empieza a llamar a `callback`
  automáticamente mientras el bloque `with` esté abierto.
- `durante()`: aquí es donde pasa "lo que sea que tenga que durar la
  grabación" — puede ser esperar a que el usuario pulse Intro
  (`record_turn`) o esperar a que el robot termine de hablar
  (`grabar_mientras`). En cuanto `durante()` termina, el `with` se cierra
  y el micrófono deja de grabar.
- `return np.concatenate(frames, axis=0) if frames else ...`: une todos
  los trocitos grabados en un único array de audio; si no se grabó nada
  (lista vacía), devuelve un array vacío en vez de fallar.

**`_guardar(audio, out_dir, sample_rate, prefijo)` — en general:** convierte
el array de audio en un archivo `.wav` en disco, con un nombre único.
- `out_dir.mkdir(parents=True, exist_ok=True)`: crea la carpeta de salida
  si no existe todavía (y no falla si ya existe).
- `timestamp = datetime.now().strftime(...)`: la fecha y hora actuales en
  formato `AAAAMMDD_HHMMSS`, para que cada grabación tenga un nombre
  distinto y se pueda saber cuándo se hizo.
- `out_path = out_dir / f"{prefijo}_{timestamp}.wav"`: construye la ruta
  final, p.ej. `datos/prueba/turno_20261217_110011.wav`.
- `sf.write(out_path, audio, sample_rate)`: la función de `soundfile` que
  escribe el array de números en un archivo `.wav` real.
- el `print` final informa de dónde se guardó y cuánto duró, calculando
  `len(audio) / sample_rate` (número de muestras entre muestras por
  segundo = segundos).

**`record_turn(device_index, out_dir, sample_rate)` — en general:** la
grabación "manual" de un turno de conversación: tú decides cuándo empieza
y cuándo acaba, pulsando Intro.
- `input("Pulsa Intro para EMPEZAR...")`: el programa se queda parado
  aquí hasta que pulsas Intro; es la señal de "ya puedes grabar".
- `audio = _grabar_con_stream(device_index, sample_rate, lambda: input(...))`:
  abre el micrófono (como se explicó arriba) y, como `durante()`, le pasa
  una función que simplemente espera otro Intro ("TERMINAR"); en cuanto
  lo pulsas, el micrófono se cierra.
- `return _guardar(...)`: guarda ese audio con el prefijo `"turno"`.

**`grabar_mientras(accion, device_index, out_dir, sample_rate)` — en
general:** la misma idea que `record_turn`, pero en vez de esperar una
tecla, graba mientras se ejecuta cualquier función que se le pase (por
ejemplo, que el robot hable). Se usó para comprobar en B6 qué entendía el
micrófono de la propia voz del robot.
- `_grabar_con_stream(device_index, sample_rate, accion)`: aquí
  `durante()` es directamente `accion` (la función que se quiera
  cronometrar grabando), así que el micrófono graba exactamente mientras
  esa función se está ejecutando.
- `return _guardar(..., prefijo="robot")`: guarda el resultado con el
  prefijo `"robot"` en vez de `"turno"`, para distinguir los archivos.

**Probado:** primero con un tono sintético generado a propósito, luego
con el micrófono real del portátil.

## B4 — Transcripción (`stt/transcribe.py`)

La idea original era usar `openai-whisper`, pero esa librería necesita
tener el binario `ffmpeg` instalado en el sistema, y este equipo no lo
tenía. En vez de instalar software adicional, se usó **faster-whisper**:
mismos modelos Whisper, backend CTranslate2 (más rápido en CPU) y sin
depender de `ffmpeg` del sistema. Instalar con `pip install faster-whisper`.

```python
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
```

**`get_model(tamano, device, compute_type)` — en general:** se encarga de
que el modelo de Whisper (que pesa cientos de MB y tarda en cargar) solo
se cargue una vez por programa, no una vez por turno de conversación.
- `_model_cache: dict[str, WhisperModel] = {}`: un diccionario "global" del
  módulo que vive mientras el programa esté corriendo; aquí se guardan los
  modelos ya cargados.
- `key = f"{tamano}-{device}-{compute_type}"`: una clave única para cada
  combinación (por si en el futuro se usara más de un modelo a la vez,
  p.ej. "small" y "tiny").
- `if key not in _model_cache`: solo si esa combinación no se ha cargado
  antes...
- `_model_cache[key] = WhisperModel(tamano, device=device, compute_type=compute_type)`:
  ...se crea de verdad el modelo (esto es lo lento: descarga el modelo la
  primera vez y lo carga en memoria).
- `return _model_cache[key]`: siempre se devuelve el modelo ya guardado en
  la caché, se acabe de crear o llevara ahí desde el principio.

**`transcribe(audio_path, tamano, idioma)` — en general:** convierte un
archivo de audio en el texto de lo que se dijo.
- `model = get_model(tamano)`: coge (o carga) el modelo pedido.
- `segments, _info = model.transcribe(str(audio_path), language=idioma)`:
  le pide al modelo que transcriba ese archivo en español; Whisper no
  devuelve un único texto, sino una lista de "segmentos" (trozos de la
  grabación con su propio texto); `_info` trae datos extra (idioma
  detectado, duración...) que aquí no se usan, por eso el guion bajo.
- `return " ".join(segment.text.strip() for segment in segments)`: une el
  texto de todos los segmentos en una sola frase, quitando espacios
  sobrantes de cada uno (`strip()`) y separándolos con un espacio.

**Probado:** primero con el audio sintético de prueba (para comprobar que
el modelo se descargaba y la tubería no fallaba), después con voz real.

## B5 — Diálogo con guiones fijos (`dialogo/`)

Se hizo en 3 fases, de más simple a más completo: (1) un guion único de 5
turnos sobre series y películas, igual para las 4 actitudes; (2) una
estructura en JSON ya preparada para variar el texto por actitud sin
tocar el código; (3) una ramificación simple según la respuesta de la
persona.

### `dialogo/clasificador.py`

```python
_PALABRAS_NEGATIVAS = [
    "no me gustó", "no me ha gustado", "mal", "aburrid",
    "regular", "floja", "flojo", "mala",
]

_PALABRAS_POSITIVAS = [
    "me gustó", "me ha gustado", "me encanta", "me encantó",
    "genial", "increíble", "buena", "bien", "mucho", "fantástic",
]


def clasificar_respuesta(texto: str) -> str:
    """Devuelve 'positiva', 'negativa' o 'neutral' según palabras clave."""
    texto_normalizado = texto.lower()
    if any(palabra in texto_normalizado for palabra in _PALABRAS_NEGATIVAS):
        return "negativa"
    if any(palabra in texto_normalizado for palabra in _PALABRAS_POSITIVAS):
        return "positiva"
    return "neutral"
```

**`clasificar_respuesta(texto)` — en general:** decide si lo que ha dicho
la persona suena positivo, negativo o ninguna de las dos cosas, mirando
palabras clave (no es inteligencia artificial, es una lista fija).
- `texto_normalizado = texto.lower()`: pasa todo a minúsculas, para que dé
  igual si la persona (o Whisper) escribió "Me gustó" o "me gustó".
- `if any(palabra in texto_normalizado for palabra in _PALABRAS_NEGATIVAS)`:
  comprueba, una por una, si alguna palabra de la lista negativa aparece
  dentro del texto; `any(...)` da `True` en cuanto encuentra la primera.
  **Esto va primero a propósito**: "no me gustó" contiene literalmente
  "me gustó" dentro, así que si se mirara primero la lista positiva, una
  respuesta negativa se clasificaría mal como positiva.
- si no hay ninguna negativa, se repite la misma comprobación con la
  lista positiva.
- si no coincide con ninguna de las dos listas, se devuelve `"neutral"`
  (el caso por defecto).

### `dialogo/guion.py`

```python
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
```

**La clase `Dialogo` — en general:** lleva la cuenta de en qué turno de la
conversación va, y sabe qué línea toca decir en cada momento, incluida la
que se ramifica.

- **`__init__(self, actitud)`** (se ejecuta al escribir `Dialogo("respetuosa")`):
  - `ruta = CARPETA_GUIONES / f"{actitud}.json"`: construye la ruta al
    archivo de esa actitud, p.ej. `dialogo/guiones/respetuosa.json`.
  - `datos = json.loads(ruta.read_text(encoding="utf-8"))`: lee el
    archivo como texto y lo convierte en un diccionario/lista de Python
    (`json.loads` interpreta el formato JSON).
  - `self.actitud = datos["actitud"]`: guarda el nombre de la actitud (tal
    cual viene en el JSON, por si se quiere mostrar luego).
  - `self.turnos = {turno["id"]: turno for turno in datos["turnos"]}`:
    convierte la lista de turnos en un diccionario indexado por su `id`
    (por ejemplo `{1: {...}, 2: {...}, 3: {...}}`), para poder saltar
    directamente al turno que toque sin recorrer la lista entera cada vez.
  - `self.turno_actual_id: int | None = min(self.turnos)`: empieza en el
    turno con el número más bajo (el primero, `1`).
  - `self._ultima_clasificacion = "neutral"`: valor de partida por si el
    primer turno con ramas se alcanzara sin haber clasificado nada antes
    (no ocurre en este guion, pero es un valor seguro por defecto).

- **`linea_actual(self)`**: devuelve el texto que el robot debe decir
  *ahora mismo*, sin avanzar la conversación.
  - `turno = self.turnos[self.turno_actual_id]`: coge el turno en el que
    se está.
  - `if "ramas" in turno`: si ese turno tiene varias versiones posibles
    (como el turno 3)...
  - `return turno["ramas"].get(self._ultima_clasificacion, turno["ramas"]["neutral"])`:
    ...devuelve la versión que corresponde a la última clasificación
    guardada (`"positiva"`, `"negativa"` o `"neutral"`); si por lo que sea
    esa clave no existiera, usa la versión `"neutral"` como respaldo.
  - si el turno no tiene ramas, simplemente se devuelve su único texto
    (`turno["robot"]`).

- **`avanzar(self, respuesta_persona)`**: se llama después de que la
  persona ha respondido, para pasar al siguiente turno.
  - `self._ultima_clasificacion = clasificar_respuesta(respuesta_persona)`:
    clasifica lo que acaba de decir la persona y lo guarda — esta
    clasificación es la que se usará si el **siguiente** turno tiene
    ramas (por eso el turno 3 cambia según la respuesta al turno 2).
  - `turno = self.turnos[self.turno_actual_id]`: el turno del que se viene.
  - `self.turno_actual_id = turno.get("siguiente")`: avanza al turno que
    indique el campo `"siguiente"` de ese turno (o a `None` si no hay
    ninguno, marcando que la conversación ha terminado).

- **`ha_terminado(self)`**: `True` cuando `turno_actual_id` es `None`, es
  decir, cuando se llegó al último turno y este no apunta a ningún otro.

**Estructura de los archivos `dialogo/guiones/*.json`:** una lista de
turnos; cada uno tiene un `id`, o bien una clave `"robot"` (un único
texto) o una clave `"ramas"` (un diccionario `"positiva"/"negativa"/"neutral"`
→ texto), y siempre un `"siguiente"` que dice a qué turno saltar después
(o `null` si es el último). Las 4 actitudes comparten exactamente esta
forma; solo cambia el texto (eso es lo que se hizo en B8).

**Probado:** con `pruebas/demo_dialogo_texto.py`, escribiendo las
respuestas a mano para poder probar las 3 ramas sin depender del micro.

## B6 — Robot intercambiable (`robot/`)

### `robot/base.py`

```python
class Robot(ABC):
    @abstractmethod
    def hablar(self, texto: str) -> None:
        """Hace que el robot diga el texto en voz alta."""

    @abstractmethod
    def gesto(self, nombre: str) -> None:
        """Hace que el robot realice el gesto indicado."""
```

**En general:** define el "contrato" que cualquier robot (simulado o
real) debe cumplir. `ABC` (clase abstracta) impide crear un `Robot()` a
secas: solo se pueden crear clases que hereden de él **y** implementen de
verdad `hablar()` y `gesto()`. Así, el resto del programa puede usar
`robot.hablar(...)` sin saber ni importarle si por detrás hay una voz de
ordenador o el NAO real.

### `robot/simulado.py`

```python
_RUTA_PARAMETROS = Path(__file__).parent / "parametros_voz.json"
PARAMETROS_POR_ACTITUD: dict[str, dict] = json.loads(_RUTA_PARAMETROS.read_text(encoding="utf-8"))


class RobotSimulado(Robot):
    def __init__(self, velocidad: int = 160, volumen: float = 1.0) -> None:
        self._velocidad = velocidad
        self._volumen = volumen
        self._voz_id = self._buscar_voz_espanola()

    @classmethod
    def para_actitud(cls, actitud: str) -> "RobotSimulado":
        """Crea el robot con la velocidad/volumen definidos para esa actitud (E18)."""
        parametros = PARAMETROS_POR_ACTITUD.get(actitud, {})
        return cls(velocidad=parametros.get("velocidad", 160), volumen=parametros.get("volumen", 1.0))

    def _buscar_voz_espanola(self) -> str | None:
        motor = pyttsx3.init()
        try:
            for voz in motor.getProperty("voices"):
                nombre = (voz.name or "").lower()
                identificador = (voz.id or "").lower()
                if "spanish" in nombre or "español" in nombre or "es-es" in identificador or "es_es" in identificador:
                    return voz.id
            print("Aviso: no se ha encontrado una voz en español instalada; se usará la voz por defecto.")
            return None
        finally:
            motor.stop()

    def hablar(self, texto: str) -> None:
        print(f"[Robot simulado dice]: {texto}")
        motor = pyttsx3.init()
        motor.setProperty("rate", self._velocidad)
        motor.setProperty("volume", self._volumen)
        if self._voz_id:
            motor.setProperty("voice", self._voz_id)
        motor.say(texto)
        motor.runAndWait()
        motor.stop()

    def gesto(self, nombre: str) -> None:
        print(f"[Robot simulado hace el gesto]: {nombre}")
```

**`PARAMETROS_POR_ACTITUD`**: se lee una sola vez, al importar el módulo,
el archivo `robot/parametros_voz.json` (ver sección E18 más abajo) y se
guarda en memoria como un diccionario `actitud -> {velocidad, volumen}`.

**`RobotSimulado.__init__(self, velocidad, volumen)` — en general:**
guarda los parámetros de voz que le toquen y busca una vez, al crearse,
qué voz en español usar (para no tener que buscarla en cada frase).
- `self._velocidad`, `self._volumen`: se guardan tal cual para usarlos
  luego en `hablar()`.
- `self._voz_id = self._buscar_voz_espanola()`: busca el identificador de
  la voz en español instalada en Windows (puede ser `None` si no hay
  ninguna).

**`para_actitud(cls, actitud)` — en general:** forma alternativa de crear
un `RobotSimulado` ya configurado para una actitud concreta, en vez de
tener que pasar `velocidad`/`volumen` a mano.
- `@classmethod`: significa que no se llama sobre un robot ya creado
  (`robot.para_actitud(...)`), sino sobre la propia clase
  (`RobotSimulado.para_actitud("autoritaria")`); por eso el primer
  parámetro es `cls` (la clase) y no `self` (una instancia).
- `parametros = PARAMETROS_POR_ACTITUD.get(actitud, {})`: busca esa
  actitud en el diccionario cargado; si no existiera, usa un diccionario
  vacío (y los valores por defecto de abajo se encargan del resto).
- `return cls(velocidad=parametros.get("velocidad", 160), volumen=parametros.get("volumen", 1.0))`:
  crea y devuelve el robot ya con esos valores (o 160/1.0 si faltaran).

**`_buscar_voz_espanola(self)` — en general:** mira todas las voces que
tiene instaladas Windows y devuelve el identificador de la primera que
parezca española.
- `motor = pyttsx3.init()`: arranca el motor de texto a voz de Windows
  (SAPI5) solo para consultar qué voces tiene.
- `for voz in motor.getProperty("voices")`: recorre cada voz instalada.
- `nombre = (voz.name or "").lower()` / `identificador = (voz.id or "").lower()`:
  coge el nombre y el identificador de esa voz en minúsculas (el `or ""`
  evita un error si alguno viniera vacío).
- `if "spanish" in nombre or "español" in nombre or ...`: si el nombre o
  el identificador contienen alguna pista de que es una voz española...
- `return voz.id`: ...se devuelve ese identificador y se corta la
  búsqueda ahí.
- si el bucle termina sin encontrar ninguna, se avisa por pantalla y se
  devuelve `None` (se usará la voz que tenga Windows por defecto).
- `finally: motor.stop()`: este motor "de consulta" se cierra siempre,
  se haya encontrado la voz o no.

**`hablar(self, texto)` — en general:** hace que la voz del ordenador diga
el texto, configurada con la velocidad/volumen/voz de esta instancia.
Importante: **crea un motor nuevo cada vez** (en vez de reutilizar uno
guardado en `self`), porque se descubrió que `pyttsx3` en Windows solo
reproduce bien la primera frase si se reutiliza el mismo motor (ver más
abajo, "Incidencia encontrada y arreglada").
- `motor = pyttsx3.init()`: un motor nuevo, limpio, para esta frase.
- `motor.setProperty("rate", self._velocidad)` / `"volume", self._volumen`:
  aplica la velocidad y el volumen guardados.
- `if self._voz_id: motor.setProperty("voice", self._voz_id)`: si se
  encontró una voz en español, la selecciona (si no, se queda con la que
  traiga Windows por defecto).
- `motor.say(texto)`: encola el texto para ser hablado (no habla todavía).
- `motor.runAndWait()`: aquí es donde realmente se reproduce el audio; la
  función se queda esperando (bloqueada) hasta que termina de hablar.
- `motor.stop()`: libera los recursos del motor.

**`gesto(self, nombre)` — en general:** el robot simulado no tiene cuerpo,
así que de momento solo imprime qué gesto "haría" (se completará cuando
se trabaje con Choregraphe/gestos de verdad).

### `robot/real.py` (pendiente de B7)

```python
class RobotReal(Robot):
    def __init__(self, ip: str, puerto: int = 9559) -> None:
        raise NotImplementedError(
            "RobotReal pendiente de B7: falta confirmar la version de NAOqi "
            "del robot del laboratorio antes de implementar la conexion real."
        )
```

Cumple la misma interfaz (`Robot`) pero, de momento, cualquier intento de
crearlo lanza un error explicando por qué, en vez de fallar de forma rara
más adelante.

### `robot/__init__.py` — la fábrica

```python
def crear_robot(tipo: str = "simulado", actitud: str | None = None, **kwargs) -> Robot:
    if tipo == "simulado":
        from robot.simulado import RobotSimulado

        if actitud:
            return RobotSimulado.para_actitud(actitud)
        return RobotSimulado(**kwargs)
    if tipo == "real":
        from robot.real import RobotReal

        return RobotReal(**kwargs)
    raise ValueError(f"Tipo de robot desconocido: {tipo!r} (usa 'simulado' o 'real')")
```

**`crear_robot(tipo, actitud, **kwargs)` — en general:** un único punto
del código donde se decide qué clase de robot se crea, para que el resto
del programa (los demos) no tenga que saber nada de `RobotSimulado` ni
`RobotReal` directamente.
- `if tipo == "simulado"`: si se pide el robot simulado...
  - `if actitud: return RobotSimulado.para_actitud(actitud)`: si se dio
    una actitud, se crea ya configurado con su velocidad/volumen (E18).
  - `return RobotSimulado(**kwargs)`: si no, se crea con los valores que
    se le hayan pasado (o los por defecto).
- `if tipo == "real"`: igual, pero con `RobotReal` (que de momento siempre
  falla, ver arriba).
- `raise ValueError(...)`: si se pide un tipo que no es ni `"simulado"` ni
  `"real"`, se avisa con un error claro en vez de fallar de forma confusa
  más adelante.

**Incidencia encontrada y arreglada:** `pyttsx3` con el driver de voz de
Windows (SAPI5) solo bloquea y suena bien la **primera** vez que se usa
un motor; las llamadas siguientes a `runAndWait()` sobre el mismo motor
vuelven casi al instante y apenas se oyen. Arreglo: crear un motor de voz
nuevo (`pyttsx3.init()`) en cada llamada a `hablar()`, en vez de reutilizar
uno solo (ver el código de `hablar()` arriba).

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

No hubo que tocar ningún código para esto: al estar B5 ya preparado con un
archivo JSON por actitud, B8 fue solo reescribir texto.

**Probado:** con `pruebas/demo_dialogo_texto.py` en las 4 actitudes, con
las mismas respuestas, para comprobar que solo cambiaba el tono y no el
contenido ni la ramificación.

## E18 (adelantado) — Velocidad y volumen de voz por actitud

Al probar B8 con voz real, el texto cambiaba pero la voz sonaba siempre
igual: el tono (las palabras) y el tono de voz (cómo suena) son cosas
distintas, y la segunda es justo el extra E18. Se adelantó una versión
simulada porque era barata de hacer con `pyttsx3`.

```json
{
  "respetuosa": { "velocidad": 160, "volumen": 0.9 },
  "empatica": { "velocidad": 145, "volumen": 0.85 },
  "autoritaria": { "velocidad": 185, "volumen": 1.0 },
  "manipuladora": { "velocidad": 155, "volumen": 0.95 }
}
```

Este archivo (`robot/parametros_voz.json`) es solo datos: un diccionario
donde cada actitud tiene su velocidad (en palabras por minuto) y su
volumen (de 0.0 a 1.0). El código que lo usa es el que ya se vio en B6:
`RobotSimulado.para_actitud()` lo lee, y `hablar()` aplica esos valores al
motor de voz en cada frase. `pruebas/demo_conversacion_voz.py` solo tuvo
que cambiar una línea para aprovecharlo:

```python
robot = crear_robot(args.robot, actitud=args.actitud)
```

Al pasarle `actitud=args.actitud`, `crear_robot` (ver B6) llama por debajo
a `RobotSimulado.para_actitud(...)` en vez de crear el robot con los
valores por defecto, así que la voz ya varía automáticamente según la
actitud elegida en `--actitud`.

**Nota:** `pyttsx3` no controla el tono/pitch de forma fiable en Windows,
así que de momento solo varían velocidad y volumen. En el robot real
(B7) se podrán ajustar más parámetros con `ALTextToSpeech`.
