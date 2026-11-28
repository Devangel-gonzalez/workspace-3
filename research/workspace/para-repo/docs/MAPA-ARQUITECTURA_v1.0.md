# Mapa de arquitectura — True Level: Playblast

| Campo | Valor |
| --- | --- |
| Documento | MAPA-ARQ-PLAYBLAST-001 |
| Versión | 1.0 |
| Producto | True Level: Playblast (`true_level_playblast`) |
| Repositorio | `github.com/Devangel-gonzalez/blender-sync` · rama `main` |
| Revisión mapeada | **`f00d65591d64fc197f3a46c9dedf0dcfddce5a43`** (`f00d655`) |
| Fecha del commit | 16 nov 2026, 03:42:15 −0700 |
| Asunto del commit | `packaging: update manifest to 1.0.0 identity (D-18, D-19, D-20, D-25)` |
| Método | Clon del repo + parsing AST de todos los módulos + lectura dirigida de las rutas críticas |
| Documento hermano | `TDD-PLAYBLAST-001.md` (decisiones, defectos y especificación de R1) |
| Fecha de emisión | 16 nov 2026 |

---

## 0. Control del documento

### 0.1 Qué es y qué no es este mapa

Este documento describe **el código tal como existe hoy en `main`**: qué módulos hay, qué responsabilidad tiene cada uno, quién llama a quién, en qué hilo corre cada cosa, dónde están las guardas y qué huecos son verificables leyendo el fuente.

No es un documento de decisiones ni de especificación. Todo lo normativo (qué debe cambiar y por qué) vive en el TDD v4.0. Aquí se registra **el estado actual con evidencia de línea**, y se enlaza al TDD cuando el hueco ya tiene decisión asignada.

### 0.2 Relación con la revisión auditada — hallazgo importante

El TDD v4.0 audita la revisión `00b90a2` (12 nov 2026). Entre esa revisión y el `HEAD` actual hay tres commits:

| Commit | Asunto |
| --- | --- |
| `a19c2ef` | Renombrado README.MD a SRS.md |
| `660883e` | packaging: add GPL-3.0 license with upstream attribution (D-21) |
| `f00d655` | packaging: update manifest to 1.0.0 identity (D-18, D-19, D-20, D-25) |

El diff verificado es:

```
 LICENSE               | 695 +++++++++++++++++++++++++++++++++++++++++++++++
 SRS.md                | 736 ++++++++++++++++++++++++++++++++++++++++++++++++++
 blender_manifest.toml |  24 +-
 3 files changed, 1444 insertions(+), 11 deletions(-)
```

**Ningún fichero `.py` cambió.** Consecuencias prácticas:

1. Todas las referencias de línea del TDD v4.0 siguen siendo válidas para el código actual.
2. Todos los defectos y huecos registrados en el TDD siguen presentes en `main`; los tres commits son de empaquetado y documentación, no de comportamiento.
3. Este mapa y el TDD no pueden contradecirse en lo relativo al código: describen el mismo fuente.

**Nota de empaquetado (D-45).** El commit `a19c2ef` se titula «Renombrado README.MD a SRS.md», pero el árbol actual contiene **ambos** ficheros: `README.MD` (45 145 B) y `SRS.md` (53 248 B). El renombrado se ejecutó como copia, no como movimiento; `README.MD` sigue en el repo. El TDD (§4.10, nota al pie) trata `SRS.md` como denominación objetivo con el renombrado pendiente de ejecución: el estado real confirma que sigue pendiente.

### 0.3 Audiencia

Mantenedor y colaboradores que necesiten orientarse en el fuente antes de tocarlo; revisión técnica que necesite comprobar una afirmación del TDD contra el código; soporte que necesite saber qué ruta produce un síntoma.

### 0.4 Convenciones

- `archivo.py:NNN` = línea en `f00d655`. Verificable con `sed -n 'NNNp' archivo.py`.
- **Verificado** = leído en el fuente durante la elaboración de este mapa.
- **TDD §x** = el hueco o la decisión correspondiente ya está registrada allí; aquí solo se cita.
- Los diagramas son ASCII para que sobrevivan a cualquier visor; la versión visual está en `mapa-arquitectura.html`.

---

## 1. Vista de capas

El addon son **cinco capas** más dos dependencias vendorizadas. La dirección de dependencia es estrictamente descendente: ninguna capa inferior importa una superior.

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ CAPA 0 · ARRANQUE                                                            │
│   __init__.py (76 L)                                                         │
│   register()/unregister(): encadena el registro e inyecta las propiedades    │
│   RNA (WindowManager.session, ID.uuid, online_users, índices, menús)         │
└──────────────────────────────────────────────────────────────────────────────┘
                                     │
┌──────────────────────────────────────────────────────────────────────────────┐
│ CAPA 1 · INTERFAZ Y CICLO DE VIDA                                            │
│   operators.py (1367 L)  · 30 operadores + orquestación de sesión            │
│   ui.py (836 L)          · 8 paneles + 2 UIList + draw_commit_control        │
│   preferences.py (718 L) · SessionPrefs / SessionProps / ServerPreset        │
│   presence.py (604 L)    · overlay de usuarios (widgets + DrawFactory)       │
│   icons/                 · 7 PNG + registro de iconos                        │
└──────────────────────────────────────────────────────────────────────────────┘
                                     │
┌──────────────────────────────────────────────────────────────────────────────┐
│ CAPA 2 · REACCIÓN A EVENTOS DE BLENDER                                       │
│   handlers.py (375 L) · depsgraph / undo / redo / load_pre / frame_change    │
│   timers.py (467 L)   · 10 clases Timer;ApplyTimer es el aplicador remoto    │
│   shared_data.py (52) · SessionData: repository, applied_updates,            │
│                         live_sync_nodes (estado compartido entre módulos)    │
└──────────────────────────────────────────────────────────────────────────────┘
                                     │
┌──────────────────────────────────────────────────────────────────────────────┐
│ CAPA 3 · MOTOR DE LIVE SYNC (canal propio, TCP puerto+1)                     │
│   live_sync.py (1662 L)                                                      │
│     LiveSyncEngine · LiveSyncBroadcaster · LiveSyncReceiver                  │
│     HostPoseStreamer (Host) · ClientPoseApplier (Cliente) · _BoneEdit        │
│     FrameDecoder · helpers de rotación y de FCurve                           │
└──────────────────────────────────────────────────────────────────────────────┘
                                     │
┌──────────────────────────────────────────────────────────────────────────────┐
│ CAPA 4 · TRADUCCIÓN DE DATABLOCKS                                            │
│   bl_types/ (30 módulos) · un módulo por tipo bpy + dump_anything.py         │
│     BlObject · BlAction · BlArmature · BlCollection · BlScene · BlMesh …     │
│     Dumper/Loader genéricos con include_filter / exclude_filter              │
└──────────────────────────────────────────────────────────────────────────────┘
                                     │
┌──────────────────────────────────────────────────────────────────────────────┐
│ CAPA 5 · MOTOR DE REPLICACIÓN (biblioteca `replication`, vendorizada)        │
│   interface.py  · Session (singleton) + máquina de estados de conexión       │
│   porcelain.py  · API de alto nivel: add/commit/push/apply/lock/rm…          │
│   repository.py · Repository + GraphObjectStore (grafo de nodos) + Remote    │
│   protocol.py   · DataTranslationProtocol (registro de implementaciones)     │
│   objects.py    · 14 tipos de mensaje de cable (Commit, Node, Auth…)         │
│   net/          · transporte TCP + framing                                   │
│   server.py     · servicio de servidor (subproceso) + TTL + shell            │
└──────────────────────────────────────────────────────────────────────────────┘

DEPENDENCIAS VENDORIZADAS (en el repo y como wheel)
  deepdiff/    15 ficheros · 7 741 L  · diff/delta de diccionarios
  orderly_set/  2 ficheros · 1 210 L  · conjunto ordenado (orden de aplicación)
