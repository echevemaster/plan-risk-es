# Guía para escribir las descripciones

Archivo generado con `python -m src.briefs`. No lo edite a mano.

Sirve para que personas escriban su propia versión de cada caso. Cada ficha indica el archivo donde va el texto.
Después, agregue la versión a `examples` en el caso, con `"author": "human"` y su país. Pautas:

- Escriba como lo contaría a otra persona, sin copiar la tabla ni seguir su orden.
- Incluya todas las tareas, sus duraciones, qué depende de qué y el plazo.
- Puede escribir números en palabras o usar semanas, si equivalen (1 semana = 5 días hábiles).
- Si una duración dice «no se sabe», no la invente: puede decirlo o directamente no mencionarla.
- No use un LLM para redactar ni corregir. Los errores naturales sirven.

## cafe-opening-ar-chat

- **Situación:** Apertura de un café en la Ciudad de Buenos Aires. El plazo es hasta abrir con la habilitación provisoria.
- **Estilo:** mensaje de chat
- **Plazo:** 40 días hábiles
- **Archivo:** `data/descriptions/cafe-opening-ar-chat-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Consulta de uso permitido | 1 días, entre 1 y 2 | ninguna |
| Inscripción en ARCA e Ingresos Brutos | 3 días, entre 1 y 7 | ninguna |
| Firma del alquiler del local | 5 días, entre 3 y 10 | empieza cuando termina «Consulta de uso permitido» |
| Reforma del baño | 15 días, entre 10 y 20 | empieza cuando termina «Firma del alquiler del local» |
| Cambio de pisos | 7 días, entre 5 y 10 | empieza cuando termina «Reforma del baño» |
| Pintura | 4 días, entre 3 y 5 | empieza cuando termina «Cambio de pisos» |
| Declaración de autoprotección contra incendios | 4 días, entre 2 y 8 | empieza cuando termina «Firma del alquiler del local» |
| Presentación de la habilitación | 2 días, entre 1 y 4 | empieza cuando termina «Inscripción en ARCA e Ingresos Brutos»; empieza cuando termina «Declaración de autoprotección contra incendios» |
| Armado del local y apertura | 3 días, entre 2 y 5 | empieza cuando termina «Pintura»; empieza cuando termina «Presentación de la habilitación» |

## cafe-opening-ar-voice-missing

- **Situación:** Apertura de un café en la Ciudad de Buenos Aires. El plazo es hasta abrir con la habilitación provisoria.
- **Estilo:** audio transcrito
- **Plazo:** 40 días hábiles
- **Archivo:** `data/descriptions/cafe-opening-ar-voice-missing-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Consulta de uso permitido | 1 días, entre 1 y 2 | ninguna |
| Inscripción en ARCA e Ingresos Brutos | 3 días, entre 1 y 7 | ninguna |
| Firma del alquiler del local | 5 días, entre 3 y 10 | empieza cuando termina «Consulta de uso permitido» |
| Reforma del baño | no se sabe | empieza cuando termina «Firma del alquiler del local» |
| Cambio de pisos | 7 días, entre 5 y 10 | empieza cuando termina «Reforma del baño» |
| Pintura | 4 días, entre 3 y 5 | empieza cuando termina «Cambio de pisos» |
| Declaración de autoprotección contra incendios | 4 días, entre 2 y 8 | empieza cuando termina «Firma del alquiler del local» |
| Presentación de la habilitación | 2 días, entre 1 y 4 | empieza cuando termina «Inscripción en ARCA e Ingresos Brutos»; empieza cuando termina «Declaración de autoprotección contra incendios» |
| Armado del local y apertura | 3 días, entre 2 y 5 | empieza cuando termina «Pintura»; empieza cuando termina «Presentación de la habilitación» |

## conference-formal

