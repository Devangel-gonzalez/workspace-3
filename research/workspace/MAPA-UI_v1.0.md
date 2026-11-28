# MAPA DE UI — True Level: Playblast

**Versión 1.0 · 2026-11-16 · Derivado del código en `repo/` (HEAD `f00d655`)**

---

## 0. Naturaleza y método

### 0.1 Para qué existe este documento

El mantenedor pidió que yo eligiera la mejor forma de «visualizar» la interfaz sin depender de imágenes, para no razonar sobre suposiciones. La forma elegida es un **atlas de UI derivado del código**: cada control que aparece aquí existe porque hay una llamada `layout.prop()` u `layout.operator()` que lo dibuja, y cada fila cites su línea exacta.

Esto es superior a una captura para mi trabajo por tres razones:

1. **Exhaustividad.** Una captura muestra un estado. El código contiene todos los estados, incluidos los que el mantenedor no ha visto nunca (lobby, sincronizando, primer arranque, usuario expulsado).
2. **Condiciones de aparición.** Una captura no dice *por qué* algo está ahí. El `poll()` y los `if` sí. La mayoría de los errores de razonamiento sobre UI vienen de ignorar esas guardas.
3. **Valores por defecto frente a preferencias guardadas.** Una captura muestra la configuración personal del mantenedor, no la de una instalación limpia. Confundirlas ya produjo un error documentado (DD-39, cámara). Este atlas separa ambas columnas.

**Regla de uso:** ninguna afirmación sobre la UI se escribe en el SRS ni en el TDD sin una referencia de línea de este atlas o de `ui.py`. Si el atlas y una captura discrepan, **gana el código**, y la discrepancia se investiga: casi siempre significa que la captura es de otra versión (§0.3).

### 0.2 Fuentes

| Fuente | Papel |
| --- | --- |
| `repo/ui.py` (836 líneas) | Verdad de la estructura: paneles, orden de dibujo, guardas |
| `repo/preferences.py` | Verdad de los valores por defecto y de las etiquetas (`name=`) |
| `repo/operators.py` | Verdad de los diálogos emergentes y de lo que hace cada botón |
| `repo/timers.py` | Efectos sobre la UI que no se dibujan en `ui.py` (selecionabilidad) |
| Capturas del mantenedor (2026-11-16) | Contraste empírico del estado «sin sesión». Ver §6 |

### 0.3 Aviso de versión — importante

Las capturas muestran en la cabecera **`Multi-user - v0.8.2`** y la ruta de caché **`...\user_default\multi_user\cache`**. El código en HEAD declara:

| Elemento | Valor en HEAD | Referencia |
| --- | --- | --- |
| `id` del paquete | `true_level_playblast` | `blender_manifest.toml:2` |
| `name` | `True Level: Playblast` | `blender_manifest.toml:3` |
| `version` | `1.0.0` | `blender_manifest.toml:4` |

La cabecera se construye con `f"Multi-user - v{get_version()}"` (`ui.py:141`) y `get_version()` lee la versión del manifiesto (`utils.py:157-166`). La ruta de caché sale de `extension_path_user(__package__, path='cache')` (`preferences.py:49-53`), donde `__package__` es el id del paquete.

**Conclusión: el código del repositorio es el vigente; la instalación de Blender es anterior al renombrado.** El mantenedor confirmó que no ha tocado el código desde que empezó a escribir el primer TDD, así que el repositorio es la última versión y es el objetivo de todos los arreglos. Ambas cosas son compatibles: `get_version()` lee el manifiesto del directorio **instalado**, no el del repositorio. Editar el repositorio no actualiza la copia instalada; hay que reconstruir y reinstalar la extensión.

**No hay contradicción ni defecto de código.** La consecuencia es de método: las capturas describen el punto de partida, y toda prueba futura debe partir de una reinstalación desde HEAD. Resuelto en §7, U-01.

---

## 1. Árbol de paneles

Todos los paneles del sidebar cuelgan de un único padre. La pestaña del sidebar se llama **`Multiuser`** (`ui.py:119`).

```
VIEW_3D ▸ Sidebar (N) ▸ pestaña "Multiuser"
│
└── SESSION_PT_settings                     " "              ui.py:113
    │   bl_idname  MULTIUSER_SETTINGS_PT_panel
    │   sin poll() → siempre presente
    │   cabecera: estado de sesión o "Multi-user - vX.Y.Z"
    │
    ├── SESSION_PT_host_settings            "Hosting"        ui.py:260
    │       MULTIUSER_SETTINGS_HOST_PT_panel · DEFAULT_CLOSED · icono NETWORK_DRIVE
    │
    ├── SESSION_PT_advanced_settings        "General Settings"  ui.py:308
    │       MULTIUSER_SETTINGS_REPLICATION_PT_panel · DEFAULT_CLOSED · icono PREFERENCES
    │       (cinco subcajas plegables, NO son paneles registrados)
    │
    ├── SESSION_PT_user                     "Online users"   ui.py:415
    │       MULTIUSER_USER_PT_panel · abierto · icono USER
    │
    ├── SESSION_PT_sync                     "Synchronize"    ui.py:621
    │       MULTIUSER_SYNC_PT_panel · DEFAULT_CLOSED · icono UV_SYNC_SELECT
    │
    └── SESSION_PT_repository               "Repository"     ui.py:668
            MULTIUSER_PROPERTIES_PT_panel · DEFAULT_CLOSED · icono OUTLINER_OB_GROUP_INSTANCE

VIEW_3D ▸ Header ▸ popover Overlays
└── VIEW3D_PT_overlay_session               "Multi-user"     ui.py:752
        bl_parent_id VIEW3D_PT_overlay · poll() → True siempre
```

**Nota sobre `bl_idname`.** Todos los `bl_idname` conservan el prefijo `MULTIUSER_`, y `SESSION_PT_advanced_settings` se registra como `..._REPLICATION_PT_panel` aunque su etiqueta visible sea «General Settings». Deuda de nomenclatura heredada; no afecta al funcionamiento. Ver §7, U-09.

### 1.1 Condiciones exactas de aparición (`poll`)