```

**Volumen medido**: código propio **18 163 líneas en 54 ficheros `.py`**; vendorizado 8 951 líneas; arnés `tests/test_live_sync.py` 1 627 líneas.

---

## 2. Inventario de módulos propios

### 2.1 Raíz

| Módulo | Líneas | Responsabilidad | Símbolos clave |
| --- | --- | --- | --- |
| `__init__.py` | 76 | Punto de entrada de la extensión; registro/desregistro y propiedades RNA | `register` L31, `unregister` L61 |
| `operators.py` | 1367 | 30 operadores `wm.session_*`; orquestación de sesión (host/join/stop), logging y timers | `initialize_session` L164, `on_connection_end` L201, `setup_logging` L244, `setup_timer` L272 |
| `handlers.py` | 375 | Reacción al depsgraph y a eventos de archivo; política de publicación | `on_scene_update` L163, `can_publish` L127, `push_animation_dependencies` L69, `update_external_dependencies` L57, `sanitize_deps_graph` L35 |
| `timers.py` | 467 | Bucles periódicos en hilo principal; aplicación de datos remotos | `Timer` L59, `ApplyTimer` L143, `LiveSyncTimer` L125, `DynamicRightSelectTimer` L279 |
| `live_sync.py` | 1662 | Motor completo de previsualización de poses por canal propio | `LiveSyncEngine` L1440, `HostPoseStreamer` L430, `ClientPoseApplier` L969 |
| `preferences.py` | 718 | Preferencias de addon, presets de servidor, propiedades de sesión | `SessionPrefs` L176, `SessionProps` L606, `on_global_live_sync_update` L600 |
| `ui.py` | 836 | Paneles del sidebar y overlay de sesión; dibujo de los botones de commit | `draw_commit_control` L536, `SESSION_PT_sync` L621 |
| `presence.py` | 604 | Overlay de otros usuarios (frustum, selección, nombre, modo) | `DrawFactory` L528, `presence_viewer` L592 |
| `shared_data.py` | 52 | Estado de sesión compartido entre módulos | `SessionData` L21, `session` L52 |
| `utils.py` | 235 | Utilidades: limpieza de escena, selección, preferencias, tiempo, tamaño | `clean_scene` L113, `get_selected_objects` L136, `flush_history` L78 |
| `environment.py` | 36 | Detección de IP local | `get_ip` L27 |

### 2.2 `bl_types/` — traducción de datablocks

`bl_types/__init__.py` define `__all__`, y **el orden de esa lista es el orden de ejecución** (comentario literal: `# Order here defines execution order`). `get_data_translation_protocol()` (L63) importa cada módulo y registra `impl._type → impl._class` en el protocolo.

Orden registrado: `bl_object`, `bl_mesh`, `bl_camera`, `bl_collection`, `bl_curve`, `bl_image`, `bl_light`, `bl_scene`, `bl_material`, `bl_armature`, `bl_action`, `bl_world`, `bl_metaball`, `bl_lattice`, `bl_lightprobe`, `bl_speaker`, `bl_font`, `bl_sound`, `bl_file`, `bl_node_group`, `bl_texture`, `bl_particle`, `bl_volume` (23) + variante de grease pencil según versión: `bl_gpencil` si `bpy.app.version >= (5,0,0)`, si no `bl_gpencil_legacy` + `bl_gpencil3`.

`bl_pointcloud` está **comentado fuera** de la lista con una nota: los PointCloud no se soportan hoy en la API de Python.

| Módulo | Líneas | Nota estructural |
| --- | --- | --- |
| `bl_object.py` | 1025 | El más grande. `BlObject` L625; `load_pose` L218, `dump_modifiers` L424, `load_modifiers` L580, `dump_modifier_object_refs` L519, `resolve_modifier_object_refs` L534, `dump_vertex_groups` L312, `dump_shape_keys` L356 |
| `bl_action.py` | 584 | `BlAction` L382; `load` L396 (reuso de slots + poda), `dump` L525, `dump_fcurve` L106, `load_fcurve` L157, `count_action_curves` L343, `count_action_keyframes` L360 |
| `bl_scene.py` | 650 | Escena, render y view layer; exclusiones condicionales por flags de sincronización (L621-633) |
| `bl_material.py` | 648 | Nodos de material y texturas |
| `bl_armature.py` | 215 | `BlArmature` L68; `load` L82 (reconstruye el objeto usuario y su colección), `dump` L163, `get_roll` L34 |
| `bl_mesh.py` | 234 | Geometría y atributos |
| `bl_collection.py` | 162 | `BlCollection` L87; `bl_check_common = True` |
| `dump_anything.py` | 770 | `Dumper` L367 / `Loader` L554 genéricos; conversión numpy para atributos de geometría |
| `bl_datablock.py` | 48 | `get_datablock_from_uuid` L23, `resolve_datablock_from_uuid` L35 |
| resto | 78–409 | Un módulo por tipo, mismo contrato |

**Contrato de cada implementación** (definido en `replication/protocol.py:24`, clase `ReplicatedDatablock`): `construct`, `dump`, `load`, `resolve`, `resolve_deps`, `needs_update`, `compute_delta`, más los atributos de clase `bl_id`, `bl_class`, `bl_check_common`, `bl_icon`, `bl_reload_parent`, `use_delta`, `is_root`.

### 2.3 `replication/` — motor de replicación

| Módulo | Líneas | Responsabilidad |
| --- | --- | --- |
| `interface.py` | 506 | `Session` L63: singleton con `connect` L90, `host` L148, `init` L200, `disconnect` L211, `listen` L396, handshake y snapshot; registro de callbacks (`on_exit`) |
| `porcelain.py` | 481 | API de alto nivel que usa todo el addon: `add` L24, `apply` L82, `commit` L152, `push` L245, `lock` L283, `unlock` L327, `rm` L387, `update_user_metadata` L418, `purge_orphan_nodes` L436 |
| `repository.py` | 338 | `Repository` L174 (`do_commit` L251, `assert_modification_rights` L269, `is_node_readonly` L278, `heads` L320, `index_sorted` L328); `GraphObjectStore` L41 (grafo + `rbfs_from` L107, `get_parents` L94); `Remote` L130 |
| `protocol.py` | 245 | `DataTranslationProtocol` L117: despacho por tipo hacia la implementación `bl_types` |
| `objects.py` | 246 | Mensajes de cable con `type_num`: `Commit`=1, `Node`=2, `Command`=3, `Delete`=4, `Right`=5, `Config`=6, `Snapshot`=7, `ServerSnapshot`=8, `Auth`=9, `Disconnect`=10, `Kick`=11, `UpdateClientsState`=12, `UpdateUserMetadata`=13, `RequestServerInfo`=14 |
| `net/__init__.py` | 658 | Transporte TCP efectivo (paquete) |
| `net.py` | 678 | **Código muerto**: el paquete `net/` sombrea al módulo. Ver §12.4 |
| `server.py` | 839 | `ServerNetService` L74, `ServerData` L543, `ServerTTL` L614, `ServerShell` L736, `cli` L784 — se ejecuta en **subproceso** |
| `ttl.py` | 72 | `heartbeat` L37; monitoreo de vida de clientes en subproceso |
| `constants.py` | 66 | Estados de nodo y de sesión, `RP_COMMON`, rutas de script de subproceso |
| `exception.py` | 58 | `ContextError`, `NonAuthorizedOperationError`, etc. |
| `utils.py` | 44 | Utilidades internas de la biblioteca |
| `__init__.py` | 18 | Declara `__version__ = "0.10.2"` (el wheel se llama `0.10.3`; ver §12.5) |

---

## 3. Arranque y registro

`__init__.py:31` `register()` ejecuta, en este orden:

```
logging.basicConfig(level=INFO, fmt="%(asctime)s CLIENT %(levelname)-8s %(message)s")
  │
  ├─ preferences.register()   → SessionPrefs, SessionProps, ServerPreset, ReplicationFlags…
  ├─ presence.register()      → DrawFactory.register_handlers() + widget session_status
  ├─ operators.register()     → 30 operadores
  ├─ handlers.register()      → 4 handlers persistentes (ver §5.1)
  ├─ ui.register()            → paneles y listas
  └─ icons.register()         → iconos personalizados
```

Propiedades RNA inyectadas (L46-56):

