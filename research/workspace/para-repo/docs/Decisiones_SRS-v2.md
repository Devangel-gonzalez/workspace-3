# Decisiones pendientes para emitir el SRS v2

| Campo | Valor |
| --- | --- |
| Documento | DEC-SRS-PLAYBLAST-001 |
| Propósito | Enumerar las decisiones que el mantenedor debe tomar para limpiar y versionar el SRS como línea base estable (SRS v2) |
| Insumos | `SRS.md` (737 líneas) · `TDD-PLAYBLAST-001.md` · código verificado en `f00d655` |
| Fecha | 16 nov 2026 |
| Estado | **RESPONDIDO Y APLICADO.** Las 21 decisiones fueron contestadas el 16 nov 2026 y aplicadas en `SRS.md` v2.0. Ver §10 de este documento para el registro de respuestas y correcciones |

---

## 0. Cómo leer este documento

El precedente que citaste es exacto: el SRS hablaba de ZeroMQ y se corrigió a TCP (commit `a57c283`). Ese tipo de residuo —una decisión ya tomada que el SRS no refleja— es lo que se busca aquí. **Verificado: no queda ningún residuo de ZMQ/ZeroMQ en el SRS.** Lo que sí queda son otros nueve desfases del mismo tipo, más tres requisitos ausentes y un bloque de material no normativo.

**Importante sobre la naturaleza de estas decisiones.** La mayoría **no son decisiones nuevas**: son decisiones que ya se tomaron y aprobaron durante la auditoría y que el SRS todavía no recoge. Tu decisión consiste en confirmar que se propagan al SRS, no en volver a deliberarlas. Están marcadas como **[propagar]**. Las que sí requieren criterio nuevo porque el SRS nunca lo cubrió están marcadas como **[nueva]**.

Cada entrada indica: qué dice hoy el SRS, qué dice el código o el TDD, las opciones, la recomendación y qué secciones del SRS se tocan.

**Forma de responder**: basta una lista del tipo `DEC-01: a · DEC-02: a · …`. Donde quieras apartarte de la recomendación, indícalo y ajusto el TDD en consecuencia antes de tocar el SRS.

---

## 1. Resumen — 21 decisiones

| ID | Tema | Tipo | Recomendación |
| --- | --- | --- | --- |
| DEC-01 | Disparador de F2: selección vs arrastre | [propagar] | a — selección |
| DEC-02 | §5.4 vs §6.4: retención vs limpieza inmediata | [propagar] | a — limpieza inmediata |
| DEC-03 | Un hueso vs múltiples huesos | [propagar] | a — multi-hueso normativo |
| DEC-04 | Contrato de mensaje: matriz vs canales crudos | [propagar] | a — canales crudos + `rotation_mode` |
| DEC-05 | Canal: socket existente vs puerto separado | [propagar] | a — puerto separado |
| DEC-06 | §1.4 «no altera permisos» vs gate host-only | [propagar] | a — reformular §1.4 |
| DEC-07 | UUIDs idénticos: ¿requisito firme? | [propagar] | a — firme, se corrige el código |
| DEC-08 | Modos de conexión documentados | [propagar] | a — tres modos + elección del usuario |
| DEC-09 | Sin Acción: conducción directa vs crear Acción | [propagar] | a — conducción directa |
| DEC-10 | Invención de curvas F como requisito explícito | [nueva] | a — requisito explícito |
| DEC-11 | Selección del Cliente (INV-3) en el SRS | [nueva] | a — añadir a §3 |
| DEC-12 | Preservación de visibilidad/restricción | [nueva] | a — añadir requisito nuevo |
| DEC-13 | §8.3 tabla de pesos: normativa u orientativa | [propagar] | a — orientativa |
| DEC-14 | Referencias a Phantom Keyframe Mode | [nueva] | a — reservadas y marcadas |
| DEC-15 | Auto-keying fuera de alcance de R1 | [nueva] | a — nota explícita |
| DEC-16 | Alcance de red: LAN vs internet | [propagar] | a — LAN + misma máquina |
| DEC-17 | Versionado y trazabilidad del SRS v2 | [nueva] | a — v2.0 con changelog |
| DEC-18 | Apéndice no normativo (roadmap, War Thunder, chat) | [nueva] | a — retirar; roadmap a fichero propio |
| DEC-19 | Título y naturaleza del documento | [nueva] | a — SRS con identidad y versión |
| DEC-20 | Pseudocódigo y rutas: estatus normativo | [nueva] | a — ilustrativos, corregidos |
| DEC-21 | §1.1 identidad del addon base vs producto | [nueva] | a — atribución + identidad propia |

---

## 2. Bloque A — Comportamiento descrito que ya no coincide con el código

### DEC-01 · Disparador de la Funcionalidad 2 [propagar]

