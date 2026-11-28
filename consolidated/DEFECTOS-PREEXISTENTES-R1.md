# Defectos y observaciones preexistentes — R1

**Registro no normativo.** Observaciones del mantenedor durante la prueba de dos peers de fase 1 (25 nov 2026, Blender 5.2.0 LTS, código `0a0e511`).
**Ninguna se corrige en fase 1.** Se registran para asignarles fase propia. Los IDs `OBS-F1-xx` son locales de este registro, no normativos del SRS/TDD.

**Contexto de la prueba:** `.blend` real con personaje y animación; el Cliente se conecta desde un `.blend` fresco. Se contrastó además con un `.blend` ligero de rig básico y con otro de 2 armaduras / 2000 huesos.

---

## 1. Resumen

| ID | Observación | Atribución | Gravedad | Fase |
| --- | --- | --- | --- | --- |
| OBS-F1-01 | Pose del Host no siempre llega al Cliente en `.blend` pesado; con `A` (seleccionar todos los huesos) sí llega | Preexistente, declarado por el mantenedor | Alta | sin asignar |
| OBS-F1-02 | El overlay no se limpia al seleccionar otro hueso; se limpia al insertar un keyframe | Preexistente, declarado por el mantenedor | Media | sin asignar |
| OBS-F1-03 | Lag del Host al mover huesos, **solo** en el `.blend` pesado y **solo** hosteando | Preexistente, declarado por el mantenedor | Alta | sin asignar |
| OBS-F1-04 | Log engañoso: `owner is 'COMMON' ... and not common` | Preexistente, verificado en código | Baja | sin asignar |
| OBS-F1-05 | **Crash `EXCEPTION_ACCESS_VIOLATION`** al mover el keyframe temporal en el hueso que el Host estaba trabajando | **PREEXISTENTE — reproducido en `r1-base` y con OpenGL.** Use-after-free de FCurve en el depsgraph | **Crítica** | sin asignar · candidata a fase propia antes de la del overlay |
| OBS-F1-06 | El arnés falla 2 checks del overlay al confirmar | **Preexistente, MEDIDO** en `f00d655` | Media | sin asignar |
| OBS-F1-07 | `ERROR:root:Failed to create default cache directory ({e})` — placeholder sin formatear | Preexistente, visto en log | Baja | sin asignar |
| OBS-F1-08 | El vídeo `hiikaiti.mp4` no se transmite; aviso de archivo ausente repetido en cada apply | Preexistente. **El mantenedor lo clasifica como problema pequeño** | **Baja** | familia DD-13 / DD-06, fase 4 |

---

## 2. Detalle

### OBS-F1-01 · Transferencia de pose incompleta en `.blend` pesado

**Observado.** En el `.blend` real, si el hueso **ya tiene keyframes insertados**, la transformación no llega al Cliente. En huesos **sin** keyframes sí llega; y si a esos huesos se les inserta un keyframe y luego se transforman, entonces sí se transfiere por Live Sync. En un `.blend` ligero con rig humano básico funciona bien incluso con keyframes, aunque a veces algunos huesos no responden hasta seleccionar todos con `A`.

**Lectura del asistente, no medida.** El emisor de pose usa la armadura activa y la selección; el síntoma «con `A` sí funciona» apunta a un problema de **ámbito de selección/iteración de huesos**, no de transporte. Encaja con la limitación ya registrada de R1: el emisor solo mira la armadura activa.

**No se toca en fase 1.** RG-01 se marcó PASS porque el comportamiento es **idéntico al anterior a los parches**, que es exactamente lo que exige el criterio de regresión.

**Qué mediría una fase propia:** número de huesos seleccionados vs. número de mensajes emitidos por tick, en `.blend` pesado y ligero, con y sin curvas preexistentes.

---

### OBS-F1-02 · Limpieza del overlay diferida

**Observado.** Al transformar y después seleccionar otro hueso, el keyframe temporal **no se limpia** hasta que se inserta un keyframe real.

**Relación conocida.** Es la misma familia que OBS-F1-06 y que el hueco documentado de `_on_end`. La poda del overlay depende de la invalidación y del siguiente apply de Action, no de la deselección inmediata.

**No se toca en fase 1.** RG-03 PASS: igual que antes.

---

### OBS-F1-03 · Lag del Host solo en el `.blend` pesado