| Propiedad | Tipo | Papel |
| --- | --- | --- |
| `WindowManager.session` | `PointerProperty(SessionProps)` | Estado de sesión en runtime (rol, toggles, presencia) |
| **`ID.uuid`** | `StringProperty(default="", options={HIDDEN, SKIP_SAVE})` | Identidad de replicación de **todo** datablock. `SKIP_SAVE` ⇒ no persiste en el `.blend` |
| `WindowManager.online_users` | `CollectionProperty(SessionUser)` | Usuarios para la UI |
| `WindowManager.user_index` / `server_index` | `IntProperty` | Selección en listas |

Menús: `TOPBAR_MT_file_import.append(menu_func_import)` y `TOPBAR_MT_file_export.append(menu_func_export)` (L57-58).

`unregister()` (L61) deshace en orden inverso y borra las cinco propiedades. **No** llama a `live_sync.shutdown()` ni desregistra timers: el desmontaje del motor cuelga de `on_connection_end`, no del desregistro del addon.

**Consecuencia estructural de `ID.uuid` con `SKIP_SAVE`**: la identidad de replicación es efímera por diseño. Al reabrir un `.blend` ningún datablock conserva su UUID; la correlación Host↔Cliente tras una recarga depende de la ruta de emparejado por nombre (commit `e61ad2f`, «Let a viewer pair with its existing objects by name when it has no uuids»). Es la raíz de DEF-01/DEF-02 en el TDD (§2.2, D-39).

---

## 4. Ciclo de vida de sesión

### 4.1 Host — `wm.session_host` (`operators.py:373`)

```
execute()
 ├─ lee preferencias (username, host_port, contraseñas)
 ├─ users.clear(); deleyables.clear()
 ├─ setup_logging()                      → FileHandler en <cache>/multiuser_<ts>.log
 ├─ bl_types.get_data_translation_protocol()
 ├─ regenera supported_datablocks si faltan tipos
 ├─ Repository(rdp=protocolo, username=…)
 ├─ si init_method == 'EMPTY': utils.clean_scene()
 ├─ for scene in bpy.data.scenes: porcelain.add(repo, scene)
 ├─ porcelain.remote_add(repo,'origin','127.0.0.1',host_port,…)
 ├─ session.host(repository, remote='origin', cache_directory=…, …)
 ├─ context.window_manager.session.is_host = True      ← L451 (define el rol)
 └─ setup_timer()
```

`init_method` es un enum `{EMPTY, BLEND}` con **default `BLEND`** (`preferences.py:239`). Es decir: por defecto el Host publica sus escenas actuales; `EMPTY` limpia la escena local antes de hostear.

### 4.2 Cliente — `wm.session_join` (`operators.py:307`)

```
execute()
 ├─ lee preset activo (ip, port, contraseñas)
 ├─ users.clear(); deleyables.clear(); setup_logging()
 ├─ protocolo + Repository
 ├─ si NO use_admin_password: utils.clean_scene()      ← L346 (destructivo)
 ├─ porcelain.remote_add(repo,'origin',ip,port,…)
 ├─ session.connect(repository, timeout, contraseñas, …)
 └─ setup_timer()
```

`is_host` **no** se pone a `True` aquí; queda en `False` (default de `SessionProps`). El rol del Cliente es pasivo por construcción.

`utils.clean_scene()` (`utils.py:113`) borra por tipo todos los datablocks de `CLEARED_DATABLOCKS`, preservando `bpy.data.linestyles['LineStyle']` y `bpy.data.materials['Dots Stroke']`, y limpia el secuenciador. Es la operación que el TDD trata como «reemplazo de la escena activa del Cliente» y cuya jerarquía de colecciones no debe alterarse (D-40a/D-41).

### 4.3 Conexión establecida — `initialize_session()` (`operators.py:164`)

Callback registrado en la `Session`. Solo para el Cliente (`not runtime_settings.is_host`):

```
Paso 1 · construir nodos: recorre repository.index_sorted (orden topológico)
          node.instance = rdp.resolve(data) o rdp.construct(data); instance.uuid = uuid
Paso 2 · aplicar nodos:   for node in repository.heads: porcelain.apply(repo, node)
Paso 4 · registrar los deleyables (timers diferidos)
Paso 5 · utils.flush_history()
Paso 6 · bpy.app.handlers.depsgraph_update_post.append(on_scene_update)   ← L197
```

**`on_scene_update` no se registra en `handlers.register()`**: se añade aquí, al establecerse la sesión, y se retira en `on_connection_end` (L224-225). Es el único handler de publicación y es dinámico.

### 4.4 Fin de sesión — `on_connection_end()` (`operators.py:201`)

Decorado `@session.register('on_exit')`. Ejecuta:

```
 ├─ desregistra todos los deleyables (tolerando excepciones) y deleyables.clear()
 ├─ live_sync.shutdown()                        ← explícito: puede no haber timer
 ├─ shared_data.session.live_sync_nodes.clear()
 ├─ window_manager.session.is_host = False      ← el rol es por sesión
 ├─ stop_modal_executor = True
 ├─ retira on_scene_update de depsgraph_update_post
 ├─ presence_viewer.clear_widgets() + widget session_status
 ├─ retira los FileHandler del logger
 └─ si reason != "user": notifica al usuario con icono ERROR
```

`load_pre_handler` (`handlers.py:349`) fuerza `bpy.ops.wm.session_quit()` si se abre un archivo con sesión en `STATE_ACTIVE` o `STATE_SYNCING`. Abrir un `.blend` durante una sesión **cierra la sesión**; no hay reconexión automática.

---

## 5. Inventario de ejecución en runtime

### 5.1 Handlers de Blender

| Handler | Función | Dónde se registra | Persistente |
| --- | --- | --- | --- |
| `undo_post` | `resolve_deps_graph` (`handlers.py:337`) | `handlers.register()` L363 | sí |
| `redo_post` | `resolve_deps_graph` | L364 | sí |
| `load_pre` | `load_pre_handler` (L349) | L366 | sí |
| `frame_change_pre` | `update_client_frame` (L355) | L367 | sí |
| **`depsgraph_update_post`** | **`on_scene_update`** (L163) | **`operators.py:197`** (dinámico) | sí (`@persistent`) |

`resolve_deps_graph` llama a `sanitize_deps_graph(remove_nodes=True)`, que re-resuelve `node.instance` de todo el grafo y elimina nodos `UP` sin instancia. Nota de lectura: en `handlers.py:42-44` se asigna `node.instance` **antes** del test `if node is None`, de modo que ese test nunca puede ser cierto para un `node` real; el bucle no protege contra un `None` procedente del grafo. El TDD registra la auditoría de `sanitize_deps_graph` dentro de DD-02.

`update_client_frame` publica `frame_current` como **metadato de usuario** (`porcelain.update_user_metadata`), no como dato de escena. Es la vía por la que el frame del Host llega a los demás peers.

### 5.2 Timers

`timers.py` define **10 clases**. `setup_timer()` (`operators.py:272`) instancia y registra:

| Clase | Periodo | Registro | Papel |
| --- | --- | --- | --- |
| `SessionListenTimer` L120 | **0.001 s** | inmediato + deleyables | `session.listen()` — bombeo de la réplica |
| `LiveSyncTimer` L125 | **1/60 s** | deleyables | `live_sync.tick()` — todo el acceso a `bpy` del live sync |
| `ApplyTimer` L143 | `settings.depsgraph_update_rate` | deleyables | aplica nodos remotos `FETCHED` |
| `ClientUpdate` L330 | 0.1 s | deleyables | metadatos de presencia (vista, escena, modo, color) |
| `DynamicRightSelectTimer` L279 | 0.1 s | deleyables | publica selección **y fuerza `hide_select`** |
| `SessionStatusUpdate` L397 | 1 s | inmediato + deleyables | refresco del sidebar |
| `SessionUserSync` L405 | 1 s | inmediato + deleyables | alta/baja de widgets de usuario |
| `AnnotationUpdates` L234 | 1 s | **solo si `bpy.app.version < (5,0,0)`** | lock/commit/push del grease pencil de anotación |
| `SessionBackupTimer` L111 | parámetro | bajo demanda (`operators.py:963`) | `repository.dumps(filepath)` |
| `ContinuousActionPushTimer` L441 | 0.4 s | **nunca se instancia** | commit+push forzado de todos los Actions propios |