**SRS hoy.** §5.3 Paso 1: «El Host presiona R, G o S para iniciar una transformación interactiva. Se detecta el inicio de la transformación. Se envía… "start"». §5.8: la transición `IDLE → INTERACTING` se etiqueta «Host inicia transformación R/G/S». §6.2 Fase 1 y §6.3 repiten lo mismo. §12 lo resume igual.

**Código y TDD.** `_stream_wanted()` (`live_sync.py:537`) devuelve verdadero cuando hay armadura activa en modo POSE **con un hueso seleccionado**, sin exigir arrastre. El stream arranca por selección y termina por deselección. Es la enmienda **E-11**, y es lo que permite que el overlay siga al hueso seleccionado y al `frame_current` del Host cuando hace scrub. El gate de arrastre existe aparte y solo silencia `porcelain` (`handlers.py:170-174`).

**Opciones.**
- **a)** Reescribir el disparador como selección de hueso en modo POSE; el arrastre pasa a ser un caso dentro del stream, no su condición de apertura.
- b) Mantener el disparador por arrastre. Implicaría cambiar el código y perder el seguimiento del scrub y la visualización de la pose seleccionada sin arrastrar.

**Recomendación: a.** Es el comportamiento que pediste y el que ya funciona.

**Toca:** §5.3, §5.8, §6.1, §6.2, §6.3, §12. **Atención a un efecto secundario**: con disparador por selección, F2 puede estar activa mientras F1 también publica (por ejemplo, el Host cambia una propiedad con un hueso seleccionado). La frase de §6.1 «nunca actúan simultáneamente» debe reformularse: lo que no coexiste es *publicar la misma transformación*, no las dos funcionalidades en general.

### DEC-02 · Retención del keyframe temporal: §5.4 contradice a §6.4 [propagar]

**SRS hoy.** §5.4 pasos 10-12: «El keyframe temporal se mantiene momentáneamente. El commit/push real por porcelain llega y actualiza la animación… El keyframe temporal se limpia y es reemplazado por los datos reales». §6.4 punto 3: «El Cliente debe procesar primero la señal "end" (limpiar el keyframe temporal) y luego aplicar los datos del repositorio».

**Código y TDD.** Son dos órdenes opuestos sobre el mismo evento. La enmienda **E-12** fijó que **R1 sigue §6.4** (end → restaurar → push) y que la retención de §5.4 se difiere como *grace-period* (D-05). El flicker menor resultante se acepta y se registra como **KI-01**.

**Opciones.**
- **a)** Reescribir §5.4 con el orden de §6.4 y trasladar la retención a un requisito futuro explícito.
- b) Mantener la retención como normativa de R1. Implicaría implementar el grace-period ahora, que es justo lo que se decidió diferir.

**Recomendación: a.** **Toca:** §5.4, §6.4, §6.5, §9.2, §9.11.

### DEC-03 · Número de huesos por stream [propagar]

**SRS hoy.** §5.3 y §5.7 hablan de «Nombre del hueso» en singular. §9.4 trata el multi-hueso como robustez hipotética: «Aunque en la práctica Blender solo permite una transformación interactiva a la vez, el sistema debe ser robusto y capaz de manejar múltiples keyframes temporales si fuera necesario».

**Código y TDD.** El streamer mantiene un registro por hueso (`_bones`) y emite `start`/`update`/`end` por cada hueso seleccionado; el applier mantiene un `_BoneEdit` por clave `(armature_uuid, bone_name)`. La enmienda **E-08** convirtió el multi-hueso en requisito real, no en robustez opcional: la selección múltiple es un caso normal de trabajo.

**Opciones.**
- **a)** Multi-hueso como requisito normativo; §9.4 deja de ser hipotético.
- b) Mantener un solo hueso.

**Recomendación: a.** **Toca:** §5.3, §5.7, §9.4. §8.5 («un solo keyframe temporal por hueso») sigue siendo correcto y no cambia.

### DEC-04 · Contrato del mensaje TCP [propagar]

**SRS hoy.** §5.7 muestra un único ejemplo con `matrix_basis` e `is_cancelled`, y dice que `end` «**puede** incluir frame y bone_name para identificación». §5.3 Paso 2 lista solo «Matriz de transformación (matrix_basis)».

**Código y TDD.** El mensaje real es plano e incluye `location`, `rotation`, `scale`, **`rotation_mode`** y `matrix_basis` (este último por compatibilidad). `end` **incluye siempre `frame`**, y `bone_name`/`armature_uuid` son **obligatorios en los tres tipos**: `ClientPoseApplier.apply` descarta el mensaje si falta alguno. La enmienda **E-06** añadió los canales crudos precisamente para preservar el modo de rotación y las vueltas múltiples de los euler.

**Opciones.**
- **a)** Actualizar §5.7 al esquema real, con `rotation_mode` y campos obligatorios.
- b) Mantener solo matriz. Perdería la fidelidad de rotación que ya está resuelta.