- **Situación:** Organización de una conferencia de tecnología. El plazo es hasta tener todo montado.
- **Estilo:** correo formal
- **Plazo:** 60 días hábiles
- **Archivo:** `data/descriptions/conference-formal-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Reserva del lugar | 15 días, entre 8 y 25 | ninguna |
| Confirmación de oradores | 20 días, entre 14 y 35 | ninguna |
| Búsqueda de auspiciantes | 30 días, entre 20 y 45 | ninguna |
| Armado del programa | 5 días, entre 3 y 10 | empieza cuando termina «Confirmación de oradores» |
| Venta de entradas | 25 días, entre 20 y 30 | empieza cuando termina «Reserva del lugar»; empieza cuando termina «Armado del programa» |
| Impresión de materiales | 10 días, entre 6 y 16 | empieza cuando termina «Armado del programa»; empieza cuando termina «Búsqueda de auspiciantes» |
| Contratación de sonido y video | 8 días, entre 4 y 15 | empieza cuando termina «Reserva del lugar» |
| Montaje | 2 días, entre 1 y 3 | empieza cuando termina «Venta de entradas»; empieza cuando termina «Impresión de materiales»; empieza cuando termina «Contratación de sonido y video» |

## conference-voice-missing

- **Situación:** Organización de una conferencia de tecnología. El plazo es hasta tener todo montado.
- **Estilo:** audio transcrito
- **Plazo:** 60 días hábiles
- **Archivo:** `data/descriptions/conference-voice-missing-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Reserva del lugar | 15 días, entre 8 y 25 | ninguna |
| Confirmación de oradores | 20 días, entre 14 y 35 | ninguna |
| Búsqueda de auspiciantes | no se sabe | ninguna |
| Armado del programa | 5 días, entre 3 y 10 | empieza cuando termina «Confirmación de oradores» |
| Venta de entradas | 25 días, entre 20 y 30 | empieza cuando termina «Reserva del lugar»; empieza cuando termina «Armado del programa» |
| Impresión de materiales | 10 días, entre 6 y 16 | empieza cuando termina «Armado del programa»; empieza cuando termina «Búsqueda de auspiciantes» |
| Contratación de sonido y video | 8 días, entre 4 y 15 | empieza cuando termina «Reserva del lugar» |
| Montaje | 2 días, entre 1 y 3 | empieza cuando termina «Venta de entradas»; empieza cuando termina «Impresión de materiales»; empieza cuando termina «Contratación de sonido y video» |

## house-move-chat

- **Situación:** Mudanza de una familia a un departamento alquilado.
- **Estilo:** mensaje de chat
- **Plazo:** 18 días hábiles
- **Archivo:** `data/descriptions/house-move-chat-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Firma del contrato de alquiler | 5 días, entre 3 y 9 | ninguna |
| Embalaje de las cosas | 6 días, entre 4 y 10 | ninguna |
| Pintura del departamento nuevo | 3 días, entre 2 y 6 | empieza cuando termina «Firma del contrato de alquiler» |
| Contratación del flete | 2 días, entre 1 y 4 | empieza cuando termina «Firma del contrato de alquiler» |
| Instalación de internet | 10 días, entre 5 y 20 | empieza cuando termina «Firma del contrato de alquiler» |
| Traslado | 1 días, entre 1 y 2 | empieza cuando termina «Embalaje de las cosas»; empieza cuando termina «Pintura del departamento nuevo»; empieza cuando termina «Contratación del flete» |
| Limpieza y entrega del departamento anterior | 2 días, entre 1 y 3 | empieza cuando termina «Traslado» |

## house-move-voice-missing

- **Situación:** Mudanza de una familia a un departamento alquilado.
- **Estilo:** audio transcrito
- **Plazo:** 18 días hábiles
- **Archivo:** `data/descriptions/house-move-voice-missing-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Firma del contrato de alquiler | 5 días, entre 3 y 9 | ninguna |
| Embalaje de las cosas | 6 días, entre 4 y 10 | ninguna |
| Pintura del departamento nuevo | 3 días, entre 2 y 6 | empieza cuando termina «Firma del contrato de alquiler» |
| Contratación del flete | 2 días, entre 1 y 4 | empieza cuando termina «Firma del contrato de alquiler» |
| Instalación de internet | no se sabe | empieza cuando termina «Firma del contrato de alquiler» |
| Traslado | 1 días, entre 1 y 2 | empieza cuando termina «Embalaje de las cosas»; empieza cuando termina «Pintura del departamento nuevo»; empieza cuando termina «Contratación del flete» |
| Limpieza y entrega del departamento anterior | 2 días, entre 1 y 3 | empieza cuando termina «Traslado» |

