> From: https://chat.qwen.ai/c/2de68381-0199-4a84-8294-1549a224a2a8

# you asked

message time: 2026-11-25 16:25:46

https://github.com/Devangel-gonzalez/blender-sync tengo serias dudas sobre si la forma en la que está planteada la arquitectura es correcta. 
Actualmente cuando le doy a conectar desde el cliente, no se transporta todo, por ejemplo, una colección ocultada 'el icono el ojo', el cliente la recibe mostrada, o a veces hay fallos con los pesos o con huesos que están ocultos en el host pero en el cliente salen mostrados. No sé si Porcelain está preparado para transportar fielmente toda la escena y el único cuello de botella actual sea el código o si de verdad el cuello de botella sea Porcelain y no transporte todo.
Además de eso, también deberíamos tener un sistema de commits más inteligente, porque por ejemplo, cuando muevo la barra de un shader, como los cambios de los valores son continuos, blender se traba porque cada cambio lo intenta commitear entonces hace cientos de operaciones por segundo de commits pesados, es algo que el pose live sync ya resolvió pero solo para su propio campo, de que manera podría resolverse eso?

---

# qwen response

Ya tengo la foto general del repo. Ahora voy a bajar al código real: `replication/` (Porcelain), `bl_types/` y los handlers.

He revisado el repo a fondo: `replication/porcelain.py`, `repository.py`, los esquemas de `bl_types/` (`bl_collection`, `bl_object`, `bl_armature`, `bl_mesh`, `bl_material`, `dump_anything`), `handlers.py`, `timers.py`, `live_sync.py`, y el TDD v4.7 / SRS v2.1.1 que consolidaste ayer. La respuesta corta:

**Porcelain no es el cuello de botella de fidelidad. Es un transporte agnóstico: replica dicts keyed por UUID con ownership y deltas. La fidelidad la define el esquema `dump()/load()` de cada `bl_types`, y ahí hay huecos concretos — varios ya catalogados por tu propio TDD (DD-03, §17.J.2). Para lo continuo, el problema no es el delta: es que `dump` y `load` son de estado completo y se disparan por evento dentro del handler.**

---

## 1. Por qué no se transporta todo

### El motor no decide qué viaja; lo decide el esquema
`porcelain.commit()` hace: `evaluate_node_dependencies` → `rdp.dump(instance)` **completo** → `compute_delta` (DeepDiff) → `Commit` con delta. `porcelain.apply()` en el cliente hace `rdp.load(node.data, instance)` **completo**. El delta ahorra ancho de banda, no CPU ni fidelidad. Si una propiedad no está en el `dump`, no existe para Porcelain — pero el motor la transportaría sin problema si la metieras.

### Colección con el ojo: doble hueco, ninguno del motor
- `BlCollection.dump` tiene `include_filter = ["name", "instance_offset"]` + objetos/children. **Ni siquiera el monitor (`Collection.hide_viewport`) ni `hide_render` viajan.** Esto es filtro, no motor.
- El **icono del ojo** ni siquiera vive en el ID `Collection`: es `LayerCollection.hide_viewport`, dato de **View Layer** (igual que `exclude`, `holdout`, `indirect_only`, y el ojo de objeto vía `hide_get()/hide_set()` → flags de Base). ViewLayer no es un ID y no hay ningún nodo en `bl_types` que lo modele. Aquí sí hay una **frontera arquitectónica real**: el modelo de Porcelain es "grafo de IDs", y el estado de view-layer queda fuera.

Tu TDD ya lo diagnostica exacto (§17.J.2, hallazgo 1): *"DD-03 no es un fallo de transmisión: las propiedades nunca se serializan"*, con `bl_collection.py:120-123`, `bl_object.py:803/823`, `bl_scene.py:621-633`. Y EM-02c ya amplió DD-03 a las 10 propiedades + la DATA de armadura, con punto de intervención en §10.9.

### Huesos ocultos: filtro + asimetría dump/load
`BlArmature.dump` usa `include_filter` con `bones`, `head_local`, `tail_local`, … y **`layers`** — que está muerto en 4.x/5.x (reemplazado por bone collections). No incluye `Bone.hide` ni `collections`/`is_visible`. Además el TDD (§17.J.2 #2) señala la trampa: el dump lee `armature.bones` pero el load escribe `edit_bones` en modo EDIT; **`EditBone` no tiene `hide`**, así que ampliar el filtro no basta — hay que setear la visibilidad sobre `datablock.bones`/colecciones al salir de EDIT.

### Pesos: sí están en el esquema, pero el camino es frágil y caro
- `BlObject.dump_vertex_groups` recorre `vert.groups` en **Python puro, O(V×G)**, y `load_vertex_groups` hace `vertex_group.add([index], weight, "REPLACE")` **por vértice**. En una malla de producción eso son cientos de miles de llamadas bpy por apply.
- `BlMesh.load` hace **`clear_geometry()`**, que destruye los deform weights del cliente. Se supone que `bl_reload_parent=True` fuerza el re-apply del objeto para restaurarlos… pero tu guard de identidad de `ApplyTimer._force_apply` (el que añadiste el 19 oct para frenar los rebuilds masivos) **salta ese reload si `node.data` del objeto no cambió**. Resultado: malla editada en host → mesh apply destruye pesos → reload del objeto suprimido → pesos perdidos hasta el próximo apply del objeto. Eso explica el "a veces": es una interacción entre dos fixes tuyos, no un límite de Porcelain.

**Veredicto Q1:** tres cubos distintos —
1. **Filtro omitido** (colección monitor/render, object `hide_viewport`/`hide_select`, bone hide/collections) → arreglable en tu código, ya planeado en DD-03/§10.9.
2. **Estado de View Layer fuera del modelo ID** (ojo, exclude, holdout…) → requiere decisión de diseño: serializarlo como overlay keyed por UUID dentro del dump de Scene/Collection, o canal dedicado. El motor lo transporta; nadie lo dumpea.
3. **Datos masivos** (pesos) → numpy bulk (`mesh.deform_verts.foreach_get/set("weight"/"group")`, API 3.0+ que tienes en 4.5/5.2), y restauración garantizada tras `clear_geometry` (o no limpiar geometría si la topología no cambió).

No necesitas reemplazar Porcelain. Necesitas ensanchar esquemas y sacar el estado masivo/no-ID del camino dict+DeepDiff.

---

## 2. Commits inteligentes: generalizar lo que ya resolvió pose live sync

### El coste real por evento hoy
`on_scene_update` corre **síncrono dentro del depsgraph handler**. Un slider de shader genera updates de Material a tasa de eventos de UI (100+/s). Cada uno:
- `evaluate_node_dependencies` (re-resuelve deps del node tree),
- `Dumper` completo con `dir()` + `getattr` por cada nodo y socket (introspección RNA carísima),
- DeepDiff (ya lo estrechaste a nodos cambiados el 3 nov — bien, pero el dump sigue siendo completo),
- push + apply completo en cliente (`Loader` + `load_node_io` sobre todos los sockets),
- y encima **`update_external_dependencies()` al final de cada batch**, fuera de todo guard, commiteando/pusheando cada Image/Path del grafo (tu DEF-03).

El delta no te salva: lo caro es el dump y el load, no el wire.

### Diseño: dos carriles + coalescing (el patrón de pose, generalizado)
Ya tienes la pieza difícil: `live_sync.py` con su canal TCP propio (port+1), contrato de threading (threads solo sockets, `bpy` en main thread vía `tick()`), LWW y heartbeat. Extiéndelo:

**a) El handler deja de commitear. Solo marca dirty.**
```python
# en on_scene_update, por update con uuid y can_publish:
dirty[uuid] = now()          # set coalescido
dirty_flags[uuid] |= classify(update)  # shading / transform / geometry
```
Cero Porcelain dentro del handler. Esto solo ya elimina el bloqueo.

**b) CommitTimer con debounce por nodo (settle).**
Un `bpy.app.timers` a ~10 Hz que, para cada uuid dirty, si `now - last_dirty >= SETTLE` (p.ej. 150–250 ms sin cambios) → **un único** `commit+push` y lo saca del set. Durante un drag continuo, `last_dirty` se refresca y no se commitea hasta que asienta. Para edits discretos, la latencia de 150 ms es imperceptible. Absorbe aquí también `update_external_dependencies` y la rama Scene (DD-02/DEF-03), con los guards que ya definiste.

**c) Carril live para valores continuos (lo que da fluidez mientras tanto).**
Mensaje genérico por el canal existente:
```json
{"channel":"state_sync", "node_uuid":"…", "path":"node_tree.nodes['Principled BSDF'].inputs[6].default_value", "value":0.42}
```
- Host: para nodos clasificados como continuos (shading-only, o alta tasa de updates), en vez de commitear, emite el valor crudo a ≤60 Hz, coalescido por `(uuid, path)` (último valor gana, igual que pose).
- Cliente: en `tick()`, setea la propiedad RNA directo — **sin Porcelain, sin undo push, sin rebuild de Action/node tree**. Marca el uuid en `applied_updates` para suprimir el eco.
- Al asentar: un commit autoritativo reconcilia; el apply de Porcelain escribe el mismo valor final (idempotente).

**Detección de "continuo":** no uses `wm.operators` — los sliders no son operadores modales, no aparecen ahí. Usa **tasa** (el debounce del punto b ya la mide) o las flags del depsgraph (`update.is_updated_shading` / `is_updated_transform` / `is_updated_geometry`) que ya tienes en el bucle. Shading/transform → carril live; geometry/add/remove → carril Porcelain coalescido.

**d) Fase 2 (cliente): apply por paths.** Cuando `node.last_commit` es un delta, aplicar solo las rutas cambiadas en vez de `rdp.load` completo (`load_delta` en el protocolo). Eso mata el rebuild de material/modifiers por cada commit. Mientras tanto, el coalescing ya reduce los rebuilds de ~100/s a ~1/settle.

### Por qué esto es lo correcto y no un parche
- Reusa tu contrato de threading y tu canal TCP; no toca `replication` ni rompe Host-nuevo/Cliente-viejo (un cliente viejo ignora `state_sync` y ve el commit final).
- Es **más simple que pose**: no crea curvas ni phantom keyframes; setea una propiedad. El problema de PKU no aparece aquí.
- Encaja con Datalink TWS: el split "carril reliable estructural + carril de baja latencia para estado" es exactamente tu analogía track-while-scan (estado continuo = tracks, commits = tracks confirmados).

---