**Recomendación: a.** **Toca:** §5.3, §5.7, §12. El esquema verificado está en TDD §17.F y puede copiarse literalmente.

### DEC-05 · Canal del Live Sync: ¿socket existente o puerto propio? [propagar]

**SRS hoy.** §5.10: «`libs/replication/session.py` o equivalente — **Inyectar la escucha del canal "live_sync" en el socket TCP existente**».

**Código y TDD.** El Live Sync abre un **socket independiente en `puerto_base + 1`** (`live_sync.PORT_OFFSET = 1`), con su propio framing y sus propios hilos. No comparte el socket de la réplica. El multiplexado en un único canal está registrado como trabajo diferido (D-15).

**Opciones.**
- **a)** Documentar el canal separado con su puerto, y dejar el multiplexado como evolución futura.
- b) Exigir el socket compartido. Implicaría rediseñar el transporte y reintroducir el acoplamiento que el canal separado evita.

**Recomendación: a.** **Toca:** §5.2, §5.10, §8.4, §11. **Consecuencia que conviene declarar en el SRS**: la operación remota directa requiere **dos** puertos abiertos, no uno (ya recogido en TDD §14.3).

---

## 3. Bloque B — Coherencia interna y permisos

### DEC-06 · §1.4 «no altera el sistema de permisos» vs el gate host-only [propagar]

**SRS hoy.** §1.4: «La modificación que estamos implementando **no altera este sistema de permisos**; el Host sigue siendo el propietario de los data blocks y el Cliente actúa como receptor pasivo».

**Código y TDD.** §4.7 del propio SRS ya usa `can_publish(node, username, check_common, host_peer)`, y el código rechaza publicar si `not host_peer` (`handlers.py:155-156`). Eso **sí añade** una regla nueva: la propiedad por sí sola no basta, porque la biblioteca acepta `RP_COMMON` para cualquier peer. Es la única forma de cumplir tu regla «los clientes no pueden ni deben pushear nada» (INV-1).

**Opciones.**
- **a)** Reformular §1.4: se conserva el sistema de propiedad y bloqueo, y **se añade encima** una puerta por rol que impide al Cliente publicar.
- b) Retirar la puerta por rol. Violaría INV-1.

**Recomendación: a.** **Toca:** §1.4, §4.7.

### DEC-07 · §2.2.3 «los mismos UUIDs que en el Host» [propagar]

**SRS hoy.** §2.2 paso 3: «Al conectarse… **asigna los mismos UUIDs que en el Host** para mantener la coherencia de rastreo».

**Código y TDD.** No se cumple: `ID.uuid` se registra con `SKIP_SAVE` (`__init__.py:49-51`), así que ningún UUID sobrevive a guardar/reabrir, y la correlación tras la carga cae en emparejado por nombre. Es la raíz de **DEF-01/DEF-02** (duplicados `.001`, armadura desconectada de su Action). El TDD lo trata como defecto a corregir vía **D-39**, no como requisito a relajar.

**Opciones.**
- **a)** Mantenerlo como requisito firme y corregir el código.
- b) Relajarlo a «identidad resuelta por nombre o UUID». Legitimaría el defecto de duplicación y dejaría sin criterio de aceptación la jerarquía de colecciones.

**Recomendación: a.** **Toca:** §2.2. **Efecto colateral que conviene revisar**: §9.8, §9.9 y §9.10 ofrecen como salida «el cliente simplemente se debe crear otra copia del .blend original y reconectarse». Es un paliativo de usuario, no un requisito; con D-39 resuelto debería reformularse como último recurso, no como comportamiento esperado.

### DEC-08 · Modos de conexión que se documentan [propagar]

**SRS hoy.** §2.1 describe un único escenario: el Cliente «Abre una copia del .blend hecha por el usario».

**Código y TDD.** La auditoría estableció **tres modos** y la elección del usuario (D-45: purgar la escena, escribir en la misma escena, o abrir en una escena nueva), con las decisiones de incorporación D-40a/D-41/D-41a/D-41b. El código ya tiene dos rutas de limpieza: `clean_scene()` al conectar sin contraseña de admin (`operators.py:346`) y al hostear con `init_method='EMPTY'` (`:412`), con default `BLEND`. La enmienda **E-01** registró que §2.1 describe solo un modo.

**Opciones.**
- **a)** Documentar los tres modos y la elección del usuario, con la restricción de no alterar la jerarquía de colecciones ni crear colección de sesión.
- b) Mantener solo el modo copia. Dejaría sin especificar los otros dos, que son los que producen los defectos de jerarquía observados.

**Recomendación: a.** **Toca:** §2.1, §2.2, y una subsección nueva de incorporación de escena.

### DEC-09 · Cliente sin Acción asignada [propagar]