| Panel | Expresión literal | Referencia |
| --- | --- | --- |
| `SESSION_PT_settings` | *(no define `poll`)* → siempre | `ui.py:113-120` |
| `SESSION_PT_host_settings` | `not session or (session and session.state == 0) and not settings.sidebar_advanced_shown and not settings.is_first_launch` | `ui.py:269-274` |
| `SESSION_PT_advanced_settings` | *idéntica a la anterior* | `ui.py:317-322` |
| `SESSION_PT_user` | `session and session.state in [STATE_ACTIVE, STATE_LOBBY]` | `ui.py:423-425` |
| `SESSION_PT_sync` | `session and session.state in [STATE_ACTIVE]` | `ui.py:630-632` |
| `SESSION_PT_repository` | `hasattr(context.window_manager, 'session') and session and session.state == STATE_ACTIVE and not settings.sidebar_repository_shown` | `ui.py:677-682` |
| `VIEW3D_PT_overlay_session` | `True` | `ui.py:759-760` |

**Precedencia.** En los dos paneles marcados, `and` liga más fuerte que `or`, así que la expresión real es:

```python
(not session) or ((session and state == 0) and not sidebar_advanced_shown and not is_first_launch)
```

Cuando `session` es `None` —antes de crear ninguna sesión— la primera rama es verdadera y **las tres guardas de la derecha no se evalúan**. Los paneles «Hosting» y «General Settings» aparecen por tanto también durante el asistente de primer arranque. Ver §7, U-06.

### 1.2 Estados de sesión

Valores de `replication/constants.py:34-49`:

| Constante | Valor | Constante | Valor |
| --- | --- | --- | --- |
| `STATE_INITIAL` | 0 | `STATE_AUTH` | 5 |
| `STATE_SYNCING` | 1 | `STATE_WAITING` | 6 |
| `STATE_ACTIVE` | 2 | `STATE_SRV_SYNC` | 7 |
| `STATE_ERROR` | 3 | `STATE_QUITTING` | 8 |
| `STATE_CONFIG` | 4 | `STATE_LOBBY` | 10 |
| | | `STATE_DATA_PENDING` | 11 |

---

## 2. Diagramas por estado

Cada diagrama reproduce el orden real de dibujo. `▸` = plegado, `▾` = desplegado. Los comentarios de la derecha son referencias de línea, no texto de la UI.

### 2.1 Estado A — primer arranque (`is_first_launch = True`, valor por defecto)

```
┌─ Multiuser ───────────────────────────────────────┐
│ ◯ Multi-user - v1.0.0                             │ :141
├───────────────────────────────────────────────────┤
│ 1. Enter your username and color:                 │ :150
│ [ user_4821                    ][■ color ]        │ :153-154
│                                                   │
│ 2. New here ? See the doc:                        │ :157
│ [ ? Documentation ]                               │ :160
│                                                   │
│ 3: Start the Multi-user:                          │ :164
│ ⚠ Enable 'Allow Online Access' in Preferences     │ :168  solo si use_online_access = False
│ [ Open Preferences ]                              │ :170  idem
│ ╔═══════════════════════════════════════════════╗ │
│ ║                  Continue                     ║ │ :175  scale_y = 2
│ ╚═══════════════════════════════════════════════╝ │       deshabilitado sin online access :174
├───────────────────────────────────────────────────┤
│ ▸ 🖧 Hosting              ← presente (U-06)       │ :269
│ ▸ ⚙ General Settings      ← presente (U-06)       │ :317
└───────────────────────────────────────────────────┘
```

`Continue` ejecuta `wm.session_firstlaunch_verify`, que es lo que pone `is_first_launch` en falso y da paso al estado B.

### 2.2 Estado B — sin sesión (`session` ausente o `STATE_INITIAL`)

Es el estado de las capturas del mantenedor.

```
┌─ Multiuser ───────────────────────────────────────┐
│ ◯ Multi-user - v1.0.0                             │ :141
├───────────────────────────────────────────────────┤
│ ┌ Server                       Online ┐    [ ⟳ ]  │ :200-205
│ ├─────────────────────────────────────┤    [ + ]  │ :216
│ │ localhost                        ●  │    [ − ]  │ :220
│ │ (más presets…)                      │    [ ✎ ]  │ :222
│ └─────────────────────────────────────┘           │ :209  template_list SESSION_UL_network
│  ▸                            :::                 │       pie del widget
│ [                 Connect                  ]      │ :213  deshabilitado si no hay preset :212
├───────────────────────────────────────────────────┤
│ ▾ 🖧 Hosting                                      │
│  ┌─────────────────────────────────────────────┐  │
│  │ Init the session from: [ current scenes  ▾] │  │ :286-287
│  │ Port:                  [             5555 ] │  │ :289-290
│  │ ☐ Server password:     [                  ] │  │ :293-296  campo atenuado si ☐ :295
│  │ ☑ Admin password:      [ •••••            ] │  │ :299-302  campo atenuado si ☐ :301
│  └─────────────────────────────────────────────┘  │
│  [                  Host                     ]    │ :305
├───────────────────────────────────────────────────┤
│ ▾ ⚙ General Settings                              │
│   ▾ User Info                                     │ :333
│       [ Host                    ][■ color ]       │ :342-343
│   ▾ Network                                       │ :347
│       Timeout (ms):     [              5000 ]     │ :355-356
│       Server ping (ms): [               500 ]     │ :358-359
│   ▾ Replication                                   │ :363
│       ☑ Synchronize render settings               │ :371
│       ☑ Synchronize active camera                 │ :373
│       ☐ Edit mode updates                         │ :375
│       ⚠ Don't use this with heavy meshes !        │ :378-379  solo si Edit mode ☑
│       [ Apply delay                      0.00 ]   │ :381
│   ▾ Cache                                         │ :385
│       Cache directory:                            │ :394
│       [ C:\...\true_level_playblast\cache ][ 📁 ] │ :395
│       Clear memory filecache:  ☐                  │ :397-398
│       [ Clear cache (0 B) ]                       │ :400  el tamaño real sale de ByteSize (U-07)
│   ▾ Logging                                       │ :404
│       Log level: [ info                     ▾]    │ :412-413
└───────────────────────────────────────────────────┘
```