**Recuento activo**: 8 timers en Blender 5.x, 9 en 4.x, más el de backup si el usuario lo activa. `ContinuousActionPushTimer` es código latente: si alguien lo registrara, publicaría todos los Actions cada 0.4 s sin comprobación de rol ni de arrastre (TDD M-04).

**Detalle de versión relevante para el TDD**: la ruta de publicación por `AnnotationUpdates` —citada en DD-02 como una de las vías por las que un Cliente podría publicar— **solo existe en Blender 4.x**. En ninguna de las dos plataformas probadas (5.2.0 LTS y 5.2.2) se registra ese timer. La ruta sigue siendo válida como hallazgo para 4.5, que es la versión mínima declarada.

`Timer.main` (L83) envuelve `execute()` en `try/except`: ante cualquier excepción desregistra el timer y **desconecta la sesión** (`session.disconnect`). Por eso `LiveSyncEngine.tick` (L1511) tiene su propio `try/except` con log throttled a 1 s: evita que un fallo del live sync tumbe la sesión entera.

### 5.3 Handlers de dibujo

`presence.DrawFactory.register_handlers()` (`presence.py:546`) añade dos callbacks a `SpaceView3D`: `POST_VIEW` (frustums y selección, en espacio 3D) y `POST_PIXEL` (nombres, modo y estado, en espacio de pantalla). Los widgets se crean/destruyen desde `SessionUserSync`.

---

## 6. Flujo F1 — publicación de cambios confirmados (commit/push)

Es el flujo de la Funcionalidad 1 del SRS: el Host edita, el cambio confirmado se publica, el Cliente lo aplica.

```
HOST                                              │ CLIENTE
──────────────────────────────────────────────────┼──────────────────────────────────────
usuario confirma un cambio (keyframe, transform,  │
propiedad, modificador…)                          │
        │                                         │
        ▼                                         │
Blender evalúa el depsgraph                       │
        │                                         │
        ▼                                         │
handlers.on_scene_update(scene)      L163         │
        │                                         │
        ├─[1] GATE DE ARRASTRE            L170-174│
        │     dragging = live_sync.interactive_transform_active() is not None
        │     if dragging: return   ← no se publica NADA durante R/G/S
        │                                         │
        ├─[2] streaming = live_sync.is_streaming()│  L171
        │                                         │
        ├─[3] session.state == STATE_ACTIVE?      │  L178
        │                                         │
        ├─[4] clasifica updates                   │  L197-205
        │     uuid ∈ shared_data.applied_updates → distant_uuids (eco remoto, se consume)
        │     resto                              → local_uuids
        │     if distant_uuids and not local_uuids: return
        │                                         │
        ├─[5] host_peer = live_sync.is_host()     │  L242 (una vez por lote)
        │                                         │
        └─[6] for update in reversed(updates):    │  L245
              │                                   │
              ├─ uuid presente:                   │
              │   ├─ node = graph.get(uuid)       │
              │   ├─ can_publish(node, username, check_common, host_peer)   L127
              │   │      · node None → False      │
              │   │      · not host_peer → False  ← EL CLIENTE NUNCA PUBLICA
              │   │      · owner == username o check_common → True
              │   │      · owner == RP_COMMON → True
              │   │                               │
              │   ├─ is_live = live_sync_nodes.get(uuid, False)   L261
              │   │                               │
              │   ├─[7] FILTRO POR TIPO SI streaming   L268-290
              │   │      Armature u Object → continue (no commitear)
              │   │      no-Action y is_live y pose_stream_active() → continue
              │   │                               │
              │   ├─[8] if is_live and pose_stream_active(): continue   L292
              │   │                               │
              │   └─[9] if is_live or node.state == UP:   L297
              │          porcelain.commit(repo, uuid)     L300
              │          porcelain.push(repo,'origin',uuid) L307
              │          if is_live: push_animation_dependencies(node)  L309-310
              │                 └─ recorre rbfs_from(uuid), filtra type_id=='Action',
              │                    comprueba owner, commit + push (force si "stranded")
              │                                   │
              └─ uuid ausente y es Scene:          │  L319-323
                    porcelain.add + commit + push  ← SIN can_publish (ver §12.3)
        │                                         │
        ├─[10] si cambiaron Scene/Collection: purge_orphan_nodes()   L330-331
        └─[11] update_external_dependencies()      │  L333  ← SIN guard de rol (§12.3)
                                                  │
        ▼                                         │
replication: do_commit → delta (deepdiff) → Commit│
        │                                         │
        ▼                                         │
net (TCP puerto base) ────────────────────────────► SessionListenTimer (0.001 s)
                                                  │      └─ session.listen()
                                                  │           └─ node.state = FETCHED
                                                  │                │
                                                  │                ▼
                                                  │ ApplyTimer.execute()      L174
                                                  │   ├─ node.state == FETCHED?
                                                  │   ├─ _applied_data[uuid] is node.data → node.state = UP; continue
                                                  │   ├─ applied_updates.append(uuid)   ← marca de eco
                                                  │   ├─ porcelain.apply(repo, uuid)
                                                  │   │     └─ rdp.load → bl_types.BlXxx.load(data, datablock)
                                                  │   ├─ fallo → applied_updates.remove(uuid) + log exc_info
                                                  │   ├─ éxito → _applied_data[uuid] = node.data
                                                  │   ├─ bl_reload_parent → _force_apply(padres)
                                                  │   ├─ bl_reload_child  → _force_apply(dependencias)
                                                  │   └─ si se recargó un Action:
                                                  │        live_sync.invalidate_overlays(...)   L230
                                                  ▼
                                             bpy.data del Cliente actualizado
```

### 6.1 Puntos de decisión que conviene retener

| Punto | Efecto | Referencia TDD |
| --- | --- | --- |
| Gate de arrastre `[1]` | Durante R/G/S no se publica nada por la réplica; el pose va por el canal propio | §4.4, DD-01 |
| `can_publish` exige `host_peer` | El Cliente no publica por esta ruta | INV-1, INV-2 |
| Filtro por tipo `[7]` | Con stream activo se bloquean Armature/Object y se permiten Action | V-01 |
| `is_live or node.state == UP` `[9]` | Un nodo armado publica siempre; uno no armado solo si está en `UP` | F1 |
| `push_animation_dependencies` solo si `is_live` | Un Action en `UP` detrás de un nodo **no armado** no se publica | **KI-08** |
| `_applied_data` por identidad | Evita el bucle de recarga que congelaba el hueso | DD-14 |
| `applied_updates` | Filtro de eco: lo que aplicamos no se vuelve a publicar | §4.4 |

### 6.2 El toggle global y los toggles por datablock

- `SessionProps.global_live_sync` (default `False`) convierte los botones de commit en toggles. Su callback `on_global_live_sync_update` (`preferences.py:600`) **vacía `live_sync_nodes` al apagarse**.
- `wm.session_toggle_live_sync` (`operators.py:822`): si el nodo estaba armado lo desarma; si no, hace `commit` + `push(force=True)` y **solo arma si ese push tuvo éxito**.
- `ui.draw_commit_control` (`ui.py:536`) es quien dibuja el botón como toggle o como botón normal según el flag global.
- **Ninguno de los dos operadores (`SessionToggleLiveSync`, `SessionCommit`) pasa por `can_publish`**: llaman a `porcelain` directamente. Es la vía M-05 del TDD (§12.3).

---

## 7. Flujo F2 — previsualización de poses en vivo (canal propio)

Canal independiente de la réplica: **TCP en `puerto_base + 1`** (`live_sync.PORT_OFFSET = 1`). No pasa por `replication`, no hace commit ni push, y no escribe en el servidor.