**SRS hoy.** §9.5: «Puede simplemente aplicar la matriz directamente al hueso sin necesidad de keyframes, **o crear una Acción** para alojar el keyframe».

**Código y TDD.** La enmienda **E-09** declaró inválida la segunda opción para R1. El código conduce el hueso directamente de forma reversible (`_set_bone_transform`, con `direct_matrix` como respaldo) y **no crea ninguna Acción**; lo registra en el log para diagnóstico.

**Opciones.**
- **a)** Dejar solo la conducción directa y reversible.
- b) Permitir crear una Acción. Añadiría datos al `.blend` del Cliente y tensionaría §3.3.

**Recomendación: a.** **Toca:** §9.5, y conviene una nota en §3.3.

---

## 4. Bloque C — Requisitos que el SRS nunca cubrió

### DEC-10 · Invención de curvas F [nueva]

**SRS hoy.** §5.6 distingue dos casos: existe keyframe en el frame del Host (Caso A) o no existe (Caso B). **No contempla que la curva F no exista.** §9.6 lo da por resuelto «por los casos anteriores».

**Código y TDD.** Cuando `fcurves.find(data_path, index)` devuelve `None`, el overlay **crea la curva** y la anota en `created_curves`. Cubre huesos con solo `location` keyeado y huesos sin ningún keyframe. Declaraste que esto es **feature core** y que ya funcionaba antes del TDD. Es el eje de **X-01**: ninguna curva inventada se poda mientras el keyframe temporal siga vivo.

**Opciones.**
- **a)** Añadir el caso explícitamente (curva inexistente → se crea, se anota su procedencia, y no se poda con overlay vivo).
- b) Dejarlo implícito. Riesgo real: sin requisito escrito, una futura «limpieza» puede eliminar el comportamiento y parecer una mejora.

**Recomendación: a.** Es la decisión que mejor protege la característica que defendiste. **Toca:** §5.6 (nuevo Caso C), §7.9, §9.6.

### DEC-11 · El Cliente puede seleccionar armaduras y huesos [nueva]

**SRS hoy.** No lo dice en ninguna parte. §3 enumera prohibiciones, pero no afirma este derecho.

**Código y TDD.** Es **INV-3**: el Cliente puede seleccionar armaduras y huesos, incluso los que el Host edita, para ver los keyframes generándose en vivo. Hoy el código lo contradice: `DynamicRightSelectTimer` fija `obj.hide_select = not is_node_readonly(uuid)` cada 0.1 s (`timers.py:313-318`). Lo confirmaste explícitamente en el «Mensaje II» del apéndice del SRS.

**Opciones.**
- **a)** Añadir a §3 una restricción afirmativa: la protección es sobre los **datos**, no sobre la **interacción**; la seleccionabilidad del Cliente no se gobierna por propiedad ni por solo-lectura.
- b) Dejarlo solo en el TDD. El SRS seguiría sin el criterio que invalida al temporizador.

**Recomendación: a.** **Toca:** §3 (nueva subsección), y enlaza con DD-03.

### DEC-12 · Preservación del estado de vista del Host [nueva]

**SRS hoy.** **No existe ningún requisito** sobre visibilidad ni restricción. El SRS no pide en ningún sitio que el Cliente reproduzca lo que el Host tiene oculto.

**Código y TDD.** Es el bug que confirmaste. Y el mapeo del código dio la causa exacta: esas propiedades **nunca se serializan**. `BlObject.dump` incluye `hide_render` pero no `hide_viewport` ni `hide_select`; `BlCollection.dump` solo lleva `name` e `instance_offset`; `BlArmature.dump` lleva `layers` (legado 3.x) pero no `Bone.hide` ni la visibilidad de bone collections; no hay serialización de `ViewLayerCollection.exclude`. Lo corrige **DD-03**.

**Opciones.**
- **a)** Añadir un requisito normativo que cubra las cuatro capas: objeto, colección, view layer y **DATA de armadura** (huesos y bone collections), con la nota de que la visibilidad de huesos no vive en la pose.
- b) Dejarlo solo en el TDD. El defecto seguiría sin requisito al que trazarse, que es exactamente cómo pudo pasar desapercibido.

**Recomendación: a.** **Toca:** §3 o §4, subsección nueva. Es, junto con DEC-10, la incorporación de mayor valor del SRS v2.

---

## 5. Bloque D — Alcance y versionado

### DEC-13 · Tabla de pesos de §8.3 [propagar]

**SRS hoy.** §8.3 tabla con «¿Conviene Live Sync?»: `mesh`, `image`, `volume` marcados ❌ No. El propio texto se contradice a media frase: «(aunque en realidad el toggle es el quele permite al usuario elegir)».

