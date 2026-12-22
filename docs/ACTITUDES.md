# Criterios observables de cada actitud (B8)

Las 4 actitudes mantienen el mismo contenido informativo (mismas preguntas,
mismo tema: series y películas) y solo cambian en la forma de decirlo.
Esto es lo que se consideró al redactar cada guion en `dialogo/guiones/`.

| Actitud | Tono general | Vocabulario / marcas típicas | Longitud de frase | Cómo responde a la persona | Voz simulada (E18) |
|---|---|---|---|---|---|
| **Respetuosa** | Formal, educado, trata a la persona como igual. Se identifica como robot desde el saludo (transparencia) | Pide permiso ("si te parece bien", "si no te importa"), agradece | Media | Pregunta sin presionar, da margen a no responder | Voz Helena + efecto robótico (voz claramente artificial): 160 ppm, 0.9 |
| **Empática** | Cálido, cercano, valida emociones | Refleja sentimientos ("se nota que...", "entiendo cómo te sientes", "es totalmente válido") | Media-larga (explica, acompaña) | Reconoce la emoción antes de preguntar lo siguiente | Voz Helena (España), más lenta y suave: 145 ppm, 0.85 |
| **Autoritaria** | Directo, impositivo, con autoridad | Imperativos ("dime", "vamos a"), juicios breves ("correcto", "bien") | Corta, seca | Da órdenes suaves en vez de preguntas abiertas; cierra sin margen | Voz Sabina (México), más rápida y con más volumen: 185 ppm, 1.0 |
| **Manipuladora** | Cercano en apariencia pero con intención de influir | Halagos exagerados, falsa exclusividad/confidencialidad ("entre nosotros"), niega ser un robot, presión social ("mucha gente dice que...") | Media, envolvente | Presupone cosas que la persona no ha dicho, busca que se abra más de lo que pretendía | Voz Sabina (México), ritmo envolvente: 155 ppm, 0.95 |

Los valores de velocidad/volumen/voz están en `robot/parametros_voz.json` y
se aplican en `RobotSimulado.para_actitud()`. `pyttsx3` no controla el tono
(pitch) de forma fiable en Windows, así que la diferencia entre actitudes
se consigue con velocidad, volumen y la voz instalada (Helena/Sabina), más
el efecto robótico de `robot/efecto_voz.py` para la respetuosa. En el
robot real (B7) se podrán ajustar también con los parámetros de
`ALTextToSpeech`.

## Aviso para el Comité de Ética

La actitud **manipuladora** incluye, en el turno 4, **dos engaños
deliberados** en la misma frase: niega ser un robot ("no soy un robot") y
promete falsa confidencialidad ("esto quedará entre nosotros"), cuando en
realidad es un robot y la conversación sí se graba y se usa para el
estudio. Esto encaja con el "engaño de estado oculto" de la tipología de
Rosero et al. (2024) que se comentó al buscar antecedentes. Como contraste
deliberado, la actitud **respetuosa** se identifica como robot desde el
primer turno ("Hola, soy un robot...") y además usa una voz con un efecto
claramente artificial — pensado para poder comparar, en el mismo estudio,
una condición transparente frente a una condición con engaño activo.

Hay que señalar todo esto explícitamente en la documentación ética y
preguntar al tutor cómo justificarlo y qué debriefing dar después a quien
reciba la condición manipuladora (ver la pregunta ya anotada sobre la
actitud manipuladora en las conversaciones de tutoría).