## house-move-mx-chat

- **Situación:** Mudanza de una familia a un departamento alquilado.
- **Estilo:** mensaje de chat
- **Plazo:** 18 días hábiles
- **Archivo:** `data/descriptions/house-move-mx-chat-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Firma del contrato de alquiler | 5 días, entre 3 y 9 | ninguna |
| Embalaje de las cosas | 6 días, entre 4 y 10 | ninguna |
| Pintura del departamento nuevo | 3 días, entre 2 y 6 | empieza cuando termina «Firma del contrato de alquiler» |
| Contratación del flete | 2 días, entre 1 y 4 | empieza cuando termina «Firma del contrato de alquiler» |
| Instalación de internet | 10 días, entre 5 y 20 | empieza cuando termina «Firma del contrato de alquiler» |
| Traslado | 1 días, entre 1 y 2 | empieza cuando termina «Embalaje de las cosas»; empieza cuando termina «Pintura del departamento nuevo»; empieza cuando termina «Contratación del flete» |
| Limpieza y entrega del departamento anterior | 2 días, entre 1 y 3 | empieza cuando termina «Traslado» |

## restaurant-opening-mx-formal

- **Situación:** Apertura de un restaurante pequeño en México, sin venta de alcohol.
- **Estilo:** correo formal
- **Plazo:** 75 días hábiles
- **Archivo:** `data/descriptions/restaurant-opening-mx-formal-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Alta en el RFC | 1 días, entre 1 y 3 | ninguna |
| Constancia de uso de suelo | 10 días, entre 5 y 20 | ninguna |
| Renta del local | 5 días, entre 3 y 10 | empieza cuando termina «Constancia de uso de suelo» |
| Adecuación de la cocina | 20 días, entre 15 y 30 | empieza cuando termina «Renta del local» |
| Aviso de funcionamiento ante COFEPRIS | 1 días, entre 1 y 2 | empieza cuando termina «Alta en el RFC»; empieza cuando termina «Renta del local» |
| Visto bueno de Protección Civil | 10 días, entre 5 y 15 | empieza cuando termina «Adecuación de la cocina» |
| Contratación y capacitación del personal | 12 días, entre 8 y 20 | empieza cuando termina «Adecuación de la cocina» |
| Licencia de funcionamiento | 18 días, entre 15 y 20 | empieza cuando termina «Visto bueno de Protección Civil»; empieza cuando termina «Aviso de funcionamiento ante COFEPRIS» |
| Preparativos finales y apertura | 2 días, entre 1 y 4 | empieza cuando termina «Licencia de funcionamiento»; empieza cuando termina «Contratación y capacitación del personal» |

## restaurant-opening-mx-chat-missing