**Observado.** Al mover huesos del personaje en el `.blend` real, Blender se ralentiza **en el Host**. Sin hostear, el mismo `.blend` no se ralentiza. En un `.blend` con 2 armaduras y 2000 huesos **no** ocurre.

**Lectura del asistente, no medida.** Que 2000 huesos no lo provoquen pero el `.blend` real sí descarta «número de huesos» como causa única. Sospechosos: número de nodos del grafo de replicación, mallas con shape keys (`Key:Key.004` aparece en cada batch), y el coste de `dump`/`compute_delta` por batch. Los logs muestran batches con ~20 objetos por actualización, lo que sugiere **depsgraph amplio**, no pose.

**Candidato a medición:** VP-10 (filtro por tipo, H-04) sigue sin ejecutar y es exactamente el instrumento para esto. **H-04 no se toca antes de medir**, como ya decidió el mantenedor.

---

### OBS-F1-04 · Log engañoso en el rechazo de Actions

**Log literal, repetido decenas de veces por segundo:**

```
Live Sync: Action 1da26c2c-... rejected - owner is 'COMMON', not 'user_Ijj4BE' and not common
```

**Verificado en código.** El mensaje se emite en `handlers.py:229-234` cuando falla el test:

```python
if not (action_node.owner == session.repository.username
        or action_impl.bl_check_common):
```

`BlAction` declara `bl_check_common = False`, así que un Action `COMMON` **no** pasa el test, y el texto afirma «and not common» cuando el owner **sí** es `COMMON`. Lo que quiere decir es «y este tipo no acepta COMMON».

**Importante: esto es solo diagnóstico, no una fuga.** Ese bloque únicamente escribe log; no publica. La publicación real está guarded por `can_publish`. La regla correcta ya está implementada en `can_publish`, que sí permite `COMMON` al Host.

**Riesgo real:** este log inunda la consola del Cliente y **contamina el diagnóstico** de cualquier otro defecto. Corregir el texto es barato, pero es cambio de código y necesita su fase.

---

### OBS-F1-05 · Crash al mover el keyframe temporal — SIN ATRIBUIR

**Observado.** Durante AC-F1-11, al mover **el keyframe temporal en el hueso que el Host estaba trabajando**, Blender del Cliente crasheó:

```
Error : EXCEPTION_ACCESS_VIOLATION
Address : 0x00007FFA03AD5BB6
Module : ntdll.dll
Thread : 00004304
```

**ATRIBUCIÓN CERRADA el 25 nov 2026: PREEXISTENTE.** El mantenedor reprodujo el crash **en `addon-r1-base` (`f00d655`, sin ningún parche de fase 1)** y **también con el backend OpenGL**. Dos conclusiones inmediatas:

1. **No lo causa la fase 1.** Está en la línea base.
2. **La hipótesis «backend Vulkan + driver AMD» queda FALSADA.** Se registra la reversión, no se borra: el stack de Vulkan era otra manifestación de la misma corrupción de memoria, no la causa.

**Stack con OpenGL — mucho más diagnóstico:**

```
MEM_lockfree_freeN
blender::BKE_fcurve_free
blender::animrig::StripKeyframeData::~StripKeyframeData
blender::bke::action_free_data
blender::deg::deg_free_eval_copy_datablock
blender::deg::deg_update_eval_copy_datablock
blender::deg::deg_task_run_func
tbb::detail::d2::function_task<blender::Task>::execute
blender::deg::evaluate_graph_threaded_stage
blender::deg::deg_evaluate_on_refresh
blender::deg_flush_updates_and_refresh
blender::scene_graph_update_tagged
blender::wm_event_do_depsgraph
blender::WM_main
```

Mismo `EXCEPTION_ACCESS_VIOLATION`, misma lectura de `0xFFFFFFFFFFFFFFFF`, **`# Python backtrace` vacío** otra vez. Pero el lugar cambia por completo: ya no es GPU, es **liberación de un FCurve dentro del destructor de los datos de animación de una copia evaluada del Action**, en un hilo del depsgraph (TBB).

**Qué es eso en términos llanos.** Blender está destruyendo la copia evaluada de un Action y, al liberar sus curvas, encuentra memoria ya liberada o un puntero corrupto. Es la firma clásica de **use-after-free / doble liberación de FCurve**.

**Hipótesis fundada en el código, no medida todavía.** Hay dos sitios del addon que **borran FCurves**:

| Sitio | Qué hace |
| --- | --- |
| `bl_types/bl_action.py:483` | `channelbag.fcurves.remove(stale_curve)` — poda las curvas que no vienen en el dump al recargar un Action |
| `live_sync.py:1379` | `fcurves.remove(fcurve)` — retira las curvas que el overlay había creado, al restaurar |

El escenario del crash encaja: el usuario **arrastra un keyframe temporal en el Dope Sheet del Cliente** —el editor mantiene un puntero vivo a ese `FCurve`/`KeyframePoint`— mientras el applier **recarga el Action entrante y poda curvas**, y el depsgraph evalúa el Action en paralelo. El propio código documenta este mecanismo en `push_animation_dependencies`: cada payload forzado hace que el visor reconstruya el Action con `BlAction.load`, «which destroys the temporary keyframe the pose streamer just wrote».

**Es hipótesis, no diagnóstico cerrado.** Lo probado es: preexistente, fuera de Python, en la vida media del FCurve del Action. Lo que falta es identificar cuál de los dos borrados corre en mal momento.

**Familia de diseño.** Toca la vida media de las curvas del overlay: **X-01** (procedencia), **D-02/D-03/D-04** (eliminación de fantasmas y poda acotada, fase 8) y la fase del overlay donde vive D-51. **No es un bug de permisos**: la fase 1 no lo causa ni lo puede arreglar.

**Prioridad propuesta, no decidida.** Es el único defecto conocido que **tira Blender**. Debería atribuirse y corregirse antes de abrir la fase del overlay, porque cualquier trabajo sobre `_set_keyframe` se apoyaría en una base que crashea. Lo decide el mantenedor.

**Cómo se investigaría, sin parche a ciegas:**

1. Reproducir con `--debug-depsgraph` para ver qué ID se está evaluando en el momento del fallo.
2. Reproducir con el Cliente **sin** overlay visible en el Dope Sheet: si no crashea, el editor con puntero vivo es parte del escenario.
3. Reproducir con un `.blend` sin Action entrante que pode curvas: aísla `bl_action.py:483` de `live_sync.py:1379`.
4. Solo entonces, criterio de aceptación antes del parche.

---

#### Histórico de la hipótesis descartada — backend Vulkan

**Stack recibido y analizado (25 nov 2026), primera versión.** El mantenedor aportó `blender.crash.txt`. El hilo que falla es el de dibujo, no el de Python:

```
vmaUnmapMemory
blender::gpu::VKBuffer::~VKBuffer
blender::gpu::VKStorageBuffer::`scalar deleting destructor'
blender::draw::overlay::Armatures::begin_sync
blender::draw::overlay::Instance::begin_sync
blender::DRWContext::engines_init_and_sync
blender::drw_draw_render_loop_3d
blender::view3d_main_region_draw
blender::WM_main
```

**Hechos del archivo, no interpretación:**

- `ExceptionCode: EXCEPTION_ACCESS_VIOLATION`, módulo `blender.exe`, acción **read** sobre la dirección `0xFFFFFFFFFFFFFFFF`.
- Las funciones son del **backend Vulkan** (`VKBuffer`, `VKStorageBuffer`, `vmaUnmapMemory` = Vulkan Memory Allocator) y del **overlay de armaduras** de Blender.
- **`# Python backtrace` está vacío.** No hay ningún frame de Python en el momento del crash.
- `amdvlk64.dll` (driver Vulkan de AMD) aparece en decenas de hilos; `vulkan-1.dll` 1.4.341.0 cargado.
- El historial de operadores previo al crash son `editmode_toggle` ×4 y `posemode_toggle`, y la categoría de panel activa era `Multiuser`.

**Lectura.** El crash ocurre al **destruir un buffer Vulkan del overlay de armaduras** durante el sincronizado de dibujo. Es una lectura de un puntero inválido dentro del backend gráfico. **No hay código del addon en la pila.** Las guardas de fase 1 son comprobaciones de rol en Python que impiden llamadas; no crean, destruyen ni reasignan buffers de GPU, y no hay frame de Python en el fallo.

**Conclusión provisional de entonces — DESCARTADA al reproducir con OpenGL:** la evidencia apuntaba a **un fallo del backend Vulkan de Blender 5.2 con el driver AMD**, disparado por el cambio frecuente de datos de armadura que provoca la replicación. **Sigue sin ser prueba de preexistencia**: para eso falta reproducirlo en `r1-base`. Lo que sí queda descartado con el stack es que el crash esté en el código Python de la fase 1.