Las cinco subcajas de «General Settings» se pliegan con propiedades `sidebar_advanced_*_expanded` y `get_expanded_icon()`; **no son paneles registrados**, por eso no tienen `poll` propio ni aparecen en el árbol de §1.

### 2.3 Estado C — lobby (`STATE_LOBBY`), esperando el arranque

```
┌─ Multiuser ───────────────────────────────────────┐
│ ◔ <nombre del servidor> - Lobby                   │ :139
├───────────────────────────────────────────────────┤
│ ╔═══════════════════════════════════════════════╗ │
│ ║ ⎋ Disconnect                                  ║ │ :227  scale_y = 1.5
│ ╚═══════════════════════════════════════════════╝ │
│ ℹ Init the session to start.        ← si soy admin│ :238-240
│ [ 🔧 Init ]                         ← si soy admin│ :242
│ ℹ Waiting for the session to start. ← si no       │ :244
├───────────────────────────────────────────────────┤
│ ▾ 👤 Online users          (poll admite LOBBY)    │ :423
│   …lista…                                         │
│   (sin botones de snap: exigen STATE_ACTIVE)      │ :471
└───────────────────────────────────────────────────┘
```

**Aquí está la única puerta de entrada del Host a la sesión:** `wm.session_init`. El botón `Host` del estado B solo levanta el servidor; la sesión no arranca hasta que un administrador pulsa `Init`.

### 2.4 Estado D — sincronizando (`STATE_SYNCING`, `STATE_SRV_SYNC`, `STATE_WAITING`)

```
│ ◔ <nombre del servidor> - Syncing                 │ :139
│ [ ⎋ Disconnect ]                                  │ :227
│ Status: Syncing                                   │ :250
│ ┌──────────────────────────────┐                  │
│ │ [██████░░░░░░░░░░]           │  length = 16     │ :253-257  printProgressBar
│ └──────────────────────────────┘                  │
```

Ningún otro panel está visible: `Online users`, `Synchronize` y `Repository` exigen `ACTIVE` o `LOBBY`.

### 2.5 Estado E — sesión activa (`STATE_ACTIVE`)

```
┌─ Multiuser ───────────────────────────────────────┐
│ ◉ <nombre del servidor> - Active                  │ :139
├───────────────────────────────────────────────────┤
│ [ ⎋ Disconnect ]                                  │ :227
├───────────────────────────────────────────────────┤
│ ▾ 👤 Online users                                 │ :415
│   ┌ user ──────────┬ mode ┬ frame ┬ scene ┬ ping ┐ │ :443-461  cabecera de 5 cajas
│   │ ■ ★ Host       │  🦴  │   12  │ Scene │   8  │ │ SESSION_UL_users :491-533
│   │ ■   revisor_02 │  🦴  │   12  │ Scene │  21  │ │ ★ = FAKE_USER_ON si admin :513
│   └────────────────┴──────┴───────┴───────┴──────┘ │ :463
│                                                   │
│   si el usuario seleccionado NO soy yo:           │ :468
│   [ 📷 ]  [ 🕐 ]  [ ✖ ]                           │ :473 :479 :485
│     │       │       └ kick, solo si soy admin     │ :484
│     │       └ wm.session_timeline_snap            │
│     └ wm.session_view_snap                        │
│   (los dos primeros se pintan en «alert» mientras │
│    el modal correspondiente está corriendo)       │ :472 :478
├───────────────────────────────────────────────────┤
│ ▾ ⟳ Synchronize                                   │ :621
│   [ 🎬 ][ ✏ ][ 📷 ]   grid_flow, icon_only        │ :645 :652 :659
│     │     │     └ sync_active_camera              │
│     │     └ sync_during_editmode                  │
│     └ sync_render_settings                        │
├───────────────────────────────────────────────────┤
│ ▾ 🗀 Repository                                    │ :668
│   [ ⛔ Stop autosave ]   solo si SessionBackupTimer│ :696-698
│   ┌─────────────────────────────────────────────┐ │
│   │ [ ⟳ Live Sync ][ 🦴 ]                       │ │ :705 :708
│   │ ℹ N datablock(s) pushing continuously       │ │ :713  si Live Sync ☑
│   │ ⚠ N armed but Live Sync is off              │ │ :720  si hay armados y Live Sync ☐
│   │ [ 🔓 ]                                      │ │ :727  filter_owned, icon_only
│   │ [ Filter                              ]     │ │ :729
│   └─────────────────────────────────────────────┘ │
│   ┌ 🧊 Cube.001            [⬆] │ [⟳] [🔓] [✖] ┐  │ draw_property :560-618
│   └ 🦴 Armature            [⬆] │ [⟳] [🔓] [✖] ┘  │
│   «Empty»  si el filtro no deja ningún nodo       │ :749
└───────────────────────────────────────────────────┘
```

Los cuatro botones por nodo, en orden de dibujo:

| Botón | Operador | Cuándo se dibuja | Referencia |
| --- | --- | --- | --- |
| ⬆ commit / toggle | `wm.session_datablock_commit` **o** `wm.session_toggle_live_sync` | `have_right_to_modify` | `:588-590`, elección en `:550-554` |
| ⟳ estado | `wm.session_datablock_revert` si `FETCHED`/`UP`; si no, segundo commit; si no, icono pasivo | según `item.state` | `:593-604` |
| 🔓 propietario | `wm.session_datablock_owner_set` | `have_right_to_modify` | `:610-613` |
| ✖ ignorar | `wm.session_datablock_ignore` | `have_right_to_modify` | `:615-616` |

**La condición que gobierna tres de los cuatro botones** (`ui.py:581-583`):

```python
have_right_to_modify = (
    item.owner == settings.username or item.owner == RP_COMMON
) and item.state != ERROR
```

Es una condición de **propietario**, no de **rol**. No consulta si soy Host ni si soy admin. Ver §7, U-03.

### 2.6 Popover de Overlays (siempre disponible)