**Código y TDD.** No hay filtro por peso: el usuario arma lo que quiere. Además `update_external_dependencies` publica `Image` automáticamente sin consultar el toggle (**DEF-03**). **DD-37** declaró §8.3 orientativa.

**Opciones.**
- **a)** Marcar la tabla como **orientativa** (recomendación de uso, no restricción).
- b) Hacerla normativa. Obligaría a bloquear tipos pesados contra la elección del usuario.

**Recomendación: a.** **Toca:** §8.3.

### DEC-14 · Referencias a Phantom Keyframe Mode [nueva]

**SRS hoy.** Tres cláusulas condicionales incrustadas: §3.5 «(A no ser que el modo `Phantom Keyframe Mode` diga lo contrario)», §6.2 «(Si no interfiere `Phantom Keyframe Mode`)», §7.9 «(Sí `Phantom Keyframe Mode` está desactivado)».

**Código y TDD.** La PKU es **posterior a R1**. En R1 el comportamiento es incondicional: no sobrevive ningún keyframe temporal.

**Opciones.**
- **a)** Mantener las cláusulas pero marcadas como **reservadas para una versión futura**, dejando el comportamiento de R1 incondicional y sin ambigüedad.
- b) Retirar toda mención a la PKU del SRS y llevarla al roadmap.
- c) Dejarlas como están. Un lector no puede determinar qué debe hacer R1.

**Recomendación: a**, con una nota de alcance al inicio. **Toca:** §3.5, §6.2, §7.9, §12.

### DEC-15 · Auto-keying [nueva]

**SRS hoy.** No se menciona en ningún sitio.

**Código y TDD.** Se decidió ignorar auto-key en R1 y corregirlo como bugfix dentro de la PKU («primero lo importante»).

**Opciones.**
- **a)** Añadir una nota explícita de fuera de alcance en R1, con la corrección prevista en la PKU.
- b) Seguir en silencio. Quien lea el SRS no sabrá si es un olvido o una exclusión deliberada.

**Recomendación: a.** **Toca:** §7 o la nota de alcance.

### DEC-16 · Alcance de red [propagar]

**SRS hoy.** §2.2 describe conectar por IP del Host sin acotar el ámbito. El apéndice (DD-XX) plantea el addon funcionando **por internet** con plug-and-play.

**Código y TDD.** **R1 = LAN + misma máquina.** Internet queda descartado para R1 y se retoma en una actualización posterior a la PKU, con relay propio sin cuentas si hay infraestructura. **Tailscale/ZeroTier no se retoman**: se descartan como requisito del producto por fricción de cuenta, no solo para R1 (DD-10, DD-11, D-15, D-38).

**Opciones.**
- **a)** Declarar el alcance de R1 como LAN + misma máquina, con internet como evolución posterior.
- b) Mantener internet como requisito. Bloquearía R1.

**Recomendación: a.** **Toca:** §2, §11, y la nota de alcance.

### DEC-17 · Versionado y trazabilidad [nueva]

**Opciones.**
- **a)** **SRS v2.0** con: encabezado de versión y fecha, sección de alcance de R1, changelog respecto a v1, y una tabla de trazabilidad que enlace cada cambio con la decisión del TDD que lo motiva (E-xx / D-xx / DD-xx). Retirar `README.MD` del repo en el mismo commit (D-45, que sigue pendiente porque el renombrado se ejecutó como copia).
- b) v1.1 incremental, sin changelog ni trazabilidad.

**Recomendación: a.** La trazabilidad es lo que evita que reaparezca el problema del ZMQ: cada afirmación del SRS queda anclada a una decisión fechada.

---

## 6. Bloque E — Estructura documental

### DEC-18 · Apéndice no normativo [nueva]

**SRS hoy.** De la línea 629 a la 737 (≈15% del documento) hay material que no es especificación:

| Líneas | Contenido | Observación |
| --- | --- | --- |
| 629-649 | Roadmap «True Level», **duplicado** en bloque `md` y en `<pre>` | Contiene marcadores `[REDACTED]` |
| 651-661 | Guía de misiles **TWS + Datalink de War Thunder** | ~~Texto ajeno al proyecto~~ **CORREGIDO (EM-01): es la analogía del propio mantenedor** para nombrar la fase de internet posterior a la PKU (`Datalink TWS Update`). Estaba aquí porque las notas provisionales no tenían otro sitio donde vivir |
| 663-674 | Chat en crudo: DD-XX, D-39…D-47 | Respuestas del mantenedor sin contexto |
| 676-718 | «# Mensaje»: H1…H9, DD-01…DD-11 | Ídem |
| 720-736 | «# Mensaje II» | Ídem; contiene la confirmación de INV-3 |