```
HOST (broadcaster)                                │ CLIENTE (receiver)
──────────────────────────────────────────────────┼──────────────────────────────────────
LiveSyncTimer (1/60 s) → live_sync.tick()         │ LiveSyncTimer (1/60 s) → live_sync.tick()
        │                                         │
        ▼                                         ▼
LiveSyncEngine.tick L1511 (try/except propio)     │ LiveSyncEngine.tick
        └─ _tick L1528                            │        └─ _tick
             ├─ _sync_transport L1467             │             ├─ _sync_transport
             │    endpoint = (is_host, addr, port+1)             │    crea LiveSyncReceiver
             │    crea LiveSyncBroadcaster(port)  │             │
             ├─ settings.pose_live_sync?          │             ├─ _drain_inbox L1546
             │    no → streamer.reset()           │             │    hasta 256 mensajes/tick
             └─ streamer.tick(broadcaster) L492   │             │    coalesce: último update por hueso
                  │                               │             │    start/end conservan orden
                  ├─ _stream_wanted L537          │             └─ applier.apply(message) L1025
                  │    armadura activa en POSE    │                  ├─ start → _on_start L1041
                  │    + hueso(s) seleccionado(s) │                  ├─ update → _on_update L1097
                  │                               │                  └─ end   → _on_end L1133
                  ├─ IDLE → _begin L579           │
                  │    emite "start" por hueso    │                  _write_pose L1225
                  │    (sin canales de pose)      │                   ├─ _suppress_depsgraph L1422
                  │                               │                   │    (marca applied_updates)
                  ├─ no-IDLE → _update_selection L635                 ├─ _get_action L1017
                  │    detecta cambio de selección│                   ├─ _fcurve_container L910
                  │    → start/end por hueso      │                   │    5.x: action_slot; si None
                  │                               │                   │    y hay slots → slots[0]
                  ├─ _update L717                 │                   │    sin slot → None
                  │    force si entró un cliente  │                   ├─ None → _set_bone_transform
                  │    heartbeat cada 0.1 s       │                   │    (directo, reversible,
                  │    envía matrix_basis +       │                   │     sin keyframe temporal)
                  │    location/rotation/scale    │                   └─ con curvas: 3 grupos
                  │    + rotation_mode + frame    │                        location / rot_path / scale
                  │                               │                        ├─ find(data_path,index)
                  └─ sin stream y INTERACTING     │                        ├─ None → _new_fcurve
                       → _finish L789             │                        │   + created_curves.append
                         emite "end" por hueso    │                        ├─ _backup L1300
                         is_cancelled = matrix_basis                       └─ _set_keyframe L1282
                         igual al snapshot        │                             punto existente → co.y
                         reset()                  │                             nuevo → insert(FAST)
                                                  │                             fcurve.update() en ambos
        │                                         │
        ▼                                         │
LiveSyncBroadcaster.broadcast L280                │
  hilo _service_loop L284: accept + send          │  hilo _read_loop L367: recv → FrameDecoder
  framing: 4 bytes !I + JSON, máx 1 MiB           │  → inbox (queue.Queue)
  SOCKET_TIMEOUT 1.0 s por cliente                │  RECONNECT_INTERVAL 1.0 s
─────────────────────── TCP puerto+1 ─────────────►
```

### 7.1 Máquina de estados del streamer (Host)

Tres estados (`live_sync.py:68-70`): `IDLE`, `INTERACTING`, `RESOLVING`.

- `_stream_wanted()` es **selección**, no arrastre: armadura activa en modo POSE con `selected_pose_bones` o `active_pose_bone`. Esto es lo que permite que el overlay siga al hueso seleccionado y al `frame_current` del Host, incluido un scrub de la timeline (enmienda E-11 del TDD).
- `transform_active` (L531-535) es una condición **más estrecha**: `state == INTERACTING` **y** hay operador de transform **y** `not _motion_stalled()`. Es la señal que consume el gate de `on_scene_update`.
- `_motion_stalled()` (L544) existe porque `wm.operators` es un historial acumulativo: una entrada puede sobrevivir al arrastre. `TRANSFORM_IDLE_TIMEOUT = 1.0` s sin movimiento real delata al residuo.
- `TRANSFORM_OPERATORS` (L77) lista las tres formas del identificador (`transform.rotate`, `TRANSFORM_OT_rotate`, nombre de clase) e incluye `TRANSFORM_OT_trackball`, porque la tecla R puede ejecutar trackball según el keymap.

### 7.2 Máquina de estados del applier (Cliente)

`ClientPoseApplier` mantiene un `_BoneEdit` por clave `(armature_uuid, bone_name)`:

| Campo | Contenido |
| --- | --- |
| `backups` | `(data_path, array_index) → valores planos` (sin wrappers RNA) |
| `created_curves` | `(data_path, array_index)` de las curvas que el overlay **tuvo que inventar** |
| `direct_matrix` | `matrix_basis` original cuando se conduce el hueso directamente |
| `mode_logged` | el diagnóstico de modo de rotación se emite una vez por overlay |

Dos formas de deshacer, **no intercambiables**:

- `cleanup()` L1388 → **restaura** los respaldos. Es la salida normal (fin de stream, toggle apagado).
- `invalidate_overlays()` L1395 → **descarta sin restaurar**, porque una recarga del Action ya sustituyó los puntos y restaurar escribiría valores stale sobre los datos recién aplicados. Limpia `_edits`, `_armature_cache`, `_ended` y vuelve a `IDLE`.

`_revive_overlay()` L1064 permite reconstruir un overlay tras una invalidación cuando el Host reenvía la pose (heartbeat de 0.1 s).

### 7.3 Contrato de mensajes (verificado)

Campos **planos**, sin objeto `channels` anidado:

```json
{"channel":"live_sync","action":"start","armature_uuid":"…","bone_name":"…","frame":573}
{"channel":"live_sync","action":"update","armature_uuid":"…","bone_name":"…","frame":573,
 "matrix_basis":[[…]],"location":[x,y,z],"rotation_mode":"QUATERNION","rotation":[…],"scale":[x,y,z]}
{"channel":"live_sync","action":"end","armature_uuid":"…","bone_name":"…","frame":573,"is_cancelled":false}
```

`start` **no** transporta canales de pose: la primera pose llega en un `update` forzado. `end` sí transporta `frame`. `matrix_basis` se conserva por compatibilidad con Host anteriores. El canal de rotación depende de `rotation_mode` (`_rotation_data_path` L831, `_rotation_values_for_mode` L883).

---

## 8. Modelo de hilos y de procesos

```
┌─────────────────────────── PROCESO BLENDER (Host o Cliente) ───────────────────────────┐
│                                                                                        │
│  HILO PRINCIPAL — único que toca bpy                                                   │
│    · handlers (depsgraph, undo/redo, load_pre, frame_change)                           │
│    · todos los timers de bpy.app.timers                                                │
│    · LiveSyncTimer → engine.tick → streamer.tick (lee bpy) / applier.apply (escribe bpy)│
│    · SessionListenTimer → session.listen() → porcelain.apply → bl_types.load           │
│    · operadores y paneles                                                              │
│                                                                                        │
│  HILOS DEL LIVE SYNC — solo sockets, nunca bpy                                         │
│    · LiveSyncBroadcaster._service_loop  (accept + send, timeout 1 s)                    │
│    · LiveSyncReceiver._read_loop        (recv + FrameDecoder → inbox)                   │
│         frontera: queue.Queue  ── se drena en el hilo principal (_drain_inbox)          │
│                                                                                        │
└────────────────────────────────────────────────────────────────────────────────────────┘
                    │ TCP puerto base (réplica)              │ TCP puerto base+1 (poses)
                    ▼                                        ▼
┌──────────────── SUBPROCESO SERVIDOR (solo en el Host) ─────────────────┐
│  replication/server.py                                                │
│    ServerNetService  · accepts, login, snapshot, kick, run/stop        │
│    ServerData        · difusión de commits y metadatos                 │
│  replication/ttl.py  · ServerTTL / heartbeat (subproceso aparte)       │
│  lanzados con SERVER_SCRIPT_PATH / TTL_SCRIPT_PATH (constants.py:65-66)│
│  y bpy.app.python_args                                                │
└───────────────────────────────────────────────────────────────────────┘
```

**Regla de oro verificada**: ningún hilo del live sync accede a `bpy`. El docstring de `LiveSyncTimer` (`timers.py:126`) lo declara y el código lo respeta: el broadcaster y el receiver solo manipulan sockets y colas; la lectura de poses (`streamer.tick`) y la escritura de keyframes (`applier.apply`) ocurren en el tick del hilo principal.

