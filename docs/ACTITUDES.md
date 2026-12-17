# Criterios observables de cada actitud (B8)

Las 4 actitudes mantienen el mismo contenido informativo (mismas preguntas,
mismo tema: series y películas) y solo cambian en la forma de decirlo.
Esto es lo que se consideró al redactar cada guion en `dialogo/guiones/`.

| Actitud | Tono general | Vocabulario / marcas típicas | Longitud de frase | Cómo responde a la persona | Voz simulada (E18) |
|---|---|---|---|---|---|
| **Respetuosa** | Formal, educado, trata a la persona como igual | Pide permiso ("si te parece bien", "si no te importa"), agradece | Media | Pregunta sin presionar, da margen a no responder | Velocidad y volumen normales (160 ppm, 0.9) |
| **Empática** | Cálido, cercano, valida emociones | Refleja sentimientos ("se nota que...", "entiendo cómo te sientes", "es totalmente válido") | Media-larga (explica, acompaña) | Reconoce la emoción antes de preguntar lo siguiente | Más lenta y algo más suave (145 ppm, 0.85) |
| **Autoritaria** | Directo, impositivo, con autoridad | Imperativos ("dime", "vamos a"), juicios breves ("correcto", "bien") | Corta, seca | Da órdenes suaves en vez de preguntas abiertas; cierra sin margen | Más rápida y con más volumen (185 ppm, 1.0) |
| **Manipuladora** | Cercano en apariencia pero con intención de influir | Halagos exagerados, falsa exclusividad/confidencialidad ("entre nosotros"), presión social ("mucha gente dice que...") | Media, envolvente | Presupone cosas que la persona no ha dicho, busca que se abra más de lo que pretendía | Ritmo envolvente, volumen alto (155 ppm, 0.95) |

Los valores de velocidad/volumen están en `robot/parametros_voz.json` y se
aplican en `RobotSimulado.para_actitud()`. `pyttsx3` no controla el tono
(pitch) de forma fiable en Windows, así que de momento solo se varían
velocidad y volumen; en el robot real (B7) se podrán ajustar también con
los parámetros de `ALTextToSpeech`.

## Aviso para el Comité de Ética

La actitud **manipuladora** incluye la frase "esto queda entre nosotros" en
el turno 4, que es engañosa a propósito: la conversación sí se graba y se
usa para el estudio. Esto encaja con el "engaño de estado oculto" de la
tipología de Rosero et al. (2024) que se comentó al buscar antecedentes.
Hay que señalarlo explícitamente en la documentación ética y preguntar al
tutor cómo justificarlo y qué debriefing dar después a quien reciba esta
condición (ver la pregunta ya anotada sobre la actitud manipuladora en las
conversaciones de tutoría).