## 3. Qué no haría
- Reescribir/cambiar Porcelain: el motor está bien; el delta ya funciona.
- "Commitear por evento porque el delta es barato": no lo es — el dump completo es lo caro.
- Meter pesos/estado de view-layer en el dict+DeepDiff por commit: son datos masivos o no-ID; van por numpy bulk o por overlay/canal dedicado.

**Prioridad sugerida, alineada con tu TDD:** (1) DD-03 filtros + overlay de view-layer + DATA de armadura (§10.9, ya en R1); (2) pesos numpy + restauración garantizada tras mesh load (rompe la interacción `clear_geometry` ↔ guard de identidad); (3) handler→dirty-set + CommitTimer con settle, absorbiendo DEF-03; (4) carril `state_sync` genérico sobre `live_sync`; (5) `load_delta` en cliente. El fix multi-armature del emisor (§17.K.2) es independiente y no toca el protocolo.

Si quieres, aterrizo el punto (3)+(4) como enmienda al TDD (DD nueva para el scheduler de commits y el esquema `state_sync`), con los puntos de intervención exactos en `handlers.py`/`timers.py`/`live_sync.py`.

---

# you asked

message time: 2026-11-25 16:41:29

en el a) Tu dices "Cero Porcelain dentro del handler", pero qué pasa cuando el host agrega un cubo, mueve ese cubo, o agrega una textura, etc. O incluso la feature de cuando se insertan los Keyframes reales en el host y estos se tienen que transmitir al cliente. Cómo solucionamos eso?

---

# qwen response

Buena pregunta — y toca el punto donde mi frase "cero Porcelain dentro del handler" se malinterpreta fácil. Aclaro primero el principio y luego caso por caso:

**El handler no desaparece ni deja de detectar. Sigue registrado en `depsgraph_update_post` y sigue viendo TODO (cubo nuevo, textura, keyframe). Lo que cambia es su cuerpo: pasa de ser "sensor + ejecutor" a solo "sensor". La ejecución (`add/commit/push`) se mueve a un timer que drena lo encolado.** Nada deja de transmitirse; se transmite en lotes, un tick después.

---

## El pipeline nuevo

```
depsgraph_update_post (handler, síncrono, barato)
   ├─ lee uuid / flags del update
   ├─ supresión de eco (applied_updates)      ← se queda aquí
   ├─ early-return si dragging                ← se queda aquí
   └─ encola:  dirty[uuid] = now
               graph_dirty = True  (si update.id no tiene uuid, o es Scene/Collection)

CommitTimer (bpy.app.timers, ~50–100 ms)
   └─ drena dirty + graph_dirty → add/commit/push (la lógica que YA tienes, intacta)
```

Lo caro que sale del handler no es solo el dump: `porcelain.add()` también es pesado hoy, porque `get_node_by_datablock()` hace un **scan lineal O(grafo)** por cada dependencia. Diferirlo es ganancia doble.

---

## Caso por caso

| Evento del host | Qué marca el handler | Qué hace el flush |
|---|---|---|
| **Agrega un cubo** | `graph_dirty` (el Object nuevo no tiene uuid; llega update de Scene/Collection) | `commit(scene/col)` → `evaluate_node_dependencies` descubre el Object/Mesh nuevo → `add()` le estampa uuid → queda ADDED → `commit_queue` lo dumpea → `push_queue` lo envía en orden de dependencias |
| **Mueve el cubo** | `dirty[object_uuid]` | Discreto (input numérico, confirmar G): commit next tick. Drag continuo: settle o carril `state_sync` para `matrix_basis` (opcional, mismo patrón que pose) |
| **Agrega una textura** | `dirty[material_uuid]` | commit del Material → deps descubren la Image → ADDED → commit+push de `bl_image`. El pase `update_external_dependencies` (DEF-03) se absorbe aquí mismo, con guards |
| **Inserta keyframes reales** | `dirty[object_uuid]` (+ sus Actions cacheadas) | commit del Object → **`push_animation_dependencies`** (tu función actual, sin cambios) commitea y pushea el Action |

### El caso de los keyframes, que es el crítico para tu producto
Ya está documentado en tu código: *"Inserting a keyframe reports the Object in depsgraph.updates, never the Action"* — por eso existe `push_animation_dependencies`. En el nuevo diseño ese camino **no se toca**: el flush commitea el Object y luego llama la misma función, que encuentra el Action, lo commitea con delta y lo pushea con `force=stranded` solo cuando corresponde. Aunque el Object no tenga diff propio, el Action igual se transmite (la llamada va después del commit, no condicionada a que el Object cambiara).

Las reglas que ya depuraste se preservan porque **el scheduler cambia CUÁNDO se commitea, no CÓMO se serializa**:
- no commit de Armature/Object mientras `pose_stream_active()`,
- push por delta, no full-node forzado (que rebuild el Action y mata el phantom key),
- orden phantom→key real intacto,
- KI-08 sigue aplicando (y el flush es el lugar natural para generalizar `push_animation_dependencies` a todo objeto armed, no solo `is_live`).

---

## La refinación que responde tu preocupación de latencia

No todos los nodos usan settle-debounce. **Dos políticas de flush:**

1. **Fast-path (por defecto): coalesce por tick.** Eventos discretos — agregar cubo, borrar, insertar key, cambiar un valor una vez — se acumulan dentro del tick y se flushean en el siguiente (~50–100 ms). El dirty-set ya coalesce duplicados del mismo tick. **No esperan 250 ms.**
2. **Settle-debounce solo para nodos en modo continuo** (detectados por tasa de updates o por `is_updated_shading`/`transform` durante drag). Esos son los que esperan silencio + van por el carril live.

Así, "agregar un cubo" o "insertar un keyframe" van por el fast-path y llegan en ≤1 tick; solo los drags continuos esperan settle. Imperceptible para review, y encima **lotea mejor**: agregar cubo + moverlo + asignarle material en rápida sucesión = un push coherente en vez de tres.

---

## Seguridad entre "marcar" y "flushear"

Qué puede pasar en esa ventana y cómo se cubre (con mecanismos que ya tienes):

- **Borrado / undo antes del flush:** el flush valida referencias (`ReferenceError`, chequeo de `node.instance` — el patrón de `sanitize_deps_graph`). `resolve_deps_graph` ya sanea en undo/redo; el flush descarta uuids muertos.
- **Borrados que propagar:** `graph_dirty` → `purge_orphan_nodes` al final del flush (tu mecanismo actual, diferido).
- **Agregar + borrar dentro de la misma ventana:** el `add(scene)` del flush ya no encuentra el cubo → nunca se transmite. **Correcto, y mejor que hoy** (hoy el cliente podría verlo aparecer y desaparecer).
- **Orden de dependencias:** `porcelain.push` ya ordena por `rbfs_from`; el apply del cliente construye instancias faltantes. No se aplica un hijo antes que su padre.

---

## Qué se queda síncrono en el handler (barato)
- leer uuid + clasificar + encolar,
- consumir `applied_updates` (supresión de eco — tiene que ser en el handler para distinguir eco remoto de edit local),
- early-return de `dragging`,
- marcar `graph_dirty` cuando `update.id` no tiene uuid o es Scene/Collection.

Eso es todo. El hallazgo de datablocks nuevos sigue ocurriendo por los dos caminos que ya existen (rama Scene + `evaluate_node_dependencies` dentro de cualquier commit del padre); solo que ahora corren en el timer, no bloqueando el viewport.

**En resumen:** no se pierde ningún evento ni se retrasa lo discreto. El handler sigue siendo el detector completo; el timer es el ejecutor que agrupa. La lógica de serialización que ya depuraste (keyframes, phantoms, guards, DEF-03) se muda entera al flush sin reescribirse.

¿Quieres que lo aterrice como enmienda al TDD con los puntos de intervención exactos en `handlers.py`/`timers.py` (qué líneas del `on_scene_update` se reducen a encolado, y cómo se compone el `CommitTimer` con el `ApplyTimer` y el `LiveSyncTimer` existentes)?

---

# you asked

message time: 2026-11-25 16:53:00

En la documentación de bpy de blender 5.2.0 , puedes buscar absolutamente todo lo que tenga que ver con 'continuo'? A parte de las poses y los sliders de los shaders, y como podríamos crear una solución general para cada una?

---

# qwen response

Busqué en la doc oficial de **Blender 5.2** (`docs.blender.org/api/5.2/`) y en las release notes de Python API 5.2. Aviso importante de entrada: **"continuo" no es un concepto único en bpy**. Aparece como tres fenómenos distintos que la API expone por vías diferentes, y la solución general tiene que cubrir los tres. Te dejo el inventario completo + el framework unificado.

---

## 1. Las APIs de detección (verificadas en 5.2)

| Mecanismo | Qué ve | Qué NO ve / limitación | Coalescing / undo |
|---|---|---|---|
| **`Window.modal_operators`** | Lista de operadores modales corriendo *por ventana* (G/R/S, sculpt, paint, slide, fly…) | Solo operadores, no sliders UI | — |
| **`WindowManager.operators`** | Registro de operadores en ejecución (lo que ya usa tu `live_sync`) | Igual | — |
| **`Window.find_playing_scene(scrub=True)`** | Si hay playback o scrub activo | — | — |
| **`depsgraph_update_post` + `DepsgraphUpdate`** | Sensor universal. Solo 3 flags: `is_updated_transform`, `is_updated_shading`, `is_updated_geometry` + `id` | No hay flag "parameters" a nivel Python | Se dispara por batch evaluado |
| **`bpy.msgbus.subscribe_rna`** | Cambios por Python API **y por sliders/fields/buttons UI**, con la **ruta RNA exacta** | **Ciego a moves en viewport y al sistema de animación**; callbacks pospuestos hasta que terminan los operadores | **1 vez por propiedad por ciclo** (coalescing nativo); los writes desde callback **no entran en undo** |
| **`frame_change_pre/post`** | Pasos de tiempo (playback y render) | `pre` no tiene depsgraph disponible | — |
| **`bpy.app.timers` / `event_timer_add`** | Ticks de flush en main thread | — | `persistent=True` sobrevive carga de archivo |
| **`foreach_get/set`** | Lectura/escritura bulk numpy de atributos basic-type (bool/int/float), arrays aplanados | Solo tipos básicos | — |
| **`evaluated_get(depsgraph)` / `original` / `to_mesh()` / `object_instances`** | Estado evaluado (animación+constraints+modifiers) | `object_instances` es solo iterador, no guardar refs | — |
| **`Depsgraph.id_type_updated(id_type)`** | Gate barato: "¿hubo algún Material/Action update este ciclo?" | — | — |