**Opciones.**
- **a)** Retirar todo el apéndice del SRS. Llevar el roadmap a un `ROADMAP.md` propio (una sola copia, sin duplicar). ~~El texto de War Thunder se elimina.~~ **CORREGIDO (EM-01): se TRASLADA a `ROADMAP.md` como rationale del nombre de la fase de internet. Borrarlo habría eliminado la justificación del nombre de un producto futuro.** El chat ya está consolidado en el TDD y no necesita conservarse en el SRS.
- b) Moverlo a un anexo explícitamente marcado como no normativo.
- c) Dejarlo. El SRS seguiría teniendo un 15% de material que un lector puede confundir con requisitos.

**Recomendación: a**, con la corrección EM-01. El contenido útil del chat ya está trazado en el TDD (§9, §17.H), así que no se pierde nada. **Nota**: antes de borrar, conviene rescatar la confirmación de INV-3 de la línea 722 → es la fuente de DEC-11.

**Respuesta del mantenedor: a**, con la aclaración de que el texto de War Thunder es suyo y es el rationale de naming. **Aplicado**: `ROADMAP.md` §4.2 lo conserva íntegro y sin editar, con una nota explícita de procedencia; §3.8 del SRS v2.0 recoge INV-3.

### DEC-19 · Título y naturaleza del documento [nueva]

**SRS hoy.** Línea 1: `# SRS: True Level: Playblast`. Línea 3: **«Documento de Diseño Técnico y Arquitectura»**. Líneas 5, 7 y 9: tres títulos más, redundantes.

**Opciones.**
- **a)** Un único título de SRS, subtítulo «Especificación de requisitos de software», versión 2.0, fecha y estado. El diseño técnico es el TDD, no el SRS.
- b) Mantener la cabecera actual.

**Recomendación: a.** **Toca:** líneas 1-9.

### DEC-20 · Estatus normativo del pseudocódigo y las rutas [nueva]

**SRS hoy.** El documento mezcla comportamiento esperado con pseudocódigo, nombres de propiedad y rutas de archivo, sin declarar qué es vinculante. Ejemplos de desfase acumulado: §4.2 muestra el handler *vanilla*; §4.5 nombra `multiuser_global_live_sync` en el WindowManager y un `properties.py` que no existe; §4.7 difiere del handler real; §5.10 y §10 usan `libs/replication/`, `session.py` y `rdp.py`, ninguno de los cuales existe.

**Código y TDD.** En la auditoría se fijó que **el comportamiento esperado es normativo; el pseudocódigo, las rutas y los nombres de función son ilustrativos**. El TDD v4.0 ya opera con esa regla (§0.3).

**Opciones.**
- **a)** Declarar esa regla en el encabezado del SRS y **corregir los nombres y rutas obviamente erróneos** (lista en la Parte B de este documento). El pseudocódigo se conserva como ayuda de lectura, marcado ilustrativo.
- b) Hacerlos normativos y sincronizarlos con el código. Reintroduce el acoplamiento que generó estos desfases y obliga a mantener el SRS en cada refactor.
- c) Eliminar todo el pseudocódigo y dejar solo comportamiento esperado. Documento más limpio, pero pierde valor didáctico.

**Recomendación: a.** Es la decisión estructural que evita que vuelva a pasar lo del ZMQ. **Toca:** encabezado, §4.2, §4.5, §4.7, §5.10, §10.

### DEC-21 · Identidad del addon base vs identidad del producto [nueva]

**SRS hoy.** §1.1 describe **Multi-User**: nombre, repo de GitLab, extensión, documentación, autor original y «Estado del addon: En desarrollo activo… Currently tested on Windows platform». Ese estado es el del upstream, no el del producto.

**Código y TDD.** El producto es `true_level_playblast`, «True Level: Playblast», versión 1.0.0, maintainer Soilent, GPL-3.0-or-later, mínimo Blender 4.5.0, plataformas probadas 5.2.0 LTS (actual) y 5.2.2. La atribución upstream está preservada en `LICENSE`.

**Opciones.**
- **a)** Conservar §1.1 como **atribución del addon base** (es correcto y debido) y añadir una subsección de **identidad del producto** con los datos del manifiesto.
- b) Sustituir §1.1 por la identidad del producto y perder el contexto de origen.

**Recomendación: a.** **Toca:** §1.1, §11.

**Respuesta del mantenedor: opción c, nueva** (no estaba ofertada): *«sustituir §1.1 por la identidad del producto pero mantener la atribución»*. Es una síntesis mejor que las dos opciones originales y se adopta. **Aplicado**: §1.1 del SRS v2.0 es la identidad del producto con los datos del manifiesto; la atribución de Multi-User se traslada íntegra a §1.5, y el `LICENSE` ya conserva ambos avisos de copyright.

---

## 7. Parte B — Correcciones factuales que no requieren decisión

Estas son erratas o datos desactualizados verificados contra el código. No hay nada que deliberar; se aplican al emitir v2. Las listo para que puedas aprobarlas en bloque.

