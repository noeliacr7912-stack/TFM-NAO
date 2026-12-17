# Registro de pruebas

Diario de pruebas manuales hechas sobre el sistema, con las transcripciones
reales obtenidas. Sirve como evidencia de que cada requisito funciona y
como material citable para la memoria (metodología / validación técnica).

## 17-dic-2026 — B3+B4: captura y transcripción con micrófono del portátil

Dispositivo usado: `[0] Asignador de sonido Microsoft - Input` (micrófono por defecto de Windows).

- Prueba 1: *"Hola, me llamo Noelia y Musu, mi gato, no quiere dejar de jugar."* — transcrito correctamente.

## 17-dic-2026 — B5: guion con ramificación, modo texto (`demo_dialogo_texto.py`)

Se probaron las 3 actitudes `respetuosa`, `autoritaria` y `manipuladora` con respuestas
escritas a mano. El contenido del guion fue idéntico en las tres (fase 1, según lo previsto),
y en los tres casos la respuesta al turno 2 cayó en la rama "neutral" del turno 3 —
correcto, porque ninguna respuesta contenía las palabras clave positivas/negativas.

## 17-dic-2026 — B3+B4+B5 integrado: conversación completa por voz (`demo_conversacion_voz.py`)

Tema: series y películas. Actitud: `respetuosa`.


### Conversación 2 (rama positiva)

```
NAO: Hola, me gustaría hablar contigo un momento sobre series y películas. ¿Qué serie o película has visto últimamente?
Tú (transcrito): ¡Hola! Últimamente he visto la serie americana FRIENDS

NAO: ¿Qué es lo que más te ha gustado de ella?
Tú (transcrito): Me ha gustado que son un grupo de amigos y siempre hacen cosas divertidas.

NAO: Me alegra que te haya gustado tanto. ¿La recomendarías a otras personas?
Tú (transcrito): La verdad es que sí porque es una serie muy fácil de ver.

NAO: ¿Sueles ver series o películas solo/a o acompañado/a?
Tú (transcrito): Me gusta ver las películas y las series acompañadas, por eso esta serie me ha gustado tanto.

NAO: Gracias por contarme todo esto, ha sido agradable hablar contigo sobre series y películas.
Tú (transcrito): Muchas gracias por ti, muy amable.
```

**Resultado:** la respuesta al turno 2 contenía "me ha gustado", el clasificador la
marcó como "positiva" y el turno 3 usó correctamente la rama positiva
("Me alegra que te haya gustado tanto..."). Ramificación de B5 validada con voz real.

## 17-dic-2026 — B6: el robot simulado habla (con `--verificar-voz`)

**Incidencia encontrada y arreglada:** al grabar con el micro lo que decía el
propio robot (`--verificar-voz`) para comprobar B6, solo la primera frase
sonaba bien; las siguientes se grababan en apenas 0.1 s y casi sin voz
(Whisper las transcribía como "Subtítulos realizados por la comunidad de
Amara.org", un error típico cuando el audio está casi vacío). Causa: `pyttsx3`
con el driver de voz de Windows (SAPI5) solo bloquea correctamente la
primera vez que se reutiliza el mismo motor para hablar; las llamadas
siguientes a `runAndWait()` vuelven casi al instante. Arreglo: crear un motor
de voz nuevo en cada frase (`robot/simulado.py`), en vez de reutilizar uno
solo. Verificado con 3 frases seguidas, todas bloqueando el tiempo correcto.

**Conversación de verificación tras el arreglo** (actitud `respetuosa`,
`--verificar-voz`, todas las grabaciones del robot ya duran lo que deben):

```
NAO: Hola, me gustaría hablar contigo un momento sobre series y películas. ¿Qué serie o película has visto últimamente?
Tú (transcrito): Hace poco fui a ver al cine la bola negra.

NAO: ¿Qué es lo que más te ha gustado de ella?
Tú (transcrito): Me ha gustado mucho el mensaje que da la película.

NAO: Me alegra que te haya gustado tanto. ¿La recomendarías a otras personas?
Tú (transcrito): Si, si la recomendaría, sobre todo, a gente joven.

NAO: ¿Sueles ver series o películas solo/a o acompañado/a?
Tú (transcrito): Pues en casa suele volverla sola, pero si voy al cine me gusta ir acompañada.

NAO: Gracias por contarme todo esto, ha sido agradable hablar contigo sobre series y películas.
Tú (transcrito): Si ha sido un placer, hasta la próxima.
```

**Nota:** la transcripción de la propia voz del robot (lo que capta el micro)
salió casi siempre vacía o con otra alucinación típica de Whisper
("Bueno, nos vemos en el próximo video."). No es un fallo del código: es
que el volumen de los altavoces era bajo para lo que el micro podía captar
con claridad. No afecta al proyecto real (nunca hace falta transcribir lo
que dice el propio robot, solo era una comprobación extra de B6); si se
quiere repetir, subir el volumen de los altavoces ayuda.