```
VIEW_3D ▸ Header ▸ Overlays ▾ ▸ Multi-user          ui.py:752
┌───────────────────────────────────────────────────┐
│ ☑ Presence Overlay          ←.maestro, atenúa todo│ :770, layout.active :768
│ ☑ Selected Objects                                │ :773
│ ☑ Users camera      ☐ Users mode                  │ :776-777
│ [ Near │ Far ]  presence_text_distance            │ :782  solo si camera ☑ o mode ☑
│ ☐ Users on different scenes                       │ :785
│ ☑ presence_show_session_status                    │ :787
│   [ izq │ centro │ der ]  hpos                    │ :792  solo si status ☑
│   [ arr │ medio  │ aba ]  vpos                    │ :793
│   [ escala ]                                      │ :796
└───────────────────────────────────────────────────┘
```

---

## 3. Inventario completo de controles

Columna **Def.** = valor por defecto de fábrica en `preferences.py`. Columna **Capt.** = lo que se ve en las capturas del mantenedor, cuando el control aparece en ellas. Una diferencia entre ambas **no es un defecto**: son preferencias guardadas.

### 3.1 `SESSION_PT_settings` — lista de servidores

| Control | Tipo | Objetivo | Def. | Capt. | Línea |
| --- | --- | --- | --- | --- | --- |
| «Server» / «Online» | rótulos | cabecera de la lista, `split factor=0.7` | — | igual | `:200-203` |
| ⟳ | operador | `wm.session_server_status` | — | igual | `:205` |
| lista de presets | `template_list` | `SESSION_UL_network` sobre `settings.server_preset`, índice `wm.server_index` | un preset `localhost` | igual | `:209` |
| `Connect` | operador | `wm.session_join` | atenuado sin preset seleccionado | «Conectar» (traducido, U-08) | `:213` |
| `+` | operador | `wm.session_save_server_preset` → **diálogo** §4.1 | — | igual | `:216` |
| `−` | operador | `wm.session_server_preset_remove` | atenuado sin selección | igual | `:220` |
| ✎ | operador | `wm.session_server_preset_edit` → **diálogo** §4.2 | atenuado sin selección | igual | `:222` |
| `Disconnect` | operador | `wm.session_quit` | — | no visible | `:227` |
| `Init` | operador | `wm.session_init` | solo admin en LOBBY | no visible | `:242` |

Cada fila de la lista (`SESSION_UL_network`, `:799-816`) muestra: candado `LOCKED` si `item.is_private`, el nombre, y el icono `server_online`/`server_offline` según `item.is_online`. **El punto rojo de la captura es `server_offline`**: el servidor `localhost` no estaba levantado.

### 3.2 `SESSION_PT_host_settings` — «Hosting»

| Control | RNA | Def. | Capt. | Línea |
| --- | --- | --- | --- | --- |
| Init the session from | `settings.init_method` | `'BLEND'` → «current scenes» | igual | `:287` |
| Port | `settings.host_port` | `5555` | igual | `:290` |
| Server password (casilla) | `settings.host_use_server_password` | `False` | igual | `:293` |
| Server password (campo) | `settings.host_server_password` | `""` | igual, atenuado | `:296` |
| Admin password (casilla) | `settings.host_use_admin_password` | **`True`** | igual ☑ | `:299` |
| Admin password (campo) | `settings.host_admin_password` | **`'admin'`** | igual ••••• | `:302` |
| `Host` | operador `wm.session_host` | — | igual | `:305` |

`init_method` tiene exactamente dos opciones (`preferences.py:239-246`): `EMPTY` → «an empty scene», `BLEND` → «current scenes». **Es la elección del Host sobre su propio archivo de partida**, no la del Cliente; la del Cliente es el diálogo D-40a del SRS §2.3, que aún no existe en el código.

**El Host exige contraseña de administrador por defecto** (`True` + `'admin'`). Esto es distinto del preset de conexión, cuyo `use_admin_password` vale `False` (§4.1).

### 3.3 `SESSION_PT_advanced_settings` — «General Settings»

| Subcaja | Control | RNA | Def. | Capt. | Línea |
| --- | --- | --- | --- | --- | --- |
| User Info | nombre | `settings.username` | `user_<dígitos aleatorios>` | `Host` | `:342` |
| User Info | color | `settings.client_color` | `randomColor()` | azul | `:343` |
| Network | Timeout (ms) | `settings.connection_timeout` | `5000` | igual | `:356` |
| Network | Server ping (ms) | `settings.ping_timeout` | `500` | igual | `:359` |
| Replication | Synchronize render settings | `sync_flags.sync_render_settings` | **`False`** | **☑** | `:371` |
| Replication | Synchronize active camera | `sync_flags.sync_active_camera` | **`True`** | ☑ | `:373` |
| Replication | Edit mode updates | `sync_flags.sync_during_editmode` | `False` | ☐ | `:375` |
| Replication | aviso «heavy meshes» | rótulo condicional | oculto | oculto | `:378-379` |
| Replication | **Apply delay** | `settings.depsgraph_update_rate` | **`1`** (segundos) | **`0.00`** | `:381` |
| Cache | Cache directory | `settings.cache_directory` | `extension_path_user(...)/cache` | ruta `multi_user` | `:395` |
| Cache | Clear memory filecache | `settings.clear_memory_filecache` | `False` | ☐ | `:398` |
| Cache | `Clear cache (tamaño)` | operador `wm.session_cache_clear` | — | «(0 PB)», U-07 | `:400` |
| Logging | Log level | `settings.logging_level` | `'INFO'` | info | `:413` |

Las dos diferencias marcadas en negrita son las relevantes: **render settings** y **Apply delay**. La segunda es la de mayor consecuencia para R1 (§7, U-02).

`sync_render_settings` y `sync_active_camera` tienen `get`/`set` personalizados (`preferences.py:155-173`), así que el valor mostrado pasa por esas funciones; DD-39 ya exige cambiar **tanto el `default` declarado como el getter**.

### 3.4 `SESSION_PT_user` — «Online users»

| Control | Objetivo | Condición | Línea |
| --- | --- | --- | --- |
| cabecera de 5 cajas | user / mode / frame / scene / ping | siempre | `:443-461` |
| lista de usuarios | `SESSION_UL_users` sobre `wm.online_users`, índice `wm.user_index` | siempre | `:463` |
| 📷 | `wm.session_view_snap`, `target_client` = usuario seleccionado | `STATE_ACTIVE` **y** el seleccionado no soy yo | `:471-476` |
| 🕐 | `wm.session_timeline_snap`, `target_client` idem | idem | `:478-482` |
| ✖ | `wm.session_user_kick`, `user` idem | además `session.online_users[yo]['admin']` | `:484-487` |

