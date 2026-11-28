# Medición VP-13 · cadencia del keyframe temporal durante el scrub

**Qué se mide y por qué.** El mantenedor observó, con «snap to user time» desactivado, que el keyframe temporal del Cliente sigue correctamente al playhead del Host si se mueve despacio, con retraso perceptible si se mueve más rápido, y **se queda quieto si se mueve muy rápido**, recuperándose al parar o aflojar. Es un fallo dependiente de la velocidad de entrada, no una latencia fija.

Tres cuellos posibles, y esta medición los separa:

| Sospechoso | Estado | Qué lo delataría |
| --- | --- | --- |
| **P-01** · el socket se vacía a ~10 Hz porque `accept()` tiene timeout 0.1 s (`live_sync.py:270`, `_service_loop:284-309`) | **Registrado** en TDD §5.2, corrección especificada (`0.1 → 0.01`), sin implementar | El Host produce ~60 mensajes/s pero al Cliente llegan en ráfagas separadas ~100 ms |
| **P-05** · inanición del hilo principal durante el scrub: un push de metadato por cada `frame_change_pre` (`handlers.py:355-359`) más la evaluación de la rig completa por frame | **Hipótesis nueva**, sin registrar todavía | El hueco entre ticks del motor crece mucho justo en la fase rápida, y el Host emite pocos mensajes/s |
| **P-04** · coste del apply en el Cliente: `fcurve.update()` incondicional, más `_restore` + re-key completo en cada cambio de frame | **Registrado** en TDD §5.2 | Los ticks van a 60/s en ambos lados pero `write_pose_ms` y `restore_ms` se comen el segundo |

**No se cambia ningún comportamiento hasta tener estos números.**

---

## 1 · Qué es el arnés y dónde se ejecuta

**Hay un solo script: `medicion_livesync.py`.** Este `.md` es el protocolo, no se ejecuta. El mismo script se corre **dentro de cada una de las dos instancias de Blender**, la del Host y la del Cliente; detecta su rol solo y nombra el informe `_host_` o `_client_`.

**Dónde, exactamente:**

1. En Blender, cambiar al workspace **Scripting** (pestaña superior).
2. En el editor **Text**, pulsar **Open** (icono de carpeta) y elegir `medicion_livesync.py`.
3. Pulsar **Run Script** (el ▶ de la cabecera del editor, o `Alt + P` con el cursor sobre el texto).
4. Repetir en la otra instancia de Blender. Si Host y Cliente están en la misma máquina, es el mismo archivo en disco abierto en dos Blender distintos; si están en equipos distintos, hay que copiar el `.py` al otro equipo.

**No se ejecuta en la terminal ni en el Python del sistema.** Necesita `bpy` y el módulo del addon ya cargado en memoria, así que tiene que correr dentro de Blender y **con la sesión ya activa**.