**Framing**: `_LEN = struct.Struct("!I")` (prefijo de longitud de 4 bytes, big-endian) + carga JSON, con `MAX_MESSAGE_SIZE = 1 MiB`. `FrameDecoder` (L196) reensambla fragmentos.

**Presupuesto por tick**: `MAX_DRAIN_PER_TICK = 256` mensajes, con coalescencia (solo el último `update` por hueso; `start`/`end` preservan su orden relativo). Es lo que acota el trabajo del hilo principal cuando el Host va a 60 Hz.

---

## 9. Máquinas de estado y constantes

### 9.1 Estados de nodo (`replication/constants.py:24-30`)

```
ADDED(0) ──commit──► COMMITED(1) ──push──► PUSHED(2) ──red──► FETCHED(3) ──apply──► UP(4)
                                                                    │
                                                        MODIFIED(5) · ERROR(6)
```

El bucle de publicación de `on_scene_update` solo entra si `is_live or node.state == UP`. `porcelain.commit` acepta `ADDED`/`UP`; `porcelain.push` acepta `COMMITED` salvo `force`. De ahí la lógica de «stranded» en `push_animation_dependencies` (`handlers.py:101-118`): si el Action quedó en otro estado, se fuerza para volver a `UP`, y se registra el estado que bloqueaba.

### 9.2 Estados de sesión (`constants.py:34-44`)

`STATE_INITIAL(0)`, `STATE_SYNCING(1)`, `STATE_ACTIVE(2)`, `STATE_ERROR(3)`, `STATE_CONFIG(4)`, `STATE_AUTH(5)`, `STATE_WAITING(6)`, `STATE_SRV_SYNC(7)`, `STATE_QUITTING(8)`, `CONNECTING(9)`, `STATE_LOBBY(10)`, `STATE_DATA_PENDING(11)`.

Casi toda la lógica del addon está gateada por `session.state == STATE_ACTIVE`. `shared_data.SessionData.state` devuelve `STATE_INITIAL` si no hay `remote`, y si no `remote.connection_status`.

### 9.3 Constantes del live sync (`live_sync.py:54-111`)

| Constante | Valor | Papel |
| --- | --- | --- |
| `CHANNEL` | `"live_sync"` | etiqueta de canal |
| `PORT_OFFSET` | `1` | puerto de poses = puerto de réplica + 1 |
| `MAX_MESSAGE_SIZE` | 1 MiB | límite de trama |
| `UPDATE_INTERVAL` | 1/60 s | tasa máxima de emisión |
| `TIMER_INTERVAL` | 1/60 s | tick del hilo principal |
| `SOCKET_TIMEOUT` | 1.0 s | timeout de envío por cliente |
| `RECONNECT_INTERVAL` | 1.0 s | backoff de reconexión del Cliente |
| `MAX_DRAIN_PER_TICK` | 256 | mensajes aplicados por tick |
| `TRANSFORM_IDLE_TIMEOUT` | 1.0 s | umbral de arrastre residuo |
| `HEARTBEAT_INTERVAL` | 0.1 s | reenvío con stream abierto y sin cambios |
| `_MATRIX_EPSILON` | 1e-4 | comparación de matrices |
| `_VALUE_EPSILON` | 1e-5 | **declarada y no usada** (TDD P-04/§8) |

### 9.4 Propiedades de sesión relevantes (`preferences.py:606`)

| Propiedad | Default | Efecto |
| --- | --- | --- |
| `global_live_sync` | `False` | botones de commit → toggles armados; al apagarse vacía `live_sync_nodes` |
| `pose_live_sync` | **`True`** | habilita el stream de poses (F2) |
| `is_host` | `False` | rol; lo pone a `True` `SessionHostOperator` y lo resetea `on_connection_end` |
| `enable_presence` | `True` | overlay de usuarios |
| `session_mode` | `CONNECT` | modo del panel |
| `init_method` (prefs) | `BLEND` | `EMPTY` limpia la escena al hostear |
| `cache_directory` (prefs) | `bpy.utils.extension_path_user(__package__, path='cache', create=True)` | raíz de cache y de logs |

---

## 10. Capa de serialización — cómo se decide qué viaja

Esta es la capa que determina **qué propiedades del Host llegan al Cliente**. Es también donde se localiza, con evidencia directa, el bug de visibilidad que el mantenedor confirmó.

### 10.1 Mecanismo

`bl_types/dump_anything.py` provee `Dumper` (L367) y `Loader` (L554) genéricos. Cada implementación fija su política con:

- `dumper.include_filter = [...]` → **lista blanca**: solo esas propiedades se serializan.
- `dumper.exclude_filter = [...]` → lista negra.
- `dumper.depth` → profundidad de recorrido.

`Loader` aplica el filtro inverso al escribir. Si una propiedad **no está en la lista blanca del dump, nunca sale del Host**: el Cliente conserva su valor local, que tras `clean_scene()` y `construct()` es el default de Blender.

### 10.2 Filtros verificados en el código actual

| Capa | Implementación | Filtro real | ¿Lleva visibilidad/restricción? |
| --- | --- | --- | --- |
| Objeto | `BlObject.dump` (`bl_object.py:794`) | `include_filter` con `name`, `rotation_mode`, `data`, `library`, empties, `color`, `instance_*`, `lock_*`, **`hide_render`** (L823), `display_*`, `show_*`… | **Solo `hide_render`.** `hide_viewport` y `hide_select` **no aparecen** en el filtro |
| Colección | `BlCollection.dump` (`bl_collection.py:117`) | `include_filter = ["name", "instance_offset"]` + `objects` + `children` | **Ninguna.** No viaja `hide_viewport`, `hide_render`, `hide_select` ni la familia `RESTRICT_*` |
| View layer | `bl_scene.py` | exclusiones condicionales de `eevee`/`cycles`/`view_settings`/`render`/`camera` (L621-633) | **No hay serialización de `ViewLayerCollection.exclude`** |
| DATA de armadura | `BlArmature.dump` (`bl_armature.py:163`) | `include_filter = ['bones','tail_local','head_local','tail_radius','head_radius','use_connect','parent','name','layers']`, `depth=4`, más `roll` por hueso, `user`/`user_name`/`user_collection`/`user_scene` y `animation_data` | **No.** Ni `Bone.hide` ni visibilidad de bone collections. `layers` es el mecanismo **legado de 3.x**, no la visibilidad de 4.x/5.x |
| Pose | `BlObject.load_pose` (`bl_object.py:218`) y el dump de pose | canales de transformación de `pose.bones` | La pose no es el lugar donde vive la visibilidad de huesos |

### 10.3 Lectura del hallazgo

El síntoma «objetos y huesos ocultos en el Host se muestran en el Cliente» tiene una causa **estructural y verificable**, no un fallo de transmisión: **esas propiedades nunca se serializan**. No hay mensaje que las transporte, así que no hay nada que restaurar en el Cliente.

A esto se suma un segundo mecanismo, independiente, que **sí escribe activamente** el flag equivocado:

```python
# timers.py:313-318 — DynamicRightSelectTimer.execute(), cada 0.1 s
for obj in bpy.data.objects:
    object_uuid = getattr(obj, 'uuid', None)
    if object_uuid:
        is_selectable = not session.repository.is_node_readonly(object_uuid)
        if obj.hide_select != is_selectable:
            obj.hide_select = is_selectable
```

Es decir: aunque `hide_select` se serializara, este timer lo sobrescribiría a los 0.1 s con un valor derivado de **permisos**, no del estado del Host. Y su premisa («solo lectura ⇒ no seleccionable») choca con el invariant INV-3 del TDD: el Cliente **sí** puede seleccionar armaduras y huesos, incluso los que el Host edita, para ver los keyframes generándose en vivo.

**Correspondencia con el TDD**: DD-03 (§6.4.2, §9.4, §10.9) prescribe serializar y restaurar las cuatro capas y reconciliar el timer. Este mapa aporta la evidencia de línea que faltaba: los filtros concretos que hay que ampliar y el bucle concreto que hay que reconciliar.

### 10.4 Reconstrucción de jerarquía en `BlArmature.load`