Cada fila (`:491-533`) pinta: pastilla de color del usuario, `FAKE_USER_ON` si es admin, nombre, icono de modo (`get_mode_icon`), frame, escena y ping. Los cuatro últimos salen de `user['metadata']`; si un par no ha publicado metadatos todavía, se ven como `-`.

**Los dos botones de snap son la única UI de esas dos funciones.** No hay atajo de teclado ni entrada de menú: para dejar de seguir la vista del Host hay que pulsar `RIGHTMOUSE` o `ESC` dentro del modal, o volver a pulsar el botón. Esto es la fricción de cámara ya registrada en DD-40.

### 3.5 `SESSION_PT_sync` — «Synchronize»

Tres casillas **sin etiqueta**, solo icono, en un `grid_flow` (`:641-664`). Son el mismo RNA que las tres casillas de «Replication» (§3.3): dos vistas del mismo estado, no seis ajustes.

| Icono | RNA | Def. | Línea |
| --- | --- | --- | --- |
| `SCENE` | `sync_flags.sync_render_settings` | `False` | `:645-651` |
| `EDITMODE_HLT` | `sync_flags.sync_during_editmode` | `False` | `:652-658` |
| `VIEW_CAMERA` | `sync_flags.sync_active_camera` | `True` | `:659-664` |

**El orden aquí es distinto** del de «Replication»: render, **edit mode**, cámara. En «Replication» es render, **cámara**, edit mode. Con iconos sin texto, ese cruce de orden es una trampa de lectura. Ver §7, U-09.

### 3.6 `SESSION_PT_repository` — «Repository»

| Control | RNA / operador | Def. | Línea |
| --- | --- | --- | --- |
| `Stop autosave` | `wm.session_stop_autosave` | solo si `SessionBackupTimer` está en `timers_registry` | `:696-698` |
| `Live Sync` | `wm.session.global_live_sync`, `toggle=True` | **`False`** | `:705-707` |
| 🦴 | `wm.session.pose_live_sync`, `icon_only` | **`True`** | `:708-710` |
| aviso «N pushing continuously» | rótulo | solo con `global_live_sync` activo | `:712-716` |
| aviso «N armed but Live Sync is off» | rótulo `alert` | armados huérfanos y toggle apagado | `:717-723` |
| 🔓 | `wm.session.filter_owned`, `icon_only` | **`True`** | `:727` |
| `Filter` | `wm.session.filter_name` | `""` | `:729` |
| lista de nodos | `draw_property` por nodo | — | `:732-748` |

**Filtrado, en este orden** (`:732-745`):

```python
owned_nodes  = [k for k, v in graph.items() if v.owner == settings.username]
filtered     = owned_nodes if filter_owned else list(graph.keys())
if filter_name:
    filtered = [n for n in filtered if filter_name.lower() in graph[n].data['name'].lower()]
```

Consecuencia importante: **`filter_owned` viene activado de fábrica y los nodos nacen con propietario `COMMON`** (`replication/porcelain.py:43`, `default_owner = RP_COMMON`). `COMMON != username`, así que un nodo recién publicado **no pasa el filtro**. La lista muestra «Empty» aunque el grafo esté lleno, hasta que se desactiva el icono 🔓 o se toma la propiedad de un nodo. Ver §7, U-04.

El único bloqueo automático de propiedad del código es el del lápiz de anotación (`timers.py:252-262`); los objetos y armaduras **no** se auto-bloquean.

### 3.7 `VIEW3D_PT_overlay_session` — popover de Overlays

| Control | RNA | Def. | Línea |
| --- | --- | --- | --- |
| Presence Overlay | `wm.session.enable_presence` | `True` | `:770` |
| Selected Objects | `wm.session.presence_show_selected` | `True` | `:773` |
| Users camera | `wm.session.presence_show_user` | `True` | `:776` |
| Users mode | `wm.session.presence_show_mode` | `False` | `:777` |
| distancia del texto | `pref.presence_text_distance` | — | `:782` |
| Users on different scenes | `wm.session.presence_show_far_user` | `False` | `:785` |
| estado de sesión en el HUD | `wm.session.presence_show_session_status` | `True` | `:787` |
| posición H / V / escala | `pref.presence_hud_hpos` / `_vpos` / `_scale` | — | `:792-796` |

`layout.active = settings.enable_presence` (`:768`) atenúa todo el bloque cuando el maestro está apagado, **pero el popover sigue apareciendo**: su `poll` devuelve `True` sin condición.

---

## 4. Diálogos emergentes

No viven en `ui.py`, por eso una revisión limitada a ese archivo los pierde. Se abren con `context.window_manager.invoke_props_dialog(self)`.

### 4.1 `+` → `SessionPresetServerAdd` (`operators.py:1100-1180`)

`bl_idname = wm.session_save_server_preset`. `invoke` **reinicia todos los campos** (`:1123-1131`) y abre el diálogo (`:1133`). Dibuja (`:1135-1154`):

```
┌─ Add server preset ───────────────────────────┐
│ Server name:      [                        ]  │ :1139
│ IP+port:          [ 127.0.0.1 ][ 5555 ]       │ :1141-1142
│ ☐ Server password:[                        ]  │ :1145-1148
│ ☐ Admin password: [                        ]  │ :1151-1154
│                          [ OK ]  [ Cancel ]   │
└───────────────────────────────────────────────┘
```

`execute` (`:1156-1180`) busca un preset con ese nombre y **lo sobrescribe si existe**, o crea uno nuevo; copia los seis campos, incluido `use_admin_password` (`:1169`).

### 4.2 ✎ → `SessionPresetServerEdit` (`operators.py:1183-1232`)

`bl_idname = wm.session_server_preset_edit`. Mismos seis campos, pero enlazados **directamente al preset existente** (`:1204-1220`), no a copias. `execute` solo refresca el sidebar y notifica (`:1222-1231`).