**El split clave que revela la doc:** msgbus es casi perfecto para la familia "sliders UI" (da ruta exacta, coalesce solo, no ensucia undo, y dispara *durante* el drag porque un slider no es un operador modal). Pero es **ciego a transforms modales y a animación** → ahí el sensor tiene que ser depsgraph + `modal_operators`. Son complementarios, no sustitutos.

---

## 2. Inventario de todo lo "continuo" (más allá de poses y shaders)

### A. Transforms modales (input)
Object G/R/S, **pose G/R/S (ya hecho)**, edit-mode (mesh/curve/lattice/armature-edit), proportional editing, vert/edge slide, UV transform, drag de posición de nodos, VSE strip transform, mask/clip markers, fly/walk navigation.
- **Detección:** `Window.modal_operators` (`TRANSFORM_OT_*`) + `is_updated_transform`.
- **Carril:** live transform (`matrix_basis` / canales de hueso). Edit-mode → bulk geometry o settle. Posición de nodos/VSE/mask → param cosmético de baja prioridad o local.

### B. Drags de propiedades UI (input, **no son operadores modales**)
Aquí está el grueso de lo que falta: energía/tamaño/color de luces, lens/sensor/clip/DOF de cámara, strength/color de World, roughness/metallic/IOR, **inputs de modificadores (incl. Geometry Nodes — ojo 5.2, abajo)**, influence de constraints, parámetros de física (stiffness de cloth, masa de rigid body, fuerza de fields), samples/exposure de render, color management, inputs de grupos de nodos, valores target de drivers, custom-shape scale de huesos, particle settings, mapping de texturas, puntos de color-ramp/curve-mapping.
- **Detección:** `msgbus` (ruta exacta + coalescing) **o** `is_updated_shading` + tasa. No aparecen en `wm.operators`.
- **Carril:** live param `(node_uuid, rna_path, value)`. Settle → commit Porcelain. **Esta es la generalización directa de tu slider de shader.**

### C. Strokes de sculpt/paint (input, modal, geometry)
Sculpt brush, vertex paint, **weight paint**, texture paint, image paint, grease-pencil draw/erase/stroke-sculpt, dynamic-paint brush.
- **Detección:** `modal_operators` (`SCULPT_OT_brush_stroke`, `PAINT_OT_*`) + `is_updated_geometry`.
- **Carril:** bulk geometry (deltas numpy de vértices afectados) — pesado. Para 1.0: defer-to-settle (commit de malla al terminar el stroke) o stream coarse. Weight paint → bulk de deform weights por `foreach_get/set` sobre `mesh.deform_verts`. Grease pencil → carril append-only de puntos.

### D. Evaluación dirigida por tiempo (autónoma)
Playback/scrub, **drivers**, Geometry Nodes con Scene Time, ocean/noise/wave, valores de shader animados, NLA, constraints que evalúan por frame.
- **Detección:** `frame_change_*`, `find_playing_scene`, updates en IDs animados.
- **Política:** **replicar INPUTS, no outputs.** Sincronizas Actions/drivers/node trees/settings por Porcelain y el cliente evalúa local a su propio frame (tu producto ya tiene timelines independientes). **No streamees transforms/geometría evaluada por frame.** Excepción: estado de host no reproducible (caches de sim) → fuera de alcance.

### E. Física / simulación (autónoma, cacheada)
Cloth, soft body, rigid body, particles, fluid/smoke, dynamic paint, ocean, simulation nodes (5.x), hair dynamics.
- **Detección:** ops de playback/bake, point cache, updates de geometry.
- **Política:** replicar settings (Porcelain) + cliente simula local (aprox. determinista) **o** bake-and-transfer de cache (pesado, futuro/Datalink). Para review 1.0: settings + sim local; marcar riesgo de divergencia. Tu README ya nota que la física de huesos de terceros compone con el live pose.

### F. Continuo local-only (NO sincronizar a datos de escena)
Orbit/pan/zoom de viewport, estado de editores UI, selección, objeto activo, tool settings, layout de workspace/screen.
- El presence overlay ya maneja cámara/selección opt-in. Mantener local.

### G. Metadata de playback
`frame_current`, estado de animación/scrub.
- Canal de presence (`update_user_metadata`) ya existe; follow opt-in.

---

## 3. La solución general: un framework "Continuous State Sync"

Generalizas `live_sync` (que ya resolvió pose) a un sistema con **clasificador + carriles tipados + receptor + reconciliación**, reusando su contrato de threading (workers solo sockets; `bpy` en main thread vía tick):

**1) Clasificador (en el handler, barato):** combina
`modal_operators` (contexto) + flags `DepsgraphUpdate` + **tasa de updates por ID** + ruta `msgbus` cuando exista + `find_playing_scene` → asigna carril:
- **STRUCTURAL** → Porcelain (add/remove/topología/ownership).
- **LIVE** → stream efímero (A transforms, B params, C bulk/stroke).
- **LOCAL** → skip (F).
- **INPUT-REPLICATE** → Porcelain de inputs + eval local (D, E).

**2) Transporte:** el canal TCP existente (port+1) con payloads tipados:
```
transform : (uuid, matrix/canales)          ← ya existe
param     : (uuid, rna_path, value)         ← nuevo, familia B
bulk      : (uuid, attr, buffer_numpy, seq) ← familia C
stroke    : (uuid, puntos_append)           ← grease pencil
```
LWW por clave, números de secuencia, heartbeat (igual que pose).

**3) Receptor:** tick en main thread → write RNA directo / `foreach_set`, **sin undo push** (la doc confirma que los writes tipo msgbus no entran en undo; un `setattr` en timer tampoco genera step de operador), supresión de eco con `applied_updates`, y `ID.update_tag(refresh={'DATA'|'OBJECT'|'TIME'})` para refrescar viewport.

**4) Reconciliación:** settle (debounce) → **un** commit+push Porcelain = autoridad. Sobrescribe idempotentemente el valor efímero.

Con esto, cada familia del inventario es solo una **política de carril** sobre la misma maquinaria. No reescribes el motor; añades adaptadores por tipo.

---

## 4. Mina específica de 5.2 que te afecta directo ⚠️

Las release notes de Python API 5.2 confirman: **los inputs de modificadores Geometry Nodes ahora son propiedades RNA reales**, no custom properties:

```python
# Antes (lo que hace tu bl_object.py hoy)
modifier["Socket_2"] = 5.0
modifier["Socket_2_use_attribute"] = True
# Después (5.2)
modifier.properties.inputs["Socket_2"].value = 5.0
modifier.properties.inputs["Socket_2"].type = 'ATTRIBUTE'
```

Tu `dump_modifier_geometry_node_props` / `load_modifier_geometry_node_props` + `get_node_group_properties_identifiers` usan el acceso `modifier[prop_id]` legacy. En 5.2.2 esto es **a la vez un bug de fidelidad** (los inputs GN pueden no sincronizarse) **y una familia de parámetro continuo** (drag de un input GN). Necesita un adaptador 5.2. Además cambiaron los socket identifiers de los nodos Compare y Random Value. Esto conecta con tus dudas de fidelidad anteriores y con el diseño de commits.

---

## 5. Prioridad sugerida (mapeada a tu roadmap)

1. **Familia B (carril `param`)** = la generalización del slider de shader, mayor ROI, reusa `live_sync` casi tal cual. Empieza por luces/cámara/modifier inputs.
2. **Adaptador GN 5.2** = fix de corrección, independiente, desbloquea la familia B para Geometry Nodes.
3. **Familia A transforms de objeto** = extender el carril de pose a `matrix_basis`.
4. **Familia C bulk** = numpy (`foreach`/`deform_verts`), fase 2; weight paint arregla además el problema de pesos.
5. **Familias D/E** = política input-replication (en gran parte ya correcta por diseño; solo asegurar que no streameas outputs).

¿Quieres que convierta esto en una enmienda al TDD — una sección "Continuous State Sync" con la tabla de políticas por familia, el esquema de mensajes tipado, y el punto de intervención del adaptador GN 5.2 en `bl_object.py`?

---

# you asked

message time: 2026-11-27 03:19:07

Haz un arbol entero de absolutamente todos los dragables, sliders, continuos que existan en blender 5.2.0

---

# qwen response

Aquí tienes el árbol completo. Una nota de honestidad antes: los **sliders individuales son miles de propiedades RNA** — es imposible listarlos uno por uno, así que los agrupo por **familia/tipo RNA** (que es justo lo que necesitas para subscribir `msgbus` por tipo). Pero **cada editor, cada modo, cada familia de operador modal y cada dominio de datos sí está cubierto**. Verifiqué los idnames contra la doc 5.2 (`bpy.ops.transform`, `bpy.ops.node`, `bpy.ops.grease_pencil`).

Cada hoja lleva su **carril de sync** del framework que diseñamos:

```
[T] transform live   [P] param live (msgbus/shading)   [B] bulk numpy
[S] stroke append    [I] input-replicate (eval local)  [C] Porcelain estructural
[L] local (no sync)  [M] metadata presence
```

---