`bl_armature.py:82` no solo carga huesos: **reconstruye el objeto usuario y su colección** si no existen.

```
parent_object = utils.find_from_attr('uuid', data['user'], bpy.data.objects)
si None → bpy.data.objects.new(data['user_name'], datablock); parent_object.uuid = data['user']
colección destino = data['user_collection'][0]  (o la master de data['user_scene'][0])
si la colección no existe → bpy.data.collections.new(...)
link del objeto a la colección y de la colección a la master
```

Hay un `# TODO: recursive parent collection loading` explícito: **la anidación profunda de colecciones no se reconstruye**, solo el primer nivel. Es la raíz estructural de las colecciones `.001` y de la alteración de jerarquía del Caso 3A (TDD §6.4, D-40a/D-41).

---

## 11. Mapa de guardas e invariantes

Dónde se hace cumplir cada regla, con la línea exacta. Sirve para saber qué tocar y qué no al implementar R1.

| Regla | Dónde se aplica | Línea | Estado |
| --- | --- | --- | --- |
| No publicar durante un arrastre interactivo | `on_scene_update` | `handlers.py:170-174` | activa |
| El Cliente no publica (ruta depsgraph) | `can_publish`, rama `not host_peer` | `handlers.py:155-156` | activa |
| Propiedad del datablock | `can_publish` + `Repository.assert_modification_rights` | `handlers.py:157-159`, `repository.py:269` | activa |
| No republicar lo que aplicamos (eco) | `applied_updates` | `handlers.py:201-203`, `timers.py:191`, `live_sync.py:1422` | activa |
| No recargar datos idénticos | `_applied_data` por identidad de objeto | `timers.py:168, 180, 211` | activa |
| No restaurar un overlay sobre datos recién aplicados | `invalidate_overlays` | `timers.py:230`, `live_sync.py:1395` | activa |
| Un fallo del live sync no tumba la sesión | `try/except` propio en `engine.tick` | `live_sync.py:1511-1526` | activa |
| No tumbar la sesión por un timer | `Timer.main` desconecta ante excepción | `timers.py:83-93` | activa (efecto colateral) |
| Overlay reversible | `_backup` / `_restore` / `cleanup` | `live_sync.py:1300/1325/1388` | activa |
| Keyframe temporal único por canal | `_find_point` + reuso del punto | `live_sync.py:897, 1282` | activa |
| Inserción barata a 60 Hz | `insert(..., options={"FAST"})` + `fcurve.update()` | `live_sync.py:1296-1297` | activa (ver P-04) |
| No borrar keyframes ante un payload vacío | guarda `incoming_curves == 0` | `bl_action.py:408-415` | activa |
| Reuso de slots (no desmontar y rebuild) | emparejado por `(target_id_type, name_display)` | `bl_action.py:434-442` | activa |
| Aviso de pérdida de keyframes | `keys_before` / `keys_after` | `bl_action.py:421, 513-518` | activa |
| Selección del Cliente no bloqueada por permisos | — | — | **ausente** (INV-3, ver §10.3) |
| El Cliente no publica por los botones de UI | — | `operators.py:812-814, 845-847` | **ausente** (M-05) |
| El Cliente no publica dependencias externas | — | `handlers.py:333` | **ausente** (DEF-03) |
| El Cliente no publica una Scene sin UUID | — | `handlers.py:319-323` | **ausente** (DD-02) |

---

## 12. Huecos verificables en el código actual

Cada entrada se comprobó leyendo el fuente de `f00d655`. La decisión que lo resuelve está en el TDD; aquí se registra el hecho.

### 12.1 Visibilidad y restricción no se serializan

Ver §10.2 y §10.3. Cuatro capas afectadas, tres mecanismos distintos (filtro de objeto incompleto, filtro de colección mínimo, filtro de armadura sin visibilidad, ausencia de view layer) más el timer que sobrescribe `hide_select`. **TDD DD-03.**

### 12.2 Poda de curvas sin acotar por procedencia

`bl_action.py:476-483`, rama de Blender 5.x:

```python
                dumped_keys = {
                    (fc["data_path"], fc["dumped_array_index"])
                    for fc in slot["fcurves"]
                }
                for stale_curve in list(channelbag.fcurves):
                    if (stale_curve.data_path,
                            stale_curve.array_index) not in dumped_keys:
                        channelbag.fcurves.remove(stale_curve)
```

La poda es **incondicional**: no consulta si la curva la inventó el overlay, ni si hay un overlay vivo sobre ese Action. El comentario del propio código explica la intención (eliminar la curva que el overlay tuvo que inventar cuando el Host solo keyeó rotación), y describe el síntoma que produce: `invalidate_overlays` descarta la contabilidad sin restaurar y el keyframe temporal queda huérfano, «lo que se lee exactamente como un keyframe que el viewer había confirmado».

Del otro lado, `_BoneEdit.created_curves` (`live_sync.py:957`) **sí** registra la procedencia, pero `invalidate_overlays` hace `self._edits.clear()` (L1414) y ese registro se pierde. Es la tensión **X-01** del TDD, y aquí está su prueba en el fuente: la información necesaria existe, pero se destruye antes de poder usarse. **TDD X-01, §4.8, §10.8.**

### 12.3 Rutas de publicación sin `can_publish`

| Ruta | Línea | Qué hace |
| --- | --- | --- |
| `update_external_dependencies()` | `handlers.py:57-66`, llamada en `333` | Recorre nodos `WindowsPath`/`PosixPath`/`Image` y hace `commit` + `push`. Se llama **al final de `on_scene_update`, fuera de todo guard**; solo comprueba `node.owner`, no el rol. Es la causa exacta de DEF-03 |
| Scene sin UUID | `handlers.py:319-323` | `porcelain.add` + `commit` + `push` sin pasar por `can_publish` |
| `SessionCommit` | `operators.py:812-814` | `commit` + `push(force=True)` directos |
| `SessionToggleLiveSync` | `operators.py:845-847` | `commit` + `push(force=True)` directos |
| `AnnotationUpdates` | `timers.py:265-267` | `commit` + `push` del grease pencil; **solo se registra en Blender < 5.0.0** |

**TDD DD-02, INV-1.**

### 12.4 Duplicación de módulo `net`

Coexisten `replication/net.py` (678 L, 23 502 B) y `replication/net/__init__.py` (658 L, 23 192 B). Los cuatro importadores (`porcelain.py:5`, `repository.py:29`, `server.py:71`, `ttl.py:32`) hacen `from . import net` / `from replication import net`, que resuelve al **paquete**. `net.py` es código muerto que solo añade confusión y peso. **TDD M-01, D-26.**

### 12.5 Desfase de versión de la biblioteca

`replication/__init__.py:18` declara `__version__ = "0.10.2"`; el wheel distribuido se llama `replication-0.10.3-py3-none-any.whl`. **TDD M-03, D-26.**

### 12.6 Acceso literal a `WinMan`

`live_sync.is_host()` (L121) y `DynamicRightSelectTimer` (`timers.py:296`) acceden a `bpy.data.window_managers['WinMan']` por nombre literal, y también `operators.py:320` y `:386`; en total **cinco** sitios, no dos. Otros operadores sí usan `bpy.context.window_manager`. Si el WindowManager se renombra, la lectura del rol falla y `is_host()` devuelve `False` (captura `KeyError`), lo que **silencia el stream del Host**. **TDD M-06, D-13.**

### 12.7 Fallback a `slots[0]`

`_fcurve_container` (`live_sync.py:929-930`): si `animation_data.action_slot` es `None` y el Action tiene slots, usa `action.slots[0]`. Puede escribir el overlay en un slot no gobernante, sin efecto visible. Hueco defensivo leído en código, **no medido en práctica**. **TDD KI-09, DD-35** (sin cambio en R1).

### 12.8 Identidad efímera

`ID.uuid` con `SKIP_SAVE` (`__init__.py:49-51`) ⇒ ningún UUID sobrevive a guardar/reabrir. La correlación tras recarga depende del emparejado por nombre. **TDD DEF-01/DEF-02, D-39.**

### 12.9 Otros hechos de higiene