**Prueba que se propuso y se ejecutó:** cambiar a **OpenGL** y repetir. **Resultado: sigue crasheando.** Hipótesis falsada. Se conserva el análisis como registro del razonamiento, no como conclusión vigente.

**Estado de atribución: CERRADA — preexistente.** El mantenedor atribuye los demás bugs a la versión previa, pero **este crash no se ha reproducido en `r1-base`**. No se afirma que sea preexistente ni que lo cause la fase 1.

**Por qué es plausible que sea preexistente, sin afirmarlo.** La fase 1 solo añade guardas de rol que **impiden** llamadas; no crea ni destruye datablocks. El crash ocurre en la manipulación de un keyframe temporal que el applier del Cliente puede estar reescribiendo simultáneamente — una carrera sobre `KeyframePoint` invalidado, en `live_sync.py`, archivo intacto. Pero es razonamiento, no evidencia.

**Cómo atribuirlo, paso exacto:**

1. En el worktree de la base:
   ```
   cd C:\Users\israe\Desktop\addon-r1-base
   ```
2. Repetir el escenario idéntico: Host trabajando un hueso, Cliente con el overlay de ese mismo hueso visible en el Dope Sheet, mover el keyframe temporal en el Cliente.
3. Repetir al menos 3 veces en cada versión, con `.blend` desechable.
4. Registrar: si crashea en base → preexistente; si solo crashea en HEAD → sospecha de fase 1 y se investiga antes de abrir fase 2.

**Guarda el `.crash.txt`** que Blender escribe en el directorio temporal; tiene el stack completo y es lo único que permite localizar la función.

**Nota:** AC-F1-11 se marcó PASS porque su criterio —«el Action no se publica desde el Cliente»— se cumplió al mover otro keyframe. El crash es un hallazgo **adyacente**, no un fallo del criterio. Queda registrado aparte para no mezclarlo.

---

### OBS-F1-06 · Los 2 checks del overlay al confirmar — MEDIDO

```
FAIL - curves we created are removed on confirm
FAIL - confirm leaves no orphan keyframe
```

**Atribución cerrada por medición:** idénticos en `f00d655` (`129/131`) y en `0a0e511` (`164/166`). Viven en `live_sync.py::_on_end` con `is_cancelled=False`.

**Es el objetivo de la fase del overlay**, junto con D-51 y X-01. No se corrige aquí.

---

### OBS-F1-07 · Placeholder sin formatear

```
ERROR:root:Failed to create default cache directory ({e})
```

Falta el prefijo `f` en la cadena. No afecta a los checks ni a la replicación; es ruido de diagnóstico. Cambio de una línea, para la fase de diagnóstico (13).

---

### OBS-F1-08 · Vídeo referenciado apunta a un archivo ausente de la caché

**Log literal, repetido en cada apply:**

```
Live Sync: image 'hiikaiti.mp4' points to a missing file:
C:\Users\israe\AppData\Roaming\...\true_level_playblast\cache\hiikaiti.mp4
```

**Qué significa.** El nodo de imagen se replica y se resuelve contra la caché local, pero **el archivo no está allí**. Tratándose de un `.mp4`, es un material con imagen de vídeo: la ruta viaja, el contenido no.

**Clasificación del mantenedor: problema pequeño.** El vídeo no se transmite. Es exactamente el terreno de **DD-13** (imágenes empaquetadas) y **DD-06** (caché), asignadas a la **fase 4**. No es un defecto nuevo de diseño, es una instancia observada de uno ya registrado. **Severidad bajada a Baja** por decisión del mantenedor.

**Efecto colateral.** El aviso se emite en cada apply y, junto con OBS-F1-04, inunda la consola. Ambos son candidatos a rate-limit en la fase de diagnóstico.

**No se toca en fase 1.**

---

## 3. Regla de tratamiento

1. **Ninguno de estos defectos se corrige dentro de fase 1.** La fase está cerrada con su alcance congelado.
2. Cada uno necesita **criterio de aceptación antes del parche**, igual que fase 1.
3. **OBS-F1-05 está atribuido: preexistente.** Reproducido en `r1-base` y con OpenGL. Es el único defecto conocido que tira Blender; se propone tratarlo antes de la fase del overlay. **Lo decide el mantenedor.**
4. Los intentos fallidos no se reescriben: si una corrección se revierte, se registra la reversión.