```
TODO LO CONTINUO / DRAGGABLE EN BLENDER 5.2
│
├─ A. DRAGS DE TRANSFORMACIÓN  (operador modal · is_updated_transform)
│   │   sensor: Window.modal_operators → TRANSFORM_OT_*
│   │
│   ├─ A1. Objeto / Pose
│   │   ├─ transform.translate (G) ................................. [T]
│   │   ├─ transform.rotate (R) / transform.trackball .............. [T]
│   │   ├─ transform.resize (S) .................................... [T]
│   │   ├─ transform.transform (genérico, ejes/constraint) ......... [T]
│   │   └─ pose G/R/S (tu live_sync ya lo cubre) ................... [T]
│   │
│   ├─ A2. Edit-mode Mesh
│   │   ├─ translate/rotate/resize de verts/edges/faces ............ [T→B]
│   │   ├─ transform.vertex_slide (GG vert) ........................ [T→B]
│   │   ├─ transform.edge_slide (GG edge) .......................... [T→B]
│   │   ├─ transform.shrink_fatten (Alt+S) ......................... [T→B]
│   │   ├─ transform.push_pull ..................................... [T→B]
│   │   ├─ transform.shear / warp / bend / to_sphere ............... [T→B]
│   │   ├─ transform.tilt (no mesh, ver curve)
│   │   └─ crease / bevel-weight / edge-data (drag modal de valor) . [P→B]
│   │
│   ├─ A3. Curve / Surface / Lattice / MetaBall / Armature-edit
│   │   ├─ transform.translate/rotate/resize (puntos de control) ... [T→B]
│   │   ├─ transform.tilt (Ctrl+T, tilt de curve) .................. [P]
│   │   ├─ radius de curve (Alt+S) ................................. [P]
│   │   ├─ drag de handles bezier .................................. [T→B]
│   │   ├─ lattice point drag ...................................... [T→B]
│   │   ├─ metaball element drag / stiffness ....................... [T/P]
│   │   └─ armature edit: head/tail drag, roll (Ctrl+R) ............ [T→C]
│   │
│   ├─ A4. UV / Image editor
│   │   ├─ transform.translate/rotate/resize (espacio UV) .......... [T→B]
│   │   ├─ drag de islands / pin ................................... [T→B]
│   │   └─ uv.cursor / weld / align (discretos) .................... [C]
│   │
│   ├─ A5. Nodos (posición/tamaño = cosmético)
│   │   ├─ node.translate_attach / move_detach_links ............... [L/P baja]
│   │   ├─ node.resize ............................................. [L]
│   │   └─ node.link (drag de link, modal con speed_ramp) .......... [C]
│   │
│   ├─ A6. VSE / Movie Clip / Mask
│   │   ├─ transform.seq_slide (slide de strip) .................... [T→C]
│   │   ├─ transform.marker_slide (tracking marker) ................ [T→C]
│   │   ├─ drag de mask points / feather ........................... [T→C]
│   │   └─ clip track drag ......................................... [T→C]
│   │
│   ├─ A7. Animación (Dope / Graph / NLA)
│   │   ├─ transform.transform (modo TIME/VALUE, drag de keys) ..... [T→C]
│   │   ├─ graph handle drag / scale ............................... [T→C]
│   │   ├─ nla strip drag / scale / fade ........................... [T→C]
│   │   └─ retiming de strip ....................................... [C]
│   │
│   └─ A8. Navegación
│       ├─ view3d.fly / view3d.walk ................................ [L]
│       └─ orbit / pan / zoom (view3d.rotate/pan/zoom) ............. [L]
│
├─ B. STROKES CONTINUOS  (modal · is_updated_geometry)
│   │   sensor: Window.modal_operators → *_OT_brush_stroke / PAINT_OT_*
│   │
│   ├─ B1. Sculpt
│   │   └─ sculpt.brush_stroke (todos los brushes: draw, clay,
│   │      crease, smooth, grab, snake_hook, cloth, boundary,
│   │      mask, face_sets, multires_displacement...) ............. [B]
│   │
│   ├─ B2. Paint sobre mesh
│   │   ├─ paint.vertex_paint ...................................... [B]
│   │   ├─ paint.weight_paint ...................................... [B deform_verts]
│   │   └─ paint.texture_paint ..................................... [B→imagen]
│   │
│   ├─ B3. Image editor
│   │   └─ image.paint (brush stroke sobre imagen) ................. [B→imagen]
│   │
│   ├─ B4. Grease Pencil (v3, 5.2)
│   │   ├─ grease_pencil.brush_stroke (draw/erase/smooth/mask) ..... [S]
│   │   ├─ grease_pencil.sculpt (smooth/thickness/...) ............. [B/S]
│   │   ├─ grease_pencil.pen (splines, move_point/segment) ......... [T→B]
│   │   ├─ grease_pencil.primitive_box/circle/arc/line/curve ....... [S]
│   │   └─ grease_pencil.duplicate_move / extrude_move ............. [T]
│   │
│   ├─ B5. Curve / otros
│   │   ├─ curve.draw / curve.pen_tool ............................. [S→B]
│   │   └─ dynamic paint brush (stroke) ............................ [B]
│   │
│   └─ B6. Selecciones gestuales (continuas pero no datos)
│       └─ select_box / select_circle / select_lasso ............... [L]
│
├─ C. SLIDERS / NUMBER FIELDS / COLOR  (UI drag · msgbus, NO modal)
│   │   sensor: bpy.msgbus.subscribe_rna por tipo + is_updated_shading
│   │   (miles de props → agrupadas por familia RNA)
│   │
│   ├─ C1. Scene / Render / Output / ViewLayer / World
│   │   ├─ Render: samples, exposure, film, motion_blur,
│   │   │   performance, light_paths (Cycles), eevee_* ............. [P]
│   │   ├─ Output: resolution_x/y, fps, frame_start/end/step ........ [P/C]
│   │   ├─ ViewLayer: passes, samples, override .................... [P]
│   │   ├─ Scene: gravity, unit_settings, keying_sets, audio ....... [P]
│   │   ├─ World: color, strength, mist, surface sockets ........... [P]
│   │   └─ Color management: view_transform, look, exposure,
│   │       gamma, sequencer_colorspace, curves .................... [P]
│   │
│   ├─ C2. Object / Constraints / Modifiers / Particles / Physics
│   │   ├─ Object: location/rotation/scale fields, delta_*,
│   │   │   visibility, display, instancing, relationships ......... [P/T]
│   │   ├─ Constraints (cada tipo): influence, target,
│   │   │   owner_space, target_space, parámetros propios .......... [P]
│   │   ├─ Modifiers (cada tipo): todos los inputs numéricos ....... [P]
│   │   ├─ Geometry Nodes modifier inputs (5.2: RNA properties) .... [P ⚠]
│   │   ├─ Particle settings: count, lifetime, velocity,
│   │   │   physics, render, children, field_weights ............... [P]
│   │   └─ Physics: cloth (stiffness/damping/pressure),
│   │       soft_body, rigid_body (mass/friction), field,
│   │       collision, fluid, dynamic_paint, ocean ................. [P]
│   │
│   ├─ C3. Data por tipo de ID
│   │   ├─ Mesh: auto_smooth, customdata, remesh, skin ............. [P]
│   │   ├─ Curve/Surface: resolution, bevel_depth, taper,
│   │   │   extrude, offset, path_duration ......................... [P]
│   │   ├─ Light: energy, color, size, spot_size/blend,
│   │   │   area shape, shadow_soft_size, cutoff ................... [P]
│   │   ├─ Camera: lens, sensor, clip_start/end, shift,
│   │   │   dof (focus_distance, aperture_fstop), passepartout ..... [P]
│   │   ├─ Armature: bone collections visibility, display,
│   │   │   bone custom_shape_scale, envelope ...................... [P/C]
│   │   ├─ Lattice: points_u/v/w, interp ........................... [P]
│   │   ├─ MetaBall: resolution, threshold, stiffness .............. [P]
│   │   ├─ Volume: display, velocity, grid ......................... [P]
│   │   ├─ PointCloud: radius, position ............................ [P]
│   │   ├─ Speaker: volume, pitch, attenuation ..................... [P]
│   │   └─ LightProbe: influence, clip, grid_resolution ............ [P]
│   │
│   ├─ C4. Material / Node trees (sockets default_value)
│   │   ├─ Shader nodes: Principled (roughness/metallic/IOR/
│   │   │   transmission/...), todos los sockets de cada nodo ...... [P]
│   │   ├─ World nodes: background strength/color, sky ............. [P]
│   │   ├─ Compositor: todos los inputs de cada nodo ............... [P]
│   │   └─ Geometry Nodes: todos los sockets de cada nodo .......... [P]
│   │
│   ├─ C5. Geometry Nodes modifier inputs  ⚠ CAMBIO 5.2
│   │   └─ modifier.properties.inputs[id].value / .type /
│   │       .attribute_name  (ya NO modifier["Socket_X"]) .......... [P ⚠]
│   │
│   ├─ C6. Drivers / animación auxiliar
│   │   ├─ driver expression, target values, influence ............. [P→I]
│   │   ├─ keying set values ....................................... [P]
│   │   └─ NLA strip influence / blend / repeat .................... [P]
│   │
│   └─ C7. Widgets especiales (drag continuo compuesto)
│       ├─ color wheel / picker (Color, Vector de color) ........... [P]
│       ├─ color ramp: drag de stops / position .................... [P]
│       ├─ curve mapping: drag de puntos / handles ................. [P]
│       ├─ vector / euler / quaternion fields ...................... [P]
│       ├─ rotation axis-angle ..................................... [P]
│       └─ unit fields (length/area/volume/camera lens) ............ [P]
│
├─ D. DRAGS DE EDITOR  (estructura / datos, no transform puro)
│   ├─ D1. Node editor
│   │   ├─ node.link / link_make / links_cut / links_mute .......... [C]
│   │   ├─ drag de reroute / frame / group ......................... [L/C]
│   │   ├─ repeat_zone / simulation_zone item drag ................. [C]
│   │   └─ node tree interface (sockets) drag ...................... [C]
│   │
│   ├─ D2. Outliner
│   │   ├─ drag-drop de datablocks / collections ................... [C]
│   │   ├─ reorder de collections/objetos .......................... [C]
│   │   └─ visibility toggles (ojo/monitor/render) ................. [C ⚠ DD-03]
│   │
│   ├─ D3. Dope Sheet / Graph Editor / NLA
│   │   ├─ drag de keyframes / handles ............................. [C]
│   │   ├─ scale de keys / fade de NLA ............................. [C]
│   │   └─ drag de strips / markers ................................ [C]
│   │
│   ├─ D4. VSE
│   │   ├─ drag de strips / handles / slip ......................... [C]
│   │   ├─ fade / volume / blend ................................... [P/C]
│   │   ├─ retiming / speed control ................................ [C]
│   │   └─ drag de efectos / transiciones .......................... [C]
│   │
│   ├─ D5. UV editor
│   │   ├─ drag de verts / islands ................................. [B]
│   │   └─ pin / weld / stitch ..................................... [C]
│   │
│   ├─ D6. File / Asset browser
│   │   └─ drag-drop de assets / archivos .......................... [C]
│   │
│   └─ D7. Editores sin datos de escena
│       └─ Text / Console / Spreadsheet / Info / Properties nav .... [L]
│
├─ E. DIRIGIDO POR TIEMPO  (autónomo · frame_change)  [I]
│   │   sensor: frame_change_pre/post + Window.find_playing_scene
│   │   política: replicar INPUTS, evaluar local (NO streamear outputs)
│   │
│   ├─ E1. Playback / scrub ........................................ [I/M]
│   ├─ E2. Animation: Actions / NLA / slots (4.4+) ................. [I]
│   ├─ E3. Drivers (evaluados por frame) ........................... [I]
│   ├─ E4. Geometry Nodes Scene Time / ocean / noise / wave ........ [I]
│   └─ E5. Constraints evaluados por frame ......................... [I]
│
├─ F. FÍSICA / SIMULACIÓN  (autónomo · point cache)  [I/B]
│   ├─ F1. Cloth / Soft Body ....................................... [I]
│   ├─ F2. Rigid Body / rigid_body_constraint ...................... [I]
│   ├─ F3. Particles / Hair dynamics ............................... [I]
│   ├─ F4. Fluid / Smoke / Dynamic Paint / Ocean ................... [I]
│   └─ F5. Simulation Nodes (5.x, bake de cache) ................... [I/B futuro]
│
└─ G. LOCAL-ONLY / METADATA
    ├─ G1. Viewport nav, UI state, selección, objeto activo,
    │   tool settings, workspace/screen layout ..................... [L]
    └─ G2. frame_current, is_animation_running, scrub state ........ [M]
```