- **Situación:** Apertura de un restaurante pequeño en México, sin venta de alcohol.
- **Estilo:** mensaje de chat
- **Plazo:** 75 días hábiles
- **Archivo:** `data/descriptions/restaurant-opening-mx-chat-missing-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Alta en el RFC | 1 días, entre 1 y 3 | ninguna |
| Constancia de uso de suelo | no se sabe | ninguna |
| Renta del local | 5 días, entre 3 y 10 | empieza cuando termina «Constancia de uso de suelo» |
| Adecuación de la cocina | 20 días, entre 15 y 30 | empieza cuando termina «Renta del local» |
| Aviso de funcionamiento ante COFEPRIS | 1 días, entre 1 y 2 | empieza cuando termina «Alta en el RFC»; empieza cuando termina «Renta del local» |
| Visto bueno de Protección Civil | 10 días, entre 5 y 15 | empieza cuando termina «Adecuación de la cocina» |
| Contratación y capacitación del personal | 12 días, entre 8 y 20 | empieza cuando termina «Adecuación de la cocina» |
| Licencia de funcionamiento | 18 días, entre 15 y 20 | empieza cuando termina «Visto bueno de Protección Civil»; empieza cuando termina «Aviso de funcionamiento ante COFEPRIS» |
| Preparativos finales y apertura | 2 días, entre 1 y 4 | empieza cuando termina «Licencia de funcionamiento»; empieza cuando termina «Contratación y capacitación del personal» |

## software-release-chat

- **Situación:** Sistema de turnos en línea con pagos para una clínica.
- **Estilo:** mensaje de chat
- **Plazo:** 55 días hábiles
- **Archivo:** `data/descriptions/software-release-chat-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Relevamiento de requisitos | 7 días, entre 5 y 12 | ninguna |
| Diseño de pantallas | 10 días, entre 7 y 15 | empieza cuando termina «Relevamiento de requisitos» |
| Desarrollo del backend | 20 días, entre 15 y 35 | empieza cuando termina «Relevamiento de requisitos» |
| Desarrollo del frontend | 18 días, entre 12 y 30 | empieza cuando termina «Diseño de pantallas» |
| Integración con la pasarela de pagos | 8 días, entre 5 y 20 | empieza cuando termina «Desarrollo del backend» |
| Pruebas | 10 días, entre 7 y 18 | empieza cuando termina «Desarrollo del frontend»; empieza cuando termina «Integración con la pasarela de pagos» |
| Manual de uso | 5 días, entre 3 y 8 | empieza a la par de «Pruebas» o después |
| Puesta en producción | 2 días, entre 1 y 4 | empieza cuando termina «Pruebas»; empieza cuando termina «Manual de uso» |

## software-release-notes-missing

- **Situación:** Sistema de turnos en línea con pagos para una clínica.
- **Estilo:** notas de reunión
- **Plazo:** 55 días hábiles
- **Archivo:** `data/descriptions/software-release-notes-missing-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Relevamiento de requisitos | 7 días, entre 5 y 12 | ninguna |
| Diseño de pantallas | 10 días, entre 7 y 15 | empieza cuando termina «Relevamiento de requisitos» |
| Desarrollo del backend | 20 días, entre 15 y 35 | empieza cuando termina «Relevamiento de requisitos» |
| Desarrollo del frontend | 18 días, entre 12 y 30 | empieza cuando termina «Diseño de pantallas» |
| Integración con la pasarela de pagos | no se sabe | empieza cuando termina «Desarrollo del backend» |
| Pruebas | 10 días, entre 7 y 18 | empieza cuando termina «Desarrollo del frontend»; empieza cuando termina «Integración con la pasarela de pagos» |
| Manual de uso | 5 días, entre 3 y 8 | empieza a la par de «Pruebas» o después |
| Puesta en producción | 2 días, entre 1 y 4 | empieza cuando termina «Pruebas»; empieza cuando termina «Manual de uso» |

## software-release-ar-voice

- **Situación:** Sistema de turnos en línea con pagos para una clínica.
- **Estilo:** audio transcrito
- **Plazo:** 55 días hábiles
- **Archivo:** `data/descriptions/software-release-ar-voice-human.txt`

| Tarea | Duración | Dependencias |
|---|---|---|
| Relevamiento de requisitos | 7 días, entre 5 y 12 | ninguna |
| Diseño de pantallas | 10 días, entre 7 y 15 | empieza cuando termina «Relevamiento de requisitos» |
| Desarrollo del backend | 20 días, entre 15 y 35 | empieza cuando termina «Relevamiento de requisitos» |
| Desarrollo del frontend | 18 días, entre 12 y 30 | empieza cuando termina «Diseño de pantallas» |
| Integración con la pasarela de pagos | 8 días, entre 5 y 20 | empieza cuando termina «Desarrollo del backend» |
| Pruebas | 10 días, entre 7 y 18 | empieza cuando termina «Desarrollo del frontend»; empieza cuando termina «Integración con la pasarela de pagos» |
| Manual de uso | 5 días, entre 3 y 8 | empieza a la par de «Pruebas» o después |
| Puesta en producción | 2 días, entre 1 y 4 | empieza cuando termina «Pruebas»; empieza cuando termina «Manual de uso» |