> **Corrección a DD-38.** El análisis previo afirmaba que «ninguna UI expone `ServerProps.use_admin_password`». Era falso: la búsqueda se limitó a `ui.py`. Estos dos diálogos **sí lo exponen y sí permiten editarlo**. Lo que sigue siendo cierto, y es lo que importa, es que **nada en esos diálogos advierte que dejar la casilla desmarcada hace que el Cliente pierda su escena al conectar**. La conclusión de D-50 no cambia; el mecanismo descrito se corrige.

### 4.3 Otros diálogos y operadores sin panel

| Operador | Dónde se dispara | Qué hace |
| --- | --- | --- |
| `wm.session_firstlaunch_verify` | `Continue`, `ui.py:175` | cierra el asistente de primer arranque |
| `screen.userpref_show` | `Open Preferences`, `ui.py:170` | preferencias de Blender, sección SYSTEM |
| `wm.session_open_documentation` | `Documentation`, `ui.py:160` | abre la documentación |
| `wm.session_cache_clear` | `Clear cache (…)`, `ui.py:400` | vacía la caché en disco |
| `wm.session_datablock_owner_set` | 🔓 por nodo, `ui.py:611` | `porcelain.lock` (`operators.py:620`) |
| `wm.session_datablock_ignore` | ✖ por nodo, `ui.py:615` | deja de seguir el nodo |
| `wm.session_datablock_revert` | ⟳ por nodo, `ui.py:594` | reaplica el dato del repositorio |

---

## 5. Matriz de visibilidad

| Panel / bloque | Sin sesión | Lobby | Sincronizando | Activo · Host | Activo · Cliente |
| --- | --- | --- | --- | --- | --- |
| cabecera con versión | sí | no | no | no | no |
| cabecera con servidor + estado | no | sí | sí | sí | sí |
| lista de presets + `Connect` | sí | no | no | no | no |
| `Disconnect` | no | sí | sí | sí | sí |
| `Init` | no | **solo admin** | no | no | no |
| barra de progreso | no | no | sí | no | no |
| Hosting | sí | no | no | no | no |
| General Settings | sí | no | no | no | no |
| Online users | no | sí | no | sí | sí |
| 📷 🕐 snap | no | no | no | sí, sobre otro | sí, sobre otro |
| ✖ kick | no | no | no | **solo admin** | **solo admin** |
| Synchronize | no | no | no | sí | sí |
| Repository | no | no | no | sí | sí |
| botones por nodo | no | no | no | según propietario | **según propietario** |
| popover Overlays | sí | sí | sí | sí | sí |

**La matriz es idéntica para Host y Cliente salvo el `kick`.** No existe ninguna rama de UI que consulte «soy el Host». La única asimetría de rol en toda la interfaz es `session.online_users[yo]['admin']` (`ui.py:484`), y el rol admin lo concede la contraseña de administrador, no el hecho de hostear.

---

## 6. Contraste con las capturas del mantenedor

| Observación en la captura | ¿Coincide con HEAD? | Explicación |
| --- | --- | --- |
| Pestaña «Multiuser» | sí | `ui.py:119` |
| «Server / Online» + `localhost` + punto rojo | sí | `:200-209`; rojo = `server_offline` |
| Botones ⟳ + − ✎ a la derecha | sí | `:205`, `:216`, `:220`, `:222` |
| Botón «Conectar» en español | sí, con matiz | el código dice `text="Connect"` (`:213`); Blender lo traduce. U-08 |
| «Hosting» con las 4 filas y `Host` | sí | `:286-305` |
| Admin password ☑ con ••••• | sí, **es el defecto de fábrica** | `True` + `'admin'`, `preferences.py` |
| «General Settings» con 5 subcajas | sí | `:333-413` |
| Usuario «Host» | preferencia guardada | el defecto es `user_<dígitos>` |
| Synchronize render settings ☑ | preferencia guardada | el defecto es `False` |
| Synchronize active camera ☑ | sí, es el defecto | `True`; DD-39 pide cambiarlo a `False` |
| Edit mode updates ☐ | sí, es el defecto | `False` |
| **Apply delay 0.00** | **no: el defecto es `1`** | preferencia guardada. U-02 |
| «Clear cache (0 PB)» | sí, y es un defecto de formato | `ByteSize`, U-07 |
| Cabecera «Multi-user - v0.8.2» | **no: HEAD es 1.0.0** | instalación anterior al renombrado. U-01 |
| Ruta de caché `...\multi_user\cache` | **no: HEAD es `true_level_playblast`** | idem |
| Zona vacía con `▸` y `:::` bajo la lista | sí | pie del widget `template_list`, no otro panel |

**Balance:** la estructura coincide punto por punto. Las tres diferencias reales son la versión instalada y dos preferencias guardadas. Ninguna invalida el atlas; el atlas explica las tres.

---

## 7. Hallazgos

Cada hallazgo indica si es un defecto funcional, deuda de nomenclatura o punto de decisión, y a qué documento afecta.

### U-01 · El código es vigente, la instalación no — **resuelto**

Cabecera `v0.8.2` y ruta `multi_user` frente a `1.0.0` y `true_level_playblast` en el manifiesto. Detalle en §0.3. El mantenedor confirmó que el código no se ha tocado: el repositorio es la versión vigente. Lo desactualizado es el paquete instalado en Blender. **No es un defecto de código.** Consecuencia práctica: reinstalar desde HEAD antes de cualquier prueba.

**Derivado: migración de la ruta de caché.** `cache_directory` es una preferencia persistida cuyo default se calcula con `extension_path_user(__package__, ...)` (`preferences.py:49-53`, `:247-251`). Al cambiar el id del paquete, quien ya tenía el addon **conserva la ruta vieja**, porque un default nuevo no se aplica a una preferencia guardada. No es destructivo, pero deja la caché de este producto en la carpeta del addon base. Registrado como punto a decidir, sin cambio en R1 (TDD §17.L.7).

### U-02 · `Apply delay` vale 1 segundo de fábrica — **D-48 aprobada**

| Hecho | Referencia |
| --- | --- |
| `depsgraph_update_rate`, `name='depsgraph update rate (s)'`, **`default=1`** | `preferences.py:263-267` |
| Se usa como `timeout` del `ApplyTimer` al arrancar la sesión | `operators.py:278` |
| `ApplyTimer.execute` es el bucle que llama a `porcelain.apply`, es decir, **el que aplica los datos entrantes** | `timers.py:143-174` |
| El mantenedor lo tiene en `0.00` | captura |