---

## Cómo se detecta cada rama (para tu clasificador)

| Rama | Sensor primario | Señal auxiliar |
|---|---|---|
| **A, B, D (drag)** | `Window.modal_operators` (idname) | `DepsgraphUpdate.is_updated_transform/geometry` |
| **C (sliders)** | `bpy.msgbus.subscribe_rna` por tipo RNA | `is_updated_shading` + tasa; **no** aparecen en `wm.operators` |
| **E, F (tiempo)** | `frame_change_*` + `Window.find_playing_scene(scrub=True)` | `Depsgraph.id_type_updated()` |
| **G1** | — | skip |
| **G2** | `frame_change_pre` | presence `update_user_metadata` |

## Tres notas que importan para tu implementación

1. **⚠ C5 / Geometry Nodes en 5.2:** los inputs de modifier GN ahora son `modifier.properties.inputs[id].value`, no `modifier["Socket_X"]`. Tu `dump_modifier_geometry_node_props` usa el camino legacy → es bug de fidelidad **y** familia de slider continuo a la vez. (Confirmado en las release notes de Python API 5.2.)

2. **A2/A3/B → `[T→B]`:** un drag de edit-mode o un stroke de sculpt es *transform* en la detección pero *geometría bulk* en el transporte. Para 1.0 lo más barato es **settle + commit de malla al terminar**; el stream numpy fino es fase 2.

3. **msgbus es ciego a A y E** (moves en viewport y animación no disparan msgbus; además se pospone hasta que terminan los operadores). Por eso el sensor universal sigue siendo `depsgraph_update_post`, y msgbus es la capa de precisión **solo para C** (sliders UI), donde además te regala coalescing nativo y writes sin undo.

¿Quieres que vuelque este árbol a un archivo `docs/CONTINUOUS-TAXONOMY.md` en el repo (con la tabla de políticas por carril y los idnames verificados), o que lo convierta en la tabla de clasificación que alimenta el `CommitTimer`/`state_sync`?

---

# you asked

message time: 2026-11-27 03:27:48

Estas seguro que es absolutamente todo el arbol?

---

# qwen response

No. Y me alegra que lo preguntes, porque si te dijera "sí, es absolutamente todo" te estaría mintiendo. Auditando el árbol contra la API real, encontré **huecos concretos** y, más importante, una **razón estructural por la que "absolutamente todo" no es una lista cerrada**.

## Huecos reales que se me quedaron fuera

**Modos / familias de operador que no listé:**
- **Particle Edit** (`particle.brush_edit`: comb, cut, add, length, weight, puff, kink) — un sistema de strokes continuo entero que omití.
- **Sculpt Curves** (`sculpt_curves.*`, el nuevo objeto Curves/pelo de 4.3+) — ni el modo ni el datablock `Curves` aparecen. De hecho el índice de `bpy.ops` lo lista como módulo separado.
- **UV Sculpt** (grab, relax, pinch — 4.0+) — modo de stroke continuo que no cubrí.
- **Herramientas modales de modelado mesh**: `extrude_region_move`, `inset_region`, `spin`, `bisect`, `knife_tool`, `rip_move`, `poly_build`, `loopcut_slide`, `duplicate_move` — son drags continuos y solo puse la familia `transform.*`.
- **Gizmos**: el drag del gizmo de transform, de radio de luz, de lens de cámara — interacción continua que no mencioné.
- **Annotation** (strokes de anotación, distinto del objeto Grease Pencil).

**Dominios de sliders que no listé:**
- **Shape keys**: `key_blocks[i].value` es un slider continuo clásico (y mueve geometría) — ausencia notable dado tu foco en pesos/deform.
- **Modificadores de F-Curve** (generator, envelope, cycles, noise, limits, stepped) + drag de puntos de envelope.
- **Brush / Tool settings**: radio, strength, auto_smooth, curvas de presión del pincel — sliders continuos que afectan los strokes.
- **VSE**: color balance (lift/gamma/gain), curvas, opacidad/volumen/pitch de strip, speed/retiming, strip de texto.
- **Custom properties (ID props)**: cualquier `obj["mi_prop"]` numérica es draggable.
- **Text object**, **Grease Pencil layer/material sliders**, **driver modifiers**, **Preferences** (orbit/zoom sensitivity, etc.).

## Por qué NUNCA puede ser un árbol cerrado

1. **La capa de sliders es infinita por construcción.** *Cada* propiedad RNA numérica/boolean/color es drag-to-edit. Son decenas de miles, más las **custom properties** y las **propiedades que añaden addons** (incluido el tuyo). No se enumeran una a una; se enumeran **por tipo** — que es exactamente lo que necesita una subscripción `msgbus`.
2. **Depende de contexto y versión.** Los operadores aparecen/desaparecen según modo, selección, addons y versión de Blender. 5.x añadió Curves, GN tools, retiming, simulation nodes; eliminó otros. Un árbol estático nace desactualizado.
3. **Mi árbol era una muestra representativa, no una enumeración.** Cubre los mecanismos y las familias grandes, pero no cada hoja.

## Qué "completo" sí puede significar (y es lo que te sirve)

Hay dos niveles distintos:

| Nivel | ¿Cerrable? | ¿Para qué sirve? |
|---|---|---|
| **Mecanismos + familias de operador + dominios de datos** | **Sí** (es finito y estable) | Es lo que alimenta tu clasificador |
| **Propiedades / sliders individuales** | **No** (custom props + addons + miles de RNA) | Solo enumerable en runtime |

## El punto de ingeniería que esto revela

Para tu addon, **hardcodear "todos los draggables" es el diseño equivocado**. Lo correcto es que el clasificador sea **data-driven**:

- Enumerar operadores modales en runtime (`Window.modal_operators` + registro de `bpy.types.Operator`) → cubre A/B/D **y addons y versiones** automáticamente.
- Enumerar propiedades por tipo RNA (`bpy.types.*.bl_rna.properties`, filtrando `is_readonly`, tipo básico) + subscribir `msgbus` por tipo → cubre C **incluidas custom properties**, sin lista fija.

Así el sistema es **completo por construcción** y sobrevive a 5.x y a terceros, en vez de perseguir un árbol imposible. El árbol que te di es **documentación** (el mapa conceptual); la cobertura real la da la enumeración dinámica.

---

¿Quieres que haga una **v2 del árbol con los huecos de arriba rellenados** (Particle Edit, Sculpt Curves, UV Sculpt, herramientas modales mesh, shape keys, F-curve modifiers, gizmos, VSE, brush settings, custom props), marcando qué es cerrable y qué es runtime? Puedo dejarlo como `docs/CONTINUOUS-TAXONOMY.md` con esa distinción explícita, que es lo honesto y lo útil para el TDD.

---

# you asked

message time: 2026-11-27 04:35:41

Como podriamos migrar el addon a data-driven de forma elegante, y a su vez manteniendo las funcionalidades ya descritas en los documentos?

---

# qwen response

Sí, y la clave para que sea elegante **y** no pierda nada de lo documentado es una distinción que hay que dejar grabada antes de tocar una línea:

> **Data-driven ≠ auto-replicar todo lo que expone RNA.** Si enumeras y replicas cada propiedad, rompes tres cosas a la vez: la fidelidad (props read-only/derivadas, estado de view-layer que no es ID), el rendimiento (ruido de miles de props) y la seguridad (INV-1). Lo elegante es volver **data-driven la superficie de replicación y la detección de interacción**, como *política declarativa curada y generada desde RNA*, y **congelar el sustrato** que garantiza el comportamiento documentado.

---

## 1. Qué se vuelve data-driven y qué se congela

| Se vuelve data-driven (política = datos) | Se congela (sustrato estable) |
|---|---|
| **A.** Esquemas de replicación (`bl_types` → descriptors) | Motor `replication/porcelain` + `repository` + **wire format** (Node/Commit/delta, grafo UUID) |
| **B.** Detección de interacción continua (registro de operadores + props RNA) | `can_publish` / **INV-1 host-only** / **DD-02** (guards de las 4 rutas de publicación) |
| **C.** Tabla de políticas de carril (transform/param/bulk/stroke/input/local) | Contrato de threading de `live_sync` + reconciliación Action/phantom (**KI-08**, `push_animation_dependencies`) |
| | Presence, timelines independientes, loop review |

La regla de oro: **la política decide *qué* replicar y por *qué carril*; el motor decide *quién puede publicar* y *cómo se serializa*.** La capa data-driven nunca atraviesa `can_publish`. Así INV-1/DD-02 sobreviven por construcción, no por disciplina.

---

## 2. Diseño de las tres capas

### Capa A — Esquemas como descriptors (sustituye los `include_filter` a mano)
Hoy `BlCollection.dump` tiene `include_filter=["name","instance_offset"]` hardcodeado (la causa raíz de DD-03). En su lugar, un descriptor por tipo, **generado desde RNA + overrides curados**:

```python
@dataclass
class ReplicationSchema:
    id_type: str
    include: set[str]          # baseline auto de bl_rna.properties (writable, no derivadas)
    exclude: set[str]
    lane: Lane                 # STRUCTURAL / PARAM / TRANSFORM / BULK / LOCAL
    bulk_attrs: dict           # p.ej. mesh.deform_verts → ("weight","group") numpy
    view_layer_overlay: bool   # DD-03: LayerCollection/Base (no-ID) → serializer aparte
    custom: str | None         # hook de serializer especial (mesh/armature/action/object)
    version_adapters: dict     # p.ej. GN inputs 5.2 vs legacy
```