**Ver la salida en Windows:** `Window → Toggle System Console`. Ahí se imprime la ruta del informe y la tabla final. Sin eso, el archivo sigue escribiéndose en `C:\Users\<tu usuario>\`.

**Etiquetar fases y parar:** `F3` en el viewport → «LSync marca» / «LSync parar». Volver a pulsar Run Script también para la medición.

- **Solo observación.** Envuelve métodos en runtime para contar y cronometrar. No edita el addon, no añade timers, no toca ajustes ni datos.
- **Reversible.** Volver a pulsar Run Script, o F3 → «LSync parar», restaura cada método y el handler a su función original. El estado vive en `bpy.app.driver_namespace`, porque el Text Editor ejecuta cada Run Script en un namespace nuevo: sin eso, el segundo Run Script volvería a envolver en vez de parar.
- Escribe un `.jsonl` en la carpeta del usuario (`C:\Users\<tu usuario>\`), con un registro por segundo y una línea final de resumen con el reloj de pared, para poder alinear Host y Cliente. No sobrescribe un informe anterior.
- **Instalación atómica.** Si cualquier enganche falla, se restaura todo lo ya aplicado y no queda nada instrumentado. Y al arrancar **recupera los enganches huérfanos** de un intento anterior que hubiera fallado a medias, cerrando su archivo abierto.
- La propiedad de cada método está verificada contra `f00d655` y declarada en una tabla explícita del script: `_tick` y `_drain_inbox` son de **`LiveSyncEngine`**; `_update` de `HostPoseStreamer`; `broadcast` de `LiveSyncBroadcaster`; `feed` de `FrameDecoder`; `apply`, `_write_pose` y `_restore` de `ClientPoseApplier`.
- Verificado offline contra un módulo simulado: enganche del módulo correcto, wrappers, restauración, buckets, marcas, detección de huecos y ráfagas, el toggle entre dos ejecuciones con namespaces distintos, el rollback ante un fallo a mitad de la instalación y la recuperación de enganches huérfanos. **No probado dentro de Blender**: si algo falla al arrancar, la consola lo dirá y no habrá modificado nada.

## 2 · Preparación

1. Sesión activa, Host y Cliente conectados, la rig de referencia cargada.
2. `Pose Live Sync` **ON en los dos**. Los toggles de `Live Sync` (F1) **desarmados**, como en el flujo declarado bueno.
3. **Cliente en pausa** (sin bucle) para las fases 2–4. Así su propio `frame_change_pre` no contamina la medida. La fase 6 repite con bucle.
4. En el Host: Modo Pose, **un hueso seleccionado**, y no soltar la selección en toda la prueba.
5. Run Script **en los dos peers**. Cada consola imprime su rol y la ruta del informe.

Si solo puedes instrumentar uno, **el Host es el que responde la pregunta decisiva**: si emite o no emite durante el scrub rápido.

## 3 · Fases

Etiqueta cada fase con F3 → **«LSync marca»** *antes* de empezarla. Sale un diálogo con un **desplegable de las 7 fases en orden**, más «otra» para texto libre. No hay que editar el script: `bl_label` es solo el nombre del menú, y la etiqueta se elige en ese diálogo.

Atajo equivalente desde la Python Console de Blender: `bpy.ops.wm.lsync_measure_mark(fase="scrub_rapido")`.

| # | Etiqueta | Duración | Qué haces |
| --- | --- | --- | --- |
| 0 | `reposo` | 10 s | Nada. Hueso seleccionado, sin tocar. Es la cadencia basal |
| 1 | `drag_hueso` | 10 s | Rotar el hueso continuamente. Es el caso que se percibe instantáneo |
| 2 | `scrub_lento` | 15 s | Mover el playhead despacio, ~5 frames/s |
| 3 | `scrub_medio` | 15 s | A la velocidad en que ya notas retraso |
| 4 | `scrub_rapido` | 15 s | Lo más rápido que puedas, hasta ver que el temporal se congela |
| 5 | `reposo_final` | 5 s | Soltar y esperar. Debe recuperar la cadencia |
| 6 | `scrub_rapido_loop` | 15 s | Cliente **en bucle**, Host repite la fase 4 |

En el Cliente no hace falta marcar: se alinea por el reloj de pared del resumen. Si marcas, usa las mismas etiquetas.

Al terminar: F3 → **«LSync parar»** en los dos. Adjunta los dos `.jsonl`.

## 4 · Cómo se leen los números

Contadores por segundo, en cada archivo:

| Campo | Significado |
| --- | --- |
| `ticks`, `tick_gap_ms_max` | Cadencia real del hilo principal y **el peor hueco** entre ticks. El nominal es 60/s y ~17 ms |
| `broadcasts`, `outbound_max` | Mensajes que el Host encola por segundo y profundidad máxima de la cola pendiente de envío |
| `frame_changes`, `metadata_ms` | Cambios de frame por segundo y tiempo total del push de metadato |
| `arrivals`, `arrival_burst_max`, `feed_gap_ms_max` | En el Cliente: mensajes que llegan, mayor ráfaga y peor hueco entre llegadas. **Aquí se ve P-01** |
| `drain_calls`, `apply_calls` | Vaciados del buzón y mensajes aplicados por segundo |
| `write_pose_ms`, `restore_ms` | Coste acumulado por segundo del apply y del desmontaje. **Aquí se ve P-04** |

Tabla de decisión:

| Patrón observado | Conclusión | Corrección que le corresponde |
| --- | --- | --- |
| Host `broadcasts` ≈ 60/s, Cliente `feed_gap_ms_max` ≈ 100 ms con ráfagas de ~6 | **P-01 confirmado como causa dominante** | Timeout de `accept` 0.1 → 0.01, ya especificado |
| Host `tick_gap_ms_max` ≫ 17 ms en `scrub_rapido` y `broadcasts` bajos, con `frame_changes` altos | **P-05 confirmado**: el hilo principal no deja hueco al timer | Otra corrección: el push de metadato por frame y el coste de evaluación, no el timeout |
| Ambos `ticks` ≈ 60/s pero `write_pose_ms` + `restore_ms` altos y `apply_calls` bajos | **P-04 dominante** | La evaluación de `fcurve.update()` ya registrada como trabajo diferido |
| `outbound_max` crece sin bajar durante la fase rápida | Cola acumulándose: el envío no drena al ritmo de producción | Refuerza P-01, y mira también P-02 (`sendall` bloqueante) |

Los tres pueden coexistir. La medición da el **reparto**, no un culpable único, y de ahí sale el orden de corrección.

## 5 · Después

Con los números, se registra en el TDD lo que la evidencia sostenga: **P-05** solo si el hueco de tick aparece, y **VP-13** como verificación ejecutada con su resultado. Si el patrón es P-01 puro, no hace falta P-05: basta con implementar la corrección ya especificada y volver a medir.

Identificadores comprobados como libres: `P-05` (solo existen P-01…P-04) y `VP-13` (solo existen VP-01…VP-12).

---

_Protocolo de medición. No es una decisión de diseño ni modifica el addon._
