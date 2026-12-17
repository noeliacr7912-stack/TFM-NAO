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

### Conversación 1

```
NAO: Hola, me gustaría hablar contigo un momento sobre series y películas. ¿Qué serie o película has visto últimamente?
Tú (transcrito): hola tú crees que si esta noche nos damos un masaje mi novia y yo nos quedaremos más relajadas

NAO: ¿Qué es lo que más te ha gustado de ella?
Tú (transcrito): No te había leído. Mi serie favorita, últimamente, es Friens.

NAO: Entiendo. ¿Qué tipo de series o películas sueles preferir?
Tú (transcrito): a mí me gustan bet series en italiano

NAO: ¿Sueles ver series o películas solo/a o acompañado/a?
Tú (transcrito): Me gustan ver las películas y las series acompañadas.

NAO: Gracias por contarme todo esto, ha sido agradable hablar contigo sobre series y películas.
Tú (transcrito): Gracias.
```

**Nota:** la respuesta transcrita del primer turno no se corresponde con lo dicho
(parece una alucinación del modelo "small" de Whisper ante un audio poco claro).
No afectó al resultado porque el turno 1 no se clasifica, pero es un recordatorio
de que la transcripción puede fallar — a tener en cuenta para las sesiones reales
(usar un modelo mayor, o pedir a los participantes que hablen claro y cerca del micro).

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