- El **baseline** se genera introspectando `bl_rna.properties` (filtra `is_readonly`, tipos básicos/puntero/colección). Esto te da la superficie *candidata* completa y version-aware.
- Los **overrides curados** son donde vive el conocimiento que ya documentaste: las 10 propiedades de visibilidad de DD-03/EM-02c, el overlay de view-layer, los pesos bulk, el adaptador GN 5.2. **No se pierden con "auto"** porque son entradas explícitas de política.
- `dump/load` genéricos en una base leen el descriptor. Los casos especiales (geometría de mesh, edit-bones de armature, fcurves de Action, modifiers/pose de Object) se enchufan como **custom serializers** detrás de la *misma* interfaz `ReplicatedDatablock`. `BlObject`/`BlMesh`/`BlArmature` encogen a un descriptor + pocos hooks.

### Capa B — Registro de interacción (sustituye listas fijas)
En `register()` (no por frame):
- Enumerar subclases de `bpy.types.Operator` que definen `modal` → conjunto de operadores modales (cubre A/B/D del árbol **y addons y 5.x** automáticamente).
- Enumerar tipos RNA "calientes" → subscripciones `msgbus` **por tipo** (cubre C, incluidas custom properties).
- El clasificador consume `DepsgraphUpdate` flags + ese conjunto + tasa por ID + `Window.find_playing_scene`.

### Capa C — Tabla de carriles
`(id_type, update_kind) → lane + parámetros de settle/coalesce`. Es la pieza que conecta con el `CommitTimer`/`state_sync` que diseñamos antes. Declarativa, versionada, ajustable sin tocar código.

---

## 3. Cómo se preserva cada funcionalidad documentada

Este es el corazón de tu pregunta. Mapeo usando los IDs de decisión del TDD que revisamos:

| Documentado | Dónde vive en el diseño nuevo | Por qué se preserva |
|---|---|---|
| **INV-1 host-only + DD-02** (4 rutas) | Guard en el publish path del motor | La política nunca llama push sin `can_publish`; las 4 rutas siguen gateadas |
| **DD-03 / §10.9 / EM-02c** (visibilidad, 10 props + DATA armadura + LayerCollection) | Overrides curados + serializer de overlay view-layer | RNA auto **no** captura estado no-ID → se añade como política explícita, no se pierde |
| **§17.J.2 #2** asimetría Bone/EditBone | Custom serializer de armature (set `hide` en `datablock.bones` fuera de EDIT) | El hook especial se conserva enchufado al driver |
| **KI-08 / phantom / `push_animation_dependencies`** | Sin cambios en el commit flush | El clasificador solo enruta edits de Action al carril estructural; la reconciliación queda intacta |
| **§17.K.2** multi-armature emitter | El emitter de `live_sync` lee del registro (todas las armatures seleccionadas) | El protocolo ya lleva `armature_uuid` por hueso; solo cambia el emisor |
| **Pose live sync 60Hz / loop / timelines indep. / presence** | Sustrato congelado | No se toca |
| **GN inputs 5.2** (`modifier.properties.inputs`) | `version_adapters` seleccionado por `bpy.app.version` | Descriptor versionado; el legacy sigue para 4.x |
| **Fidelidad de pesos** (`clear_geometry` + guard de identidad) | `bulk_attrs` + hook de restauración garantizada tras mesh load | Se arregla la interacción que los perdía |

---

## 4. Migración elegante: strangler-fig, reversible, con red de paridad

No big-bang. Cada paso es reversible y **prueba** que no se pierde funcionalidad:

- **Fase 0 — Golden master.** Usa tu suite headless (121/131 checks) como red: snapshot del `dump()` actual por tipo → assert de que el driver nuevo produce el **dict idéntico**. Esta es la garantía formal de "no se rompió nada documentado".
- **Fase 1 — Descriptor + driver genérico** detrás de la *misma* interfaz `ReplicatedDatablock`. Migra **un tipo piloto de bajo riesgo** (`BlCollection` o `BlLight`) con **feature flag por tipo**; el `dump/load` viejo queda de fallback.
- **Fase 2 — Resto de tipos** uno a uno; los custom serializers (mesh/armature/action/object) se enchufan al driver.
- **Fase 3 — Registro de interacción + clasificador** data-driven; el emitter de `live_sync` lee del registro.
- **Fase 4 — Tabla de carriles + `CommitTimer`/`state_sync`.**

**Compatibilidad garantizada:** el wire format de Porcelain no cambia → **Host-nuevo habla con Cliente-viejo**. Los descriptors son *política local a cada peer*, versionada. Una sesión mixta funciona porque lo que viaja (Node/Commit/delta/UUID/ownership) es idéntico.

---

## 5. Guardas para que "data-driven" no se vuelva un footgun

- **No auto-incluir** read-only/derivadas (`matrix_world`, `evaluated`, dimensions). El baseline las filtra; el override decide.
- **No perder DD-03 por "auto"**: el overlay de view-layer es política explícita, no se infiere de RNA.
- **Enumerar en `register()`, no por frame.** RNA introspection es barata una vez; el ciclo caliente solo lee el registro.
- **msgbus se limpia al cargar archivo** → re-subscribir en `load_post` con `@persistent` (la doc 5.2 lo confirma).
- **Custom properties opt-in**, no replicar todas por defecto.
- **Conservar los caminos bulk numpy** (`foreach_get/set`) en el driver genérico; no volver al loop Python por-vértice que causaba los fallos de pesos.

---

**En una frase:** vuelves data-driven la *superficie* (descriptors generados de RNA + overrides curados) y la *detección* (registro runtime), congelas el *sustrato* (motor, INV-1/DD-02, live_sync, phantom), y migras tipo-por-tipo con tests de paridad que demuestran que cada decisión documentada sigue viva. Elegante porque es aditivo y reversible; seguro porque la compatibilidad de wire y los guards no se tocan.

¿Quieres que lo convierta en una **enmienda al TDD** (nueva DD "Replicación data-driven" con el modelo `ReplicationSchema`, el mapa de preservación de arriba y las fases con feature flags), o que te deje el **scaffold del driver genérico + un descriptor piloto de `BlCollection`** con su test de paridad contra el `dump()` actual?

---

# you asked

message time: 2026-11-27 19:06:26

Hice este diagrama de la arquitectura muy idealizado sobre como creo que podria ser (Criticalo). Puedes hacer un diagrama sobre como es actualmente la arquitectura solamente teniendo en cuenta el codigo actual?