**Consecuencia:** en una instalación limpia el receptor aplica los cambios recibidos **una vez por segundo**. La experiencia fluida que el mantenedor describe como «el addon ya funciona bien» corresponde a su valor `0.00`, no al de fábrica. Es el mismo patrón que DD-39 (la cámara): el defecto declarado contradice el comportamiento probado como bueno, y las preferencias guardadas lo ocultan.

Esto choca de frente con el objetivo de 60 Hz del SRS §8. **Decidido: D-48, el valor de fábrica pasa a `0`**, sin tocar el mecanismo del timer. No es un cambio de comportamiento sobre una ruta declarada funcionando: es corregir un valor por defecto para que una instalación nueva se comporte como la del mantenedor. `Timer.main` devuelve `self._timeout` (`timers.py:83-93`), así que `0` significa «en el siguiente tick», que es exactamente su configuración actual. La propiedad no tiene getter, por lo que basta cambiar el `default` declarado — a diferencia de DD-39. Quien ya tenga el addon conserva su valor guardado: no se fuerza la migración. Especificación y VP-12 en TDD §17.L.5.

### U-03 · La puerta de publicación es el propietario, no el rol — **D-49 aprobada**

El mantenedor indicó que los botones de commit visibles en el Cliente quedan fuera de R1 «porque pertenecen a F1». Hay que separar dos cosas, porque solo una es F1:

```python
# ui.py:550-554
if runtime_settings.global_live_sync:
    op = layout.operator("wm.session_toggle_live_sync", ...)   # ← variante F1
else:
    op = layout.operator("wm.session_datablock_commit", ...)   # ← porcelain vanilla
```

Con `global_live_sync` apagado —**que es el defecto y la configuración de R1**— el botón que se dibuja es el **commit vanilla de porcelain**, la ruta que el mantenedor declaró fundamental y no abandonada. La variante F1 solo aparece si se activa el toggle que está fuera de soporte.

Y ese botón no es inocuo:

| Hecho | Referencia |
| --- | --- |
| `poll` devuelve `True` sin condición | `operators.py:808-810` |
| `execute` llama a `porcelain.commit` y `porcelain.push(..., force=True)` **directamente** | `operators.py:812-816` |
| No pasa por `handlers.can_publish`, que es donde sí se comprueba el rol | `handlers.py` |
| `push` solo exige `assert_modification_rights` | `replication/porcelain.py:256` |
| Esa comprobación acepta `owner in [username, RP_COMMON]` | `replication/repository.py:269-276` |
| Los nodos nacen con propietario `COMMON` | `replication/porcelain.py:43` |

**Conclusión: INV-1 («los Clientes no publican nada, solo el Host inyecta») no está garantizado en la ruta de commit explícito.** Está garantizado en la ruta automática del depsgraph, que es la que se auditó. Un Cliente que desactive el filtro 🔓 ve los nodos `COMMON` con sus cuatro botones y puede publicar, tomar la propiedad o ignorar nodos.

**Atenuante verificado:** con `filter_owned` activado de fábrica (§3.6) la lista sale vacía, así que no es lo primero que se ve. Hace falta una acción deliberada del revisor. Eso baja la probabilidad, no la posibilidad.

**Decidido: D-49.** No se rediseña el panel —eso sí sería alcance de F1—: se añade la guarda de rol en `SessionDatablockCommit.execute`, reutilizando **el predicado que ya existe**, `handlers.can_publish()`, con los mismos cuatro argumentos que emplea el handler automático (`handlers.py:255-258`) y el rol leído de `live_sync.is_host()`, que falla en seguro devolviendo `False`.

En `execute` y no en `poll`, para que el botón se siga dibujando igual. No en `assert_modification_rights`, porque es código de la biblioteca de replicación y no debe conocer el estado de sesión de Blender.

**No era un requisito nuevo:** el SRS §7.12 ya prohibía al Cliente publicar por «los botones manuales de commit/push». Faltaba implementarlo en esa ruta.

**Queda fuera, registrado como D-49b:** los botones 🔓 y ✖ y el commit del timer de anotación se saltan la misma puerta. **Ninguno depende de `Live Sync`**: `global_live_sync` solo aparece en `ui.py:550`, `:706` y `:713`, y los dos botones se dibujan bajo `have_right_to_modify` (`:610-616`). El más grave es **✖**, que con un solo clic y sin diálogo envía un `Delete` del nodo **y de todo su subárbol de dependencias** al servidor, que lo ejecuta y lo reemite a todos los peers: el nodo deja de replicarse en silencio, también para el Host. **D-49b aprobada**: se cierran ✖ y 🔓 con el mismo predicado mediante un ayudante único `_host_may_publish()`, con aviso al usuario y sin cambios de UI. Análisis con la cadena de ocho pasos y especificación en TDD §17.L.8. Queda pendiente el timer de anotación.

### U-04 · «Repository» sale vacío de fábrica — **fricción de descubrimiento**

`filter_owned` por defecto `True` (`preferences.py:663`) más propietario por defecto `COMMON` (`porcelain.py:43`) ⇒ ningún nodo pasa el filtro. Además el control se dibuja con `icon_only=True` (`ui.py:727`), así que **su etiqueta «Only show owned data blocks» no se muestra**: el usuario ve un candado abierto sin texto que está vaciando la lista. Se registra como fricción; sin propuesta de cambio hasta que el mantenedor lo decida.

### U-05 · Tomar la propiedad sí bloquea la selección del Cliente — **matiz a INV-3**

`timers.py:312-318`, cada 0,1 s, para todo objeto con `uuid`:

```python
is_selectable = not session.repository.is_node_readonly(object_uuid)
if obj.hide_select != is_selectable:
    obj.hide_select = is_selectable
```

`is_node_readonly` devuelve `node.owner in [username, RP_COMMON]` (`repository.py:278-286`), es decir **verdadero cuando SÍ tienes derechos**. Combinado con el `not`, el resultado es correcto:

| Propietario del nodo | `is_node_readonly` | `hide_select` | ¿Se puede seleccionar? |
| --- | --- | --- | --- |
| yo o `COMMON` | `True` | `False` | **sí** |
| otro usuario | `False` | `True` | **no** |

**Doble inversión que se cancela: el comportamiento es correcto, los dos nombres mienten.** Se registra como deuda de nomenclatura, no como defecto (igual que M-11).

Pero hay una consecuencia real para el SRS: **si el Host toma la propiedad de un objeto con el botón 🔓, ese objeto deja de ser seleccionable en el Cliente.** El SRS §3.8 dice que el Cliente sí puede seleccionar armaduras y huesos, e INV-3 dice que protege los datos y no la interacción. Ese principio se cumple con los nodos `COMMON`, y **deja de cumplirse en cuanto alguien se apropia de un nodo**. Hay que decidir si es comportamiento deseado —«lo que estoy animando yo no lo tocas»— o una excepción a documentar.

**Colisión con DD-03.** DD-03 exige replicar los interruptores de visibilidad y restricción del Host, incluido `hide_select`. Hoy `hide_select` **no está** en el `include_filter` de `BlObject.dump` —solo `hide_render` (`bl_object.py:823`)— y el comentario de `timers.py:319-327` lo confirma explícitamente. En cuanto DD-03 añada `hide_select` al filtro, **este timer sobrescribirá el valor replicado cada 0,1 s** según la propiedad. DD-03 necesita una regla de precedencia entre «restricción impuesta por el Host» y «selecionabilidad por propiedad». Sin ella, el arreglo de DD-03 será intermitente.

### U-06 · Paréntesis ausentes en dos `poll` — **deuda, efecto menor**

`ui.py:269-274` y `:317-322`. Detalle y expansión en §1.1. Efecto: «Hosting» y «General Settings» se muestran durante el asistente de primer arranque, cuando la intención evidente era ocultarlos. No es destructivo; añade ruido al primer contacto con el addon.

### U-07 · «Clear cache (0 PB)» — **defecto cosmético, causa exacta**

`utils.py:185-205`. `ByteSize` elige unidad así:

```python
_suffixes = 'B', 'kB', 'MB', 'GB', 'PB'
*suffixes, last = self._suffixes          # suffixes = B, kB, MB, GB ; last = 'PB'
suffix = next((s for s in suffixes if 1 < getattr(self, s) < 1024), last)
```

Con una caché vacía, todas las magnitudes valen `0`, ninguna cumple `1 < x`, y `next` devuelve el valor por omisión: **`'PB'`**. De ahí «0 PB». Ocurre también con 1 byte exacto. La caché no ocupa petabytes; el formateador se rinde y usa la última unidad de la lista. Arreglo trivial y sin riesgo, pero es UI y se decide con el resto.

### U-08 · Traducción parcial de la interfaz — **observación**

El botón se dibuja con `text="Connect"` (`ui.py:213`) y en la captura aparece «Conectar». Blender traduce automáticamente las cadenas que ya existen en su catálogo de mensajes; «Host», «Hosting», «Server» y «Online» no están en él y quedan en inglés. El resultado es una interfaz mixta **sin que el addon tenga traducción propia**. No es un defecto, pero explica por qué unas etiquetas salen en español y otras no, y hay que tenerlo presente al redactar el manual.

### U-09 · Nomenclatura heredada y órdenes cruzados — **deuda**

| Punto | Referencia |
| --- | --- |
| Todos los `bl_idname` con prefijo `MULTIUSER_` | `ui.py:115`, `:261`, `:309`, `:416`, `:622`, `:669` |
| «General Settings» registrado como `..._REPLICATION_PT_panel` | `ui.py:309-310` |
| Las tres casillas de «Synchronize» en orden distinto al de «Replication», y sin etiqueta | `:645-664` frente a `:371-375` |
| `is_node_readonly` / `is_selectable` con sentido invertido | U-05 |
| Flags de snap cruzados | M-11 del TDD |

Ninguno rompe nada. En conjunto son la razón por la que leer esta UI induce a error, y la justificación de que exista este atlas.

### U-10 · Lo que la UI **no** tiene — **ausencias verificadas**

Tan importante como lo que tiene. Búsqueda exhaustiva en `ui.py`, `operators.py` y `preferences.py`:

| Ausencia | Consecuencia |
| --- | --- |
| Diálogo de combinación al conectar | D-40a del SRS §2.3 **está por implementar**; hoy no hay elección posible |
| Control de rango de frames propio en la UI del addon | no existe, y **no hace falta**: el rango se hereda al conectar y después el Cliente lo cambia con Blender vanilla (`bl_scene.py:509-511`, `handlers.py:319-323`) |
| Botón o menú para dejar de seguir la vista | solo `RIGHTMOUSE`/`ESC` dentro del modal (DD-40) |
| Cualquier UI de fantasmas | correcto: es PKU, no R1 |
| Cualquier rama «soy Host» | la única asimetría de rol es `admin` (U-03) |
| Aviso de que conectar puede borrar la escena | inexistente; es el fondo de D-50 |

---

## 8. Regla de mantenimiento

1. Este atlas describe **HEAD**. Si `ui.py` cambia, se actualiza la línea afectada y la fila de §6 que dependa de ella.
2. Ninguna afirmación de UI entra en el SRS o el TDD sin referencia de línea.
3. Una captura es evidencia de **una instalación concreta**, no de HEAD. Antes de aceptarla como evidencia, comprobar la versión de la cabecera.
4. Los valores por defecto se leen de `preferences.py`, nunca de una captura.
5. Los diálogos emergentes se buscan en `operators.py`, no en `ui.py`. Omitir este paso produjo el error corregido en §4.2.

---

_Fin del MAPA-UI v1.0. Derivado de `ui.py` (836 L), `preferences.py`, `operators.py` y `timers.py` en `f00d655`, contrastado con dos capturas del mantenedor. Hallazgos trasladados al TDD §17.L: **U-01 resuelto**, **U-02 → D-48 aprobada**, **U-03 → D-49 aprobada**, U-05 con restricción vinculante para DD-03, **D-49b aprobada** para ✖ y 🔓, U-04 y U-06…U-10 registrados. Queda pendiente el timer de anotación._