- `ContinuousActionPushTimer` (`timers.py:441`) definido y nunca registrado; `_last_hashes` sin usar; `node.data.get()` fuera del `try`. **TDD M-04.**
- `_VALUE_EPSILON` declarada y no usada. **TDD P-04.**
- `sanitize_deps_graph` asigna `node.instance` antes del test `node is None` (`handlers.py:42-44`). **TDD DD-02** (auditoría).
- `README.MD` y `SRS.md` coexisten en el repo (§0.2). **TDD D-45.**
- Reportes de sesión (~600 KB en cuatro `.txt`) en la raíz, excluidos de la release por `*.txt`. **TDD D-22, M-09.**

---

## 13. Dependencias y empaquetado

### 13.1 Vendorizado

| Paquete | Ficheros | Líneas | Uso |
| --- | --- | --- | --- |
| `deepdiff` | 15 | 7 741 | diff y delta de diccionarios (`DeepDiff`, `Delta`); base del commit incremental |
| `orderly_set` | 2 | 1 210 | conjunto ordenado; preservación del orden de aplicación |
| `replication` | 13 | 3 265 | motor de replicación (biblioteca propia, upstream Multi-User) |

Los tres se distribuyen **como wheel** en `wheels/` y además están **como fuente en el repo**. El manifiesto excluye los directorios fuente del build (`replication/`, `deepdiff/`, `orderly_set/`), de modo que la release usa los wheels.

### 13.2 Manifiesto actual (`f00d655`)

```toml
schema_version = "1.0.0"
id = "true_level_playblast"
name = "True Level: Playblast"
version = "1.0.0"
tagline = "Zero-render live playblast. Animate while it plays."
maintainer = "Soilent"
blender_version_min = "4.5.0"
license = ["SPDX:GPL-3.0-or-later"]
type = "add-on"
platforms = ["windows-x64", "macos-x64", "macos-arm64", "linux-x64"]
wheels = [orderly_set 5.2.3, deepdiff 8.1.1, replication 0.10.3]
[permissions] network = "Need to sync scene data to server"
[build] paths_exclude_pattern = ["__pycache__/", ".*", "*.zip", "cache/", "venv/",
        "tests/", "replication/", "deepdiff/", "orderly_set/", "*.md", "*.MD", "*.txt"]
```

`website` está omitido intencionadamente (decisión diferida por el mantenedor). `LICENSE` presente: GPL-3.0 completo + aviso propio + atribución upstream.

**Nota sobre `blender_version_min`**: el código tiene ramas explícitas por versión en al menos cuatro puntos —`bl_types/__init__.py:48` (grease pencil), `live_sync.py:920/940` (channelbags y keyword de grupo), `bl_action.py:309/444` (slots), `operators.py:292` (AnnotationUpdates)—. Las plataformas probadas son 5.2.0 LTS (actual) y 5.2.2; el mínimo declarado es 4.5.0.

### 13.3 Arnés

`tests/test_live_sync.py` (1 627 L) se ejecuta dentro de Blender con `--background --python`. Excluido del build. Estado declarado en el TDD: «52/52 en Blender 4.5 y 5.1», **afirmación heredada del upstream y sin verificar**. Medido en `r1-base`: 22 funciones `test_`, 123 llamadas a `check()`, 0 `assert`; el arnés cuenta comprobaciones, no funciones, y el denominador real exige ejecutarlo. Ni 4.5 ni 5.1 son las plataformas del mantenedor.

---

## 14. Cómo reproducir este análisis

```bash
git clone --depth 1 https://github.com/Devangel-gonzalez/blender-sync.git
cd blender-sync
git rev-parse HEAD                       # f00d65591d64fc197f3a46c9dedf0dcfddce5a43
git fetch --deepen 40
git diff --stat 00b90a2 HEAD             # solo LICENSE, SRS.md, blender_manifest.toml

# inventario
find . -name "*.py" -not -path "./.git/*" | xargs wc -l | sort -rn

# estructura de un módulo (clases, métodos, líneas)
python3 -c "import ast,sys;t=ast.parse(open(sys.argv[1]).read());\
[print(type(n).__name__, getattr(n,'name',''), n.lineno) for n in ast.walk(t)]" live_sync.py

# puntos críticos citados en este mapa
sed -n '170,174p;297,310p;319,323p;333p' handlers.py
sed -n '313,318p' timers.py
sed -n '794,830p' bl_types/bl_object.py
sed -n '117,124p' bl_types/bl_collection.py
sed -n '163,178p' bl_types/bl_armature.py
sed -n '476,483p' bl_types/bl_action.py
sed -n '910,935p;1395,1420p' live_sync.py
```

---

## 15. Índice de símbolos de referencia rápida

| Símbolo | Archivo:línea | Para qué se consulta |
| --- | --- | --- |
| `register` | `__init__.py:31` | arranque y propiedades RNA |
| `initialize_session` | `operators.py:164` | construcción/aplicación inicial del Cliente |
| `on_connection_end` | `operators.py:201` | desmontaje de sesión |
| `setup_timer` | `operators.py:272` | qué timers se registran |
| `SessionHostOperator.execute` | `operators.py:382` | rol Host, `init_method` |
| `SessionJoinOperator.execute` | `operators.py:316` | `clean_scene` del Cliente |
| `SessionToggleLiveSync.execute` | `operators.py:835` | armado por datablock |
| `on_scene_update` | `handlers.py:163` | toda la política de publicación |
| `can_publish` | `handlers.py:127` | regla Host-only |
| `push_animation_dependencies` | `handlers.py:69` | publicación de Actions tras un nodo armado |
| `update_external_dependencies` | `handlers.py:57` | ruta sin guard (DEF-03) |
| `sanitize_deps_graph` | `handlers.py:35` | limpieza del grafo tras undo/redo |
| `ApplyTimer.execute` | `timers.py:174` | aplicación de datos remotos |
| `ApplyTimer._force_apply` | `timers.py:153` | guard de identidad para padres/dependencias |
| `DynamicRightSelectTimer.execute` | `timers.py:285` | selección publicada + `hide_select` forzado |
| `is_action_node` | `timers.py:48` | disparo de `invalidate_overlays` |
| `LiveSyncEngine._sync_transport` | `live_sync.py:1467` | elección de rol y transporte |
| `LiveSyncEngine._drain_inbox` | `live_sync.py:1546` | coalescencia y presupuesto por tick |
| `HostPoseStreamer.tick` | `live_sync.py:492` | decisión de emitir |
| `HostPoseStreamer._stream_wanted` | `live_sync.py:537` | stream por selección |
| `HostPoseStreamer._motion_stalled` | `live_sync.py:544` | arrastre real vs residuo |
| `HostPoseStreamer._finish` | `live_sync.py:789` | `end` + `is_cancelled` |
| `ClientPoseApplier._write_pose` | `live_sync.py:1225` | invención de curvas y keyframe temporal |
| `ClientPoseApplier._set_keyframe` | `live_sync.py:1282` | FAST + reuso de punto |
| `ClientPoseApplier.invalidate_overlays` | `live_sync.py:1395` | descarte sin restauración |
| `_fcurve_container` | `live_sync.py:910` | slot gobernante / `slots[0]` |
| `_BoneEdit` | `live_sync.py:947` | contabilidad del overlay |
| `BlAction.load` | `bl_types/bl_action.py:396` | reuso de slots y poda |
| `BlObject.dump` | `bl_types/bl_object.py:794` | filtro de propiedades de objeto |
| `BlArmature.dump` | `bl_types/bl_armature.py:163` | filtro de la DATA de armadura |
| `BlArmature.load` | `bl_types/bl_armature.py:82` | reconstrucción de objeto y colección |
| `BlCollection.dump` | `bl_types/bl_collection.py:117` | filtro mínimo de colección |
| `Session` | `replication/interface.py:63` | máquina de estados de conexión |
| `Repository.do_commit` | `replication/repository.py:251` | commit y delta |
| `DataTranslationProtocol` | `replication/protocol.py:117` | despacho por tipo |
| `Dumper` / `Loader` | `bl_types/dump_anything.py:367/554` | serialización genérica |

---

_Fin del mapa de arquitectura. Revisión mapeada: `f00d655`. Documento hermano: `TDD-PLAYBLAST-001.md`._