![image](https://cdn.qwenlm.ai/5239e36d-c3fa-4f5e-a775-f60238b68aa5/3c0c3f5c-823b-468d-8a85-eef7e0c22a22_Arquitectura.png?key=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyZXNvdXJjZV91c2VyX2lkIjoiNTIzOWUzNmQtYzNmYS00ZjVlLWE3NzUtZjYwMjM4YjY4YWE1IiwicmVzb3VyY2VfaWQiOiIzYzBjM2Y1Yy04MjNiLTQ2OGQtOGE4NS1lZWY3ZTBjMjJhMjIiLCJyZXNvdXJjZV9jaGF0X2lkIjpudWxsfQ.8fjw4JoLSAAFiKpY-tHzCXt-Db-1B_65oM-ZCn4emAE)

---

# qwen response

Tu diagrama es un **buen target** — de hecho es casi exactamente la arquitectura de dos carriles que diseñamos. Pero como retrato de lo que hay hoy, es idealizado en puntos concretos y verificables. Te lo critico contra el código y luego te dibujo el **as-is** real.

## Crítica: lo que tu diagrama asume vs. lo que hace el código

| Tu diagrama (ideal) | Realidad en el código actual |
|---|---|
| **Live Link Engine** recibe G/R/S (huesos, objetos, curvas, dope sheet) + sliders + otros | **Solo POSE (huesos)** tiene carril live (`live_sync.py`, TCP port+1). Objetos, sliders y drag de keyframes **no pasan por ningún live engine**: van por `on_scene_update` → `porcelain.commit+push` **síncrono, por evento**. |
| **"Un solo commit"** después de la transformación | Solo pose asienta así (early-return de `dragging` + `push_animation_dependencies`). Para sliders/objetos **no hay settle**: se commitea en cada update del depsgraph (los cientos/s que te traban Blender). |
| **Porcelain** = recibir escena + commit final | Porcelain corre **dentro del handler en cada update** de nodo armed/UP, no solo al inicio/final. Es el camino caliente, no el frío. |
| **Ctrl+Z** como acción lateral flotante | Es un camino pesado real: `undo/redo_post` → `resolve_deps_graph` → `sanitize_deps_graph(remove_nodes=True)` que **recorre todo el grafo** resolviendo/eliminando nodos. |
| **Misma escena / Nueva escena** al conectarse | **No existe.** Conectar por red **borra la escena del cliente** (limitación documentada en el README). El diálogo Combine/Replace/New es futuro. |
| *(omisiones)* | El diagrama no muestra: `update_external_dependencies` en **cada batch y fuera de guards** (DEF-03), la rama `porcelain.add` (datablocks nuevos), `purge_orphan_nodes`, el **gate `can_publish`/INV-1**, la **supresión de eco** (`applied_updates`), el **ApplyTimer** del cliente con su guard de identidad y `_force_apply`, el **server/Repository** que media, y el canal de **presence**. |

**El desajuste central:** tu diagrama dibuja un carril live universal + un commit único al asentar. El código tiene **un carril live solo para pose** y, para todo lo demás, **commit síncrono por evento dentro del handler**. Esa es exactamente la brecha que hay que cerrar.

Como target, además le faltan piezas: "Otros" necesita un **clasificador + carriles bulk/stroke** (no todo es transform), el live engine necesita **settle+reconciliación para no-pose**, y no aparecen ownership/eco/undo/presence, que son invariantes reales.

---

## Arquitectura ACTUAL (solo código existente)

```mermaid
flowchart TD
  subgraph HOST["HOST · main thread (bpy)"]
    DG["depsgraph_update_post<br/>on_scene_update · handlers.py"]
    DRAG{"dragging?<br/>interactive_transform_active"}
    ECHO["filtro de eco<br/>applied_updates"]
    GATE{"can_publish<br/>INV-1 host-only"}
    SF{"pose_stream_active?<br/>skip armature/object"}
    COMMIT["porcelain.commit + push<br/>SÍNCRONO · por evento<br/>dump completo + DeepDiff"]
    ANIM["push_animation_dependencies<br/>(solo is_live) → Action"]
    ADD["rama Scene: porcelain.add<br/>datablocks nuevos"]
    EXT["update_external_dependencies<br/>cada batch · FUERA de guards (DEF-03)"]
    PURGE["purge_orphan_nodes"]
    POSE["live_sync emitter<br/>SOLO huesos · evaluated_get"]
    FRAME["frame_change_pre<br/>update_client_frame"]
    UNDO["undo/redo_post<br/>sanitize_deps_graph(remove_nodes)"]
    OPS["SessionCommit / armed toggles<br/>operators.py"]
  end

  subgraph NET["TRANSPORTE"]
    SRV["Server + Repository graph<br/>Node / Commit / delta · replication/"]
    DATA["data socket (Dealer)"]
    CMD["command socket (Dealer)"]
    TCP["live_sync TCP port+1<br/>SOLO pose"]
  end

  subgraph CLIENT["CLIENT · main thread (bpy)"]
    CONN["Conectarse → fetch escena<br/>BORRA escena local (sin merge)"]
    APPLY["ApplyTimer · timers.py<br/>rdp.load COMPLETO de FETCHED<br/>guard identidad _applied_data<br/>_force_apply padre (bl_reload_parent)"]
    LST["LiveSyncTimer · live_sync.py<br/>phantom keyframes por hueso"]
    PRES["presence overlay<br/>cámara / selección / playhead"]
  end

  DG --> DRAG
  DRAG -- sí --> POSE
  DRAG -- no --> ECHO --> GATE --> SF --> COMMIT
  COMMIT --> ANIM
  DG --> ADD
  DG --> EXT
  DG --> PURGE
  OPS --> COMMIT
  UNDO --> DG
  COMMIT --> DATA
  ANIM --> DATA
  ADD --> DATA
  EXT --> DATA
  POSE --> TCP
  FRAME --> CMD
  DATA --> SRV --> APPLY
  CONN --> SRV
  CMD --> PRES
  TCP --> LST
```

### Mapa a archivos (para que sea trazable)
- **Hub síncrono:** `handlers.py::on_scene_update` (drag early-return, eco, `can_publish`, filtro streaming, commit/push por evento, `push_animation_dependencies`, rama Scene, `update_external_dependencies`, `purge_orphan_nodes`).
- **Carril live (solo pose):** `live_sync.py` (emitter + `LiveSyncTimer`, TCP port+1, phantom keys, `evaluated_get`).
- **Motor:** `replication/porcelain.py` (commit/dump/DeepDiff/push/apply), `repository.py` (grafo, do_commit/patch), `net.py`/`server.py` (sockets Dealer, server).
- **Cliente:** `timers.py::ApplyTimer` (load completo + guards), `presence.py` (overlay).
- **Undo:** `handlers.py::resolve_deps_graph` → `sanitize_deps_graph`.
- **Esquemas:** `bl_types/*` (include_filters; `BlMesh.clear_geometry`; pesos O(V·G) en `BlObject`; asimetría bones/edit_bones en `BlArmature`).

### Dos secuencias reales que delatan la brecha
- **Slider de shader:** `depsgraph update → on_scene_update → can_publish → porcelain.commit (dump material completo + DeepDiff) → push → ApplyTimer.load completo` — **repetido por cada evento del drag**. Sin live, sin settle.
- **Pose (G/R/S):** `dragging → return` (no commit) `→ live_sync emitter → TCP+1 → LiveSyncTimer (phantom)` a 60 Hz; al confirmar → `push_animation_dependencies` → **un** commit de Action. **Este es el único flujo que se parece a tu diagrama.**

---

**Nota:** el diagrama as-is **no incluye** `CommitTimer`, `state_sync`, registro data-driven, descriptors ni el diálogo de merge — porque **no existen en el código**; son la migración que propusimos. Tu diagrama idealizado es básicamente el *destino* de esa migración; el as-is de arriba es el *punto de partida*.

¿Quieres que lo deje como `docs/ARCHITECTURE-AS-IS.md` (Mermaid + mapa a archivos + las dos secuencias), y un `ARCHITECTURE-TARGET.md` con tu diagrama corregido (carril live universal con clasificador, settle+reconcile no-pose, ownership/eco/undo/presence explícitos, y el merge de escena como feature)?

---

# you asked

message time: 2026-11-27 19:14:25

Como deberia la arquitectura para que sea data driven de forma elegante y mantenible

---

# qwen response

La arquitectura objetivo se reduce a un principio que, si lo respetas, te da elegancia y mantenibilidad casi gratis:

> **Lo que varía con el tipo de dato, la versión de Blender o el contexto de interacción es DATOS o PLUGINS. Lo que no varía (transporte, ownership, threading, formato de wire, ciclo de vida) es CÓDIGO ESTABLE. El hot path es un pipeline genérico que *lee política*, nunca lógica por-tipo.**

Todo lo demás se deriva de ahí. Te lo dibujo y lo aterrizo.

## Las 4 capas

```mermaid
flowchart TB
  subgraph P["CAPA 1 · POLÍTICA — datos declarativos, versionados"]
    SCH["ReplicationSchema<br/>QUÉ replicar (por tipo)"]
    REG["InteractionRegistry<br/>QUÉ es interactivo (runtime)"]
    LAN["LanePolicy<br/>QUÉ carril · QUÉ timing"]
  end

  subgraph H["CAPA 2 · PIPELINE — código estable, genérico"]
    SEN["Sensor · depsgraph_update_post<br/>solo clasifica + encola"]
    QUE["Colas<br/>dirty-set · live-outbox · graph_dirty"]
    SCD["Scheduler · bpy.app.timers<br/>CommitTimer (fast/settle) + LiveSyncTimer"]
  end

  subgraph A["CAPA 3 · ADAPTADORES — plugins tras interfaz estable"]
    SER["Serializers especiales<br/>mesh/armature/action/object/view-layer"]
    LAD["Adaptadores de carril<br/>transform/param/bulk/stroke"]
    VER["Adaptadores de versión<br/>GN 5.2 / legacy"]
  end

  subgraph S["CAPA 0 · SUSTRATO — congelado"]
    ENG["replication engine<br/>grafo UUID · wire format"]
    GUA["can_publish · INV-1 · DD-02"]
    TRN["transporte + threading<br/>sockets · timers · TCP live"]
  end

  SCH --> SEN
  REG --> SEN
  LAN --> SEN
  LAN --> SCD
  SEN --> QUE --> SCD
  SCD --> GUA --> ENG --> TRN
  SCH --> SER --> ENG
  LAN --> LAD --> TRN
  VER --> SER
```

- **Capa 0 (sustrato):** el motor `replication`, los guards `can_publish`/INV-1/DD-02, el transporte y el contrato de threading de `live_sync`. **No se vuelve data-driven.** Es lo que garantiza compatibilidad Host-nuevo/Cliente-viejo y la seguridad. La política *nunca* lo atraviesa.
- **Capa 1 (política):** tres artefactos declarativos. Son el corazón data-driven.
- **Capa 2 (pipeline):** sensor → colas → scheduler. Genérico, no cambia al añadir tipos.
- **Capa 3 (adaptadores):** lo específico por-tipo/versión, enchufado tras interfaces estables.

## Los 3 artefactos de política (el "data" del data-driven)

**1. `ReplicationSchema` — qué replicar.** Baseline generado de RNA + overrides curados (aquí viven DD-03, pesos, overlay de view-layer):
```python
SCHEMAS = {
 "Collection": Schema(include={"name","instance_offset",
                               "hide_viewport","hide_render","hide_select"},  # DD-03
                      view_layer_overlay=True, lane=STRUCTURAL),
 "Object":     Schema(custom="object", bulk={"deform_verts":("weight","group")},
                      live={"transforms"}, lane=STRUCTURAL),
 "Material":   Schema(custom="node_tree",
                      live={"node_tree.*.inputs.*.default_value"}, lane=STRUCTURAL),
 "Light":      Schema(include={"energy","color","size",...}, live={"energy"}),
}
```

**2. `InteractionRegistry` — qué es interactivo.** Enumerado en `register()`, **no por frame** (cubre addons y 5.x automáticamente):
```python
modal_ops = {op.bl_idname for op in bpy.types.Operator.__subclasses__()
             if hasattr(op, "modal")}
bpy.msgbus.subscribe_rna(key=(bpy.types.ShaderNodeSocketFloat,"default_value"), ...)
# re-subscribir en load_post (@persistent): msgbus se limpia al cargar archivo
```

**3. `LanePolicy` — qué carril y qué timing.** Tabla declarativa, primera coincidencia gana:
```python
LANES = [
 Rule(id="Action",   kind=ANY,        lane=STRUCTURAL,    timing=FAST),    # keyframes
 Rule(id="Object",   kind=TRANSFORM,  lane=LIVE_TRANSFORM,timing=SETTLE),
 Rule(id="Material", kind=SHADING,    lane=LIVE_PARAM,    timing=SETTLE),  # sliders
 Rule(id="Mesh",     kind=GEOMETRY,   lane=STRUCTURAL,    timing=SETTLE),  # strokes→bulk fase2
 Rule(id="*",        kind=STRUCTURAL, lane=STRUCTURAL,    timing=FAST),    # add/remove
]
```

## El contrato del pipeline (la elegancia está en lo que está PROHIBIDO)

| Etapa | Permitido | Prohibido |
|---|---|---|
| **Sensor** (handler) | leer uuid/flags, contexto del registry, tasa, supresión de eco, **encolar** | dump, commit, push, red, recorridos pesados, `bpy` mutante |
| **Scheduler** (timers) | drenar colas; **único** punto que llama publish (siempre vía `can_publish`) y emit live | lógica por-tipo (delega en adapters) |
| **Actuator cliente** | `ApplyTimer`: load completo + guards (estructural); `LiveSyncTimer`: write RNA directo, sin undo, echo-tag (live) | commitear (cliente es pasivo, INV-1) |

Esto convierte el handler actual (que hace todo síncrono) en un **sensor puro**, y mueve la lógica que ya depuraste (`push_animation_dependencies`, external-deps, rama Scene, purge) al scheduler **sin reescribirla**.

## El "contrato de elegancia" (reglas duras de mantenibilidad)

1. **Cero lógica por-tipo en el hot path.** Si necesitas un `if isinstance(...)` en el sensor/scheduler, es un adapter que falta.
2. **Todo lo específico es dato o plugin.** Añadir un tipo = descriptor (+ serializer si hace falta), nunca editar el pipeline.
3. **La política no puede saltarse `can_publish`.** INV-1/DD-02 se enforced en el sustrato, no por disciplina.
4. **Registry una vez en `register()`**; msgbus re-subscrito en `load_post`.
5. **Wire format congelado; política local a cada peer y versionada** → sesiones mixtas funcionan.
6. **Cada cambio de schema tiene test de paridad** (golden master contra el `dump()` previo) → preserva lo documentado de forma demostrable.
7. **Bulk siempre numpy** (`foreach_get/set`), nunca loop por-vértice.
8. **Migración por-tipo con feature flag**; el camino viejo queda de fallback (strangler-fig).

## La prueba de elegancia: un caso real

**Soportar `energy` de luz como continuo** = añadir `live={"energy"}` al schema de `Light` + una regla `Rule(id="Light", kind=SHADING, lane=LIVE_PARAM, timing=SETTLE)`. **Cero cambios en el pipeline, el motor o el transporte.** Eso es lo que significa data-driven elegante: el coste de añadir comportamiento es *datos*, no *código*.

## Layout de módulos resultante

```
policy/        schemas.py · lanes.py · registry.py · generate.py · versions/
pipeline/      sensor.py · queues.py · scheduler.py
adapters/      serializers/{mesh,armature,action,object,view_layer}.py
               lanes/{transform,param,bulk,stroke}.py
replication/   ← CONGELADO (sustrato)
live_sync.py   ← transporte generalizado (contrato congelado)
timers.py      ← ApplyTimer + LiveSyncTimer (actuators)
bl_types/      ← encoge a descriptor + hooks (o lo absorben adapters)
```

---

**En una frase:** sustrato congelado (motor + guards + transporte) → política declarativa en tres artefactos (schema/registry/lanes) → pipeline genérico sensor-colas-scheduler → adapters por-tipo/versión. Elegante porque el hot path no tiene lógica por-tipo; mantenible porque cada preocupación tiene una única fuente de verdad, versionada y con test de paridad; y seguro porque los invariantes documentados viven en el sustrato, intactos.

Esto es el *target* del diagrama as-is que dibujamos, y se alcanza con la migración strangler-fig por fases (descriptor + driver genérico → tipos uno a uno → registry → lanes/scheduler).

¿Quieres que lo consolide como **`docs/TDD` enmienda "Arquitectura data-driven"** (las 4 capas, los 3 artefactos con su esquema, el contrato del pipeline, el contrato de elegancia y el mapa de preservación DD-02/DD-03/INV-1/KI-08), o que empiece por el **scaffold de `policy/` + `pipeline/sensor.py`** con un piloto de `BlCollection` y su test de paridad?

---

# you asked

message time: 2026-11-27 20:00:05

https://github.com/devangel-gonzalez/blender-sync/ El TDD menciona problemas sobre que al conectarse, el cliente no recibe todos los datos, por ejemplo, los huesos salen mostrados cuando en el host esta oculto, o que los objetos ocultos en el viewport aparezcan en el cliente mostrados etc. Ese problema se soluciona tocando /bl_types?
Y tengo otra pregunta respecto a los permisos, Multiuser original tiene un mecanismo de permisos  COMMON, True Level Playblast arrastra eso y usa can_publish como parche, pero no soluciona el problema de raiz, por lo que por pura arquitectura el cliente todavia puede hacer commits en puntos ciegos del codigo. Entonces mi pregunta es, podemos limpiar el codigo para solucionar esto sin romper el comportamiento que ya existe y funciona para el ambos host y cliente?

---

# qwen response

Dos preguntas distintas, y las dos tienen respuesta limpia. Voy por partes, anclado en lo que leí del repo y del TDD.

---

## 1. ¿El bug de visibilidad se arregla tocando `/bl_types`?

**Sí, `bl_types` es donde vive el fix** — los esquemas `dump()/load()` son la superficie de fidelidad, y el TDD ya lo diagnostica como **DD-03: "no es un fallo de transmisión, las propiedades nunca se serializan"**. Pero con **tres matices** que importan para no hacerlo a medias:

| Caso | Qué tocar en `bl_types` | ¿Basta el filtro? |
|---|---|---|
| **Object / Collection** (monitor, render, `hide_select`) | Ampliar `include_filter` en `bl_object.py` / `bl_collection.py` | **Sí.** Sus loaders son genéricos sin whitelist (§17.J.2 #3): aplican lo que venga en el dict |
| **Armature** (huesos ocultos) | Ampliar filtro **＋ lógica de load** en `bl_armature.py` | **No solo el filtro.** Asimetría Bone/EditBone (§17.J.2 #2): el dump lee `armature.bones` pero el load escribe `edit_bones` en EDIT, y `EditBone` no tiene `hide`. Hay que setear visibilidad sobre `datablock.bones`/collections **al salir de EDIT** |
| **Ojo de viewport** (oculto en viewport → visible en cliente) | **Serializer de overlay nuevo** (view-layer), no un filtro | **No es un filtro.** El ojo es `LayerCollection.hide_viewport` / `hide_get()` (Base) / `exclude` / `holdout` / `indirect_only` = **estado de ViewLayer, NO un ID**. No está en el datablock, así que no se añade al `include_filter`. El TDD lo planea como overlay keyed por UUID en `bl_scene.py` (§10.9, EM-02c: 10 props + DATA armadura) |

**Y arregla connect a la vez:** el snapshot que recibe el cliente al conectarse usa el **mismo `dump()`**. Si la propiedad no está en el dump, falta en el snapshot y en el ongoing por igual. Por eso corregir el esquema cura ambos caminos, no solo el de connect.

*(Los pesos son un bug aparte, también en `bl_types` pero interaccionando con `timers.py`: `BlMesh.clear_geometry` los destruye y el guard de identidad de `ApplyTimer` suprime el reload que los restauraría. No es DD-03.)*

---

## 2. Permisos: ¿se puede limpiar la raíz sin romper lo que funciona?

**Sí, y el fix raíz es sorprendentemente pequeño.** Primero el diagnóstico correcto:

**La causa raíz no es `can_publish`.** Es que el modelo de autorización de la librería es **simétrico** (pensado para colaboración multi-user entre iguales): `Repository.assert_modification_rights` acepta `owner in [self, RP_COMMON]`, o sea **COMMON = escribible por cualquiera**. True Level es **asimétrico** (Host autoritativo, Cliente pasivo). `can_publish` parchea **una sola ruta** (el bucle del handler), pero el resto de rutas que publican llaman a la librería directamente y pasan por COMMON:

- `update_external_dependencies()` → commit+push directo (DEF-03)
- rama Scene de `on_scene_update` → add+commit+push sin `can_publish` (DD-02)
- `SessionCommit` / armed toggles
- `purge_orphan_nodes` → `porcelain.rm`

**El choke point real es `assert_modification_rights`**, porque lo llaman **todas** las operaciones que mutan por wire: `porcelain.push`, `porcelain.rm`, `porcelain.lock/unlock`. (`porcelain.commit` es local, no envía; el leak es el push.) Y lo que **no** lo llama queda intacto: `apply/load`, `fetch`, y presence (`update_user_metadata` usa el `Repository.push` crudo de socket, sin assert).

### El fix raíz: hacer el sustrato role-aware

Un campo de rol + un cuerpo de función. Nada por-ruta:

```python
# repository.py — el invariante vive AQUÍ, no en un parche por-ruta
def assert_modification_rights(self, node_id):
    node = self.graph.get(node_id)
    if node is None:
        raise ...
    # NUEVO: modelo asimétrico en el sustrato
    if self.role != ROLE_HOST:                      # VIEWER nunca publica
        raise NonAuthorizedOperationError(...)      # ni siquiera COMMON
    if node.owner not in [self.username, RP_COMMON]:
        raise NonAuthorizedOperationError(...)
```

`role` se fija en `host()` / `connect()`. Con esto:

- **Todas las rutas quedan gateadas centralmente**, incluidos los puntos ciegos, porque todas funnel por `push/rm/lock → assert`. Ya no dependes de que cada caller recuerde el guard.
- **`can_publish` queda redundante** para seguridad (puedes dejarlo como early-out de rendimiento o borrarlo). El invariante ya no vive ahí.
- **COMMON se conserva** con su semántica para el Host (host puede publicar COMMON, los tipos `bl_check_common` siguen funcionando). Solo se reinterpreta como "escribible por peer con rol HOST", no "por cualquiera".

### Por qué NO rompe lo que funciona

| Comportamiento | ¿Se toca? |
|---|---|
| Host publica owned/COMMON (todas las rutas) | **No.** role=HOST pasa la lógica de ownership existente, idéntica |
| Cliente apply / fetch / load | **No.** No llaman al assert |
| Presence (cámara/selección/playhead) | **No.** Usa push crudo de socket, sin assert |
| Keyframes / reconciliación phantom / live sync | **No.** Son apply + emit, no publish del cliente |
| Commits accidentales del cliente en puntos ciegos | **Sí, se eliminan** — pero eso es el bug (DEF-03/DD-02), no comportamiento deseado |
| Formato de wire / datos de ownership | **No.** El rol es local → compatibilidad Host-nuevo/Cliente-viejo intacta |

**Endurecimiento opcional (defensa en profundidad):** que el **server** también rechace publish de un peer con rol VIEWER (protege contra un cliente modificado). Pero el fix raíz para los puntos ciegos honestos es el assert role-aware del lado cliente; el server es bonus.

**Verificación:** tests de paridad — host publica igual que antes; cliente apply/presence igual; cliente publish ahora denegado **en todas partes**, incluidos los cuatro puntos ciegos de DD-02.

---

## El hilo conductor

Esto es exactamente el principio de la arquitectura data-driven que diseñamos: **INV-1 pertenece al sustrato (choke point), no a un parche por-ruta.** `can_publish` era el parche; `assert_modification_rights` role-aware es el invariante en su sitio. Y es prerequisito de la migración data-driven: cuando la política decida "qué replicar", ya no podrá saltarse el permiso, porque el permiso vive en el único punto por donde todo publish pasa.

¿Quieres que lo aterrice como **enmienda al TDD** (DD-03 con los tres matices de `bl_types` + nueva DD "Autorización role-aware en el sustrato" con el cambio de `assert_modification_rights`, el mapa de rutas gateadas y los tests de paridad), o que empiece por el **parche mínimo de permisos** (role + assert) con su test de que los cuatro puntos ciegos quedan cerrados?

---
Powered by [AI Exporter](https://saveai.net)