| # | Ubicación | Hoy | Debe decir | Verificación |
| --- | --- | --- | --- | --- |
| B-01 | `SRS.md` del repo, líneas 1, 9, 632, 643 | «True Level: **Playback**» | «True Level: **Playblast**» | El manifiesto y D-18 dicen Playblast. **Es la única diferencia de contenido entre el SRS del repo y el que me entregaste** |
| B-02 | §5.3 Paso 2 | «canal **TPC** directo» | «canal TCP directo» | errata |
| B-03 | §2.1 tabla | «hecha por el **usario**» | «hecha por el usuario» | errata |
| B-04 | §2.1 tabla | «Se **usara** como reproductor» | «Se usará como reproductor» | errata |
| B-05 | §5.7 | «Formato **de** ilustrativo» | «Formato ilustrativo» | errata |
| B-06 | §8.3 | «el toggle es el **quele** permite» | «el que le permite» | errata |
| B-07 | §9.10 | «El usuario **tendra** que» | «tendrá que» | errata |
| B-08 | §4.5 | `**init**.py o properties.py` | `preferences.py` (la propiedad vive en `SessionProps`) | `__init__.py:46`; no existe `properties.py` |
| B-09 | §4.5 | propiedad `multiuser_global_live_sync` en el WindowManager | `WindowManager.session.global_live_sync` | `preferences.py:620` |
| B-10 | §4.5, §4.8, §10 | `draw_property()` dibuja los toggles | `draw_commit_control()` dibuja el toggle; `draw_property()` dibuja la fila del datablock | `ui.py:536` y `:560` |
| B-11 | §5.10 | `libs/replication/live_sync.py` | `live_sync.py` en la raíz del addon | árbol de `f00d655` |
| B-12 | §10 | `replication/session.py`, `replication/rdp.py` | `replication/interface.py`, `replication/protocol.py` | no existen esos ficheros |
| B-13 | §10 | árbol incompleto | faltan `timers.py`, `shared_data.py`, `preferences.py`, `utils.py`, `environment.py`, `bl_types/`, `wheels/`, `tests/` | árbol real |
| B-14 | §5.7 | `end` «**puede** incluir frame y bone_name» | `frame`, `bone_name` y `armature_uuid` **obligatorios**; `apply` descarta el mensaje si faltan | `live_sync.py:1025-1030` |
| B-15 | §8.2 | «30-60 FPS» | 60 Hz (`UPDATE_INTERVAL = 1/60`) | `live_sync.py:61` |
| B-16 | §4.4 | «Si hay 10 cambios en un segundo, se hacen 10 commit/push» | matizar: no aplica durante arrastre interactivo ni con stream de pose activo | `handlers.py:170-174`, `:268-290` |
| B-17 | §4.2 | pseudocódigo del handler sin `can_publish` | marcar como **instantánea del addon vanilla**, no del estado actual | el handler real tiene gate, filtros y `can_publish` |
| B-18 | todo el fichero | finales de línea CRLF en la copia entregada | normalizar a LF, como el del repo | diferencia de 736 B |

**Nota sobre B-01.** Es la corrección más visible: el `SRS.md` que está publicado en `main` presenta el producto con otro nombre en cuatro sitios. Conviene incluirla en el mismo commit que emita v2.

---

## 8. Parte C — Lo que NO debe cambiar

Estas restricciones del SRS son correctas, están verificadas en el código y conviene **protegerlas explícitamente** al reescribir, para que la limpieza no las debilite por descuido:

| SRS | Restricción | Estado en el código |
| --- | --- | --- |
| §3.1 | No pausar el timeline del Cliente; no `is_animation_playing = False`; no `frame_set()` | cumplido |
| §3.2 | No `fcurve.mute`; no congelar ni desconectar el hueso | cumplido |
| §3.3 | No Action swapping; no crear Acción vacía; no desconectar la Acción original | cumplido |
| §3.4 | Un keyframe temporal por hueso; se actualiza, no se recrea | cumplido (`_find_point` + reuso del punto) |
| §3.6 | `insert(..., options={'FAST'})`; canal directo sin `porcelain` | cumplido (`live_sync.py:1296`) |
| §3.7 | Nada de `threading` sobre `bpy.data`; timers y handlers nativos | cumplido y declarado en el docstring |
| §5.9 | Lectura por `evaluated_get(depsgraph)` | **verificado**: `live_sync.py:565-566`, `:682-683`, `:727-728` |
| §7.8 | No `commit`/`push` por `porcelain` durante el arrastre | cumplido (`handlers.py:170-174`) |
| §9.3 | Cambio de frame a mitad de edición: mover el overlay y restaurar el frame anterior | cumplido |
| §6.4 | Orden end → limpiar → aplicar datos del repositorio | es el orden que R1 sigue (E-12) |

---

## 9. Orden sugerido de trabajo

1. **Decidir** los 21 puntos de este documento (la mayoría es confirmar propagación).
2. Emitir **SRS v2.0** con las decisiones aplicadas, las correcciones de la Parte B y la limpieza de la Parte C.
3. Retirar `README.MD` en el mismo commit (cierra D-45).
4. Actualizar en el TDD las enmiendas E-01…E-12 que queden **absorbidas** por el SRS v2: cuando el SRS ya dice lo correcto, la enmienda deja de ser necesaria y pasa a histórico. Esto reduce el TDD y elimina la fuente de futuras discrepancias.
5. Cerrar la casilla «SRS limpiado y versionado como línea base estable» de TDD §16.2.

**Advertencia sobre el paso 4.** Es la consecuencia más valiosa de hacer el SRS v2: hoy el TDD necesita doce enmiendas porque el SRS dice otra cosa. Al corregir el SRS, esas enmiendas se vuelven innecesarias y el TDD se simplifica. Conviene hacerlo en el mismo ciclo para no dejar dos documentos que se contradicen «temporalmente».

---

---

## 10. Registro de respuestas y correcciones (16 nov 2026)

### 10.1 Respuestas

**Todas `a`**, con las salvedades siguientes:

| ID | Respuesta | Salvedad / efecto |
| --- | --- | --- |
| DEC-01 | a | Añade que la selección multi-armadura también importa → **A-03 promovida a R1** |
| DEC-02 | a | Pide reescribir la retención: «el temporal debe permanecer hasta que el usuario decida». Resuelto como **retención acotada por selección** (CT-01) |
| DEC-06 | a | Reformular: el sistema de permisos viene de Multi-User; `can_publish()` es implementación propia |
| DEC-09 | a | Disputa «no crea ninguna Acción». Verificado: el overlay no crea Actions; llegan por replicación (CT-05) |
| DEC-10 | a | Pregunta si las curvas las crea el addon o Blender. Verificado: **explícitamente el addon** (CT-06) |
| DEC-12 | a | Aporta la enumeración RNA, que **amplía DD-03 en 3 propiedades**; una propiedad mal atribuida corregida (CT-07) |
| DEC-13 | a | Respondida tras reexplicar la pregunta: la tabla de §8 punto 3 es **orientativa** |
| DEC-18 | a | El texto de War Thunder **es su analogía**, no material ajeno → se traslada, no se borra (EM-01) |
| DEC-20 | a | Condicional: «siempre y cuando no genere conflictos». Sin conflicto: el comportamiento descrito es normativo, la forma del código es ilustrativa |
| **DEC-21** | **c** | Opción nueva: identidad del producto en §1.1, atribución conservada en §1.5 |

**Decisión de alcance adicional, fuera de las 21**: la **Funcionalidad 1 queda fuera de soporte**, no retirada. Código y UI intactos. Porcelain sigue siendo fundamental.

### 10.2 Correcciones a este documento

| ID | Qué estaba mal aquí | Corrección |
| --- | --- | --- |
| **EM-01** | DEC-18 calificaba el bloque TWS/datalink de «texto ajeno al proyecto, sin relación con el addon», y su opción **a** ordenaba eliminarlo | Es la analogía del mantenedor para nombrar `Datalink TWS Update`. Se traslada a `ROADMAP.md`, no se borra. Corregido en la tabla del apéndice y en la opción a |
| **EM-02** | DEC-12 usaba `ViewLayerCollection.exclude` (tipo inexistente) y la familia `RESTRICT_*` (iconos, no propiedades), y omitía `LayerCollection.hide_viewport`, `holdout` e `indirect_only` | Tipo correcto: `bpy.types.LayerCollection`. Especificación a nivel de propiedad. Las 3 propiedades añadidas a DD-03 y a §3.9 del SRS v2.0 |

### 10.3 Contradicciones detectadas en las respuestas

Registradas y resueltas en **`Contradicciones_decisiones.md`**: CT-01…CT-10. Las cuatro bloqueantes quedaron cerradas: retención acotada por selección · F1 fuera de soporte con código intacto · multi-armadura en R1 sin cambio de protocolo · DEC-13 orientativa.

### 10.4 Estado del orden de trabajo de §9

| Paso | Estado |
| --- | --- |
| 1 · Decidir los 21 puntos | **Hecho** |
| 2 · Emitir SRS v2.0 | **Hecho** — `SRS.md`, 21 decisiones + Parte B + Parte C |
| 3 · Retirar `README.MD` | **Pendiente del mantenedor** (DEC-17a) |
| 4 · Absorber E-01…E-12 en el TDD | **Hecho** — TDD §2.6 y §17.K.4 |
| 5 · Cerrar la casilla de TDD §16.2 | **Hecho** |

---

_Fin del registro de decisiones. Todas respondidas y aplicadas. El SRS v2.1.1 es la línea base estable._
