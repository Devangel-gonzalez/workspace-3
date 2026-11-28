# ORDEN DE TRABAJO · FASE 1 — Cierre de las rutas de publicación del Cliente

> **FASE CERRADA el 25 nov 2026.** Tag de cierre **`r1-fase-01` → `d62755a`**. Aplicada en `0a0e511` (P0–P8 + P11 + tests AC-F1). Arnés: base `129/131`, HEAD `164/166`, mismos 2 fallos preexistentes del overlay. Dos peers: AC-F1-7…11, RG-01…06, P11 y control del Host, todos PASS. Evidencia y defectos preexistentes en `DIARIO-DESARROLLO.md` entrada 005 y `DEFECTOS-PREEXISTENTES-R1.md`. Este documento queda como registro de lo ejecutado.

**Alcance autorizado por el mantenedor el 20 nov 2026.** Único aprobado de las catorce fases de TDD §10.10.
**Cierre previo autorizado el 25 nov 2026:** P11 aprobado, P9 excluido, D-49b reconciliada a favor del TDD.
**Decisiones:** `DD-02` · `D-11` · `D-49` · `D-49b` — todas R1, todas en TDD §9.1/§9.4.
**Parches de fase 1:** P1–P8 + P11. P9 queda fuera.

> **Ampliación intentada y revertida el 22 nov 2026.** Ese día el mantenedor amplió la fase con `D-51` tras el resultado de VP-15, y después **la retiró** al dudar de que pudiera romper el camino declarado bueno. **La fase vuelve a sus cuatro decisiones y tres archivos originales.** El material de D-51 —parche, criterios y el análisis de riesgo verificado en código— **no se descarta: está íntegro en §8**, listo para cuando se abra la fase del overlay. El rastro de la ida y la vuelta queda en `DIARIO-DESARROLLO.md`, entradas 001 y 002.
**Código de partida:** `f00d655` (remoto `f7c5449`, 73/73 `.py` idénticos). **Tag de inicio:** `fase-01-inicio` → `5e05db9`; `git diff --stat r1-base..5e05db9 -- "*.py"` vacío, confirmado por el mantenedor el 25 nov 2026. **Aplicada en `0a0e511`.**
**Documento de diseño:** TDD v4.7, *en revisión*. Congelado solo el alcance de esta fase.
**Método:** `DIARIO-DESARROLLO.md` §0 — criterio de aceptación **antes** del parche → diff exacto → **ejecuta el mantenedor** → contraste.

> Este documento no es normativo. Si algo de aquí contradice el SRS o el TDD, manda el documento normativo y se registra una errata.

---

## 0. Alcance

### 0.1 Entra

| ID | Qué prescribe | Dónde |
| --- | --- | --- |
| **DD-02** | INV-1 con prioridad absoluta: auditar y cerrar **todas** las rutas de publicación del Cliente, nombradas explícitamente | `handlers.py`, `timers.py`, `operators.py` |
| **D-11** | Publicación restringida al Host en `SessionToggleLiveSync` | `operators.py:835` |
| **D-49** | La puerta por rol se aplica también a la publicación **explícita**, no solo al handler del depsgraph | `operators.py:812` |
| **D-49b** | La misma guarda se extiende a ✖ y 🔓 mediante un ayudante único `_host_may_publish()` que envuelve `can_publish(...)`. **Aviso, sin cambios de UI**. 🔓 se guarda en `invoke`, antes del diálogo | `operators.py:570` y `invoke` de `SessionPropertyRightOperator` |

### 0.2 NO entra, aunque esté cerca

| Cosa | Por qué queda fuera |
| --- | --- |
| **D-12** — eliminar `ContinuousActionPushTimer` y `_last_hashes` | **Es fase 9** (`D-06…D-13`). §10.5 del TDD lo describe junto a DD-02/D-11, pero cerrar rutas y borrar un temporizador son cambios distintos. Solapamiento registrado en la nota de §10.10 |
| **H-04** — el filtro por tipo de `handlers.py:268` | **VP-10 sin ejecutar.** El mantenedor pidió medir antes de tocar. No se toca |
| **F1** — toggles `Live Sync` por datablock | **Fuera de soporte en R1.** Código y UI **intactos**. `SessionToggleLiveSync` se guarda por rol (D-11) pero no se retira ni se rediseña |
| **UI** — `poll`, atenuado, ocultar botones | **D-49/D-49b lo rechazan explícitamente.** Los cuatro operadores siguen con `poll() → True` y se dibujan igual |
| **P-01** — `settimeout(0.1)` | Fase 9. La reordenación **no está aprobada** |
| **D-28a** — gate de publicación | Fase 9b, y debe ir después de la 8 |
| **P9** — check defensivo `node is None` en `sanitize_deps_graph` | **Excluido el 25 nov 2026.** No hay fallo medido; candidato futuro con criterio propio |
| **D-51** — tipo `BREAKDOWN` del keyframe temporal | **Diferida el 22 nov 2026.** Aprobada en diseño y medida (VP-15), **sin fase asignada**. Toca `_set_keyframe`, que es el mecanismo detrás de RG-02 y RG-03: aplicarla junto a las guardas de rol dejaría **dos sospechosos** si esas regresiones fallan. Material completo y condiciones de aplicación en **§8** |

---

## 1. Lo que ya existe — verificado, no supuesto

**`can_publish()` ya está implementada** en `handlers.py:127-159`, con la regla correcta (`if not host_peer: return False`). No hay que escribirla.

**Pero se llama desde exactamente un sitio:** `handlers.py:257`. Verificado por búsqueda en todo el árbol, excluidos los tests. Ese es el hueco real de la fase 1: el helper existe y **las demás rutas no lo usan**.

**`live_sync.is_host()`** existe en `live_sync.py:114-123` y ya está importado en `operators.py:41` y `timers.py:33`.

**Excepción de import aprobada el 25 nov 2026.** D-49b reconciliada al TDD exige `can_publish(...)` en la publicación explícita. `operators.py` debe importar `can_publish` desde `.handlers` o importar el módulo `handlers`. Es el único import nuevo de fase 1; no añade lógica de permisos nueva.

**`host_peer`** ya se resuelve una vez por lote en `handlers.py:242`, en el mismo bloque que las dos rutas a cerrar (`:319` y `:333`). Reutilizarla no añade ni una llamada.

---

## 2. Sitios de intervención — todos leídos en el código

| # | Sitio | Qué hace hoy | Guardia |
| --- | --- | --- | --- |
| 1 | `operators.py:570` `SessionPropertyRemoveOperator.execute` (✖ `wm.session_datablock_ignore`) | `porcelain.rm(...)` sin comprobar rol. `rm` llama `assert_modification_rights`, que **acepta `RP_COMMON` para cualquier peer** (`repository.py:269-276`), y borra el nodo **y su subárbol** (`remove_dependencies=True` por defecto) | `_host_may_publish` |
| 2 | `SessionPropertyRightOperator.invoke` y `.execute` (🔓 `wm.session_datablock_owner_set`) | `invoke_props_dialog` abre el diálogo; `execute` hace `porcelain.unlock` si el destino es `RP_COMMON`, si no `porcelain.lock`. Ambos son mensajes al servidor, sin comprobar rol | `_host_may_publish` en `invoke`, antes del diálogo, y en `execute` como blindaje |
| 3 | `operators.py:812` `SessionCommit.execute` (`wm.session_datablock_commit`) | `commit` + `push(force=True)` en `:814-815`, sin comprobar rol | `_host_may_publish` — **D-49** |
| 4 | `operators.py:835` `SessionToggleLiveSync.execute` | Rama de armado: `commit` + `push(force=True)` en `:845-846`. Rama de desarmado: solo `pop` de un diccionario local, **no publica** | `_host_may_publish` **solo en la rama de armado** — D-11 |
| 5 | `handlers.py:319-323` rama de Scene sin UUID | `porcelain.add` + `commit` + `push`, fuera de todo guard | `if host_peer:` |
| 6 | `handlers.py:333` `update_external_dependencies()` | Llamada incondicional. Dentro, `:87` filtra por `dep.owner not in (username, RP_COMMON)` — **ownership, no rol**. Causa exacta de DEF-03 | `if host_peer:` en la llamada |
| 7 | `timers.py:252-267` `AnnotationUpdates` | `porcelain.lock` en `:258` si el owner es `RP_COMMON`; `commit`+`push` en `:266-267` si el owner es el usuario local | `and live_sync.is_host()` en la condición de `:252` |

**Nota sobre el sitio 6:** `update_external_dependencies` tiene **un único llamador** en todo el árbol (verificado). Guardar la llamada cierra la ruta por completo; no hace falta tocar el interior de la función.

**Nota sobre el sitio 7:** `_annotating` solo se pone a `True` dentro del bloque que se guarda. En un Cliente queda siempre `False`, así que la rama `elif self._annotating:` de `:269` (el `unlock`) tampoco se alcanza. Una línea cierra las dos.

---

## 3. Criterios de aceptación — fijados ANTES del parche

Derivan de **AC-07** («El Cliente no publica por ninguna vía») y **T-07** (TDD §15/§16), que ya nombran estas tres rutas. Se hacen ejecutables aquí.

### 3.1 Automáticos — se añaden a `tests/test_live_sync.py`

El arnés ya existe: **22 funciones `test_`** —el arnés cuenta *checks*, no funciones, y su denominador real solo se conoce ejecutándolo—, corre **dentro del Python de Blender**, y `test_can_publish_common_nodes` (`:1095`) ya cubre el helper. Se registra en `:1594`. Comando:

```
blender --background --python tests\test_live_sync.py
```

| ID | Criterio | Cómo se comprueba |
| --- | --- | --- |
| **AC-F1-1** | `_host_may_publish()` devuelve `True` solo si `can_publish(...)` lo permite; en Cliente devuelve `False` y emite aviso | Monkeypatch de `is_host` y del nodo/owner para cubrir Host permitido, Cliente y nodo ausente |
| **AC-F1-2** | Con `is_host() == False`, commit, ✖ y armado de toggle devuelven `{"CANCELLED"}` en `execute`; 🔓 devuelve `{"CANCELLED"}` en `invoke` y también en `execute` si se invoca directamente. **No abre el diálogo**. Ninguno emite llamadas a `porcelain` | Se sustituyen `commit`/`push`/`rm`/`lock`/`unlock` e `invoke_props_dialog` por registradores. **El contador debe ser 0** |
| **AC-F1-3** | Con `is_host() == True`, los cuatro operadores emiten **las mismas llamadas que antes** | Mismo registrador, comparación con la línea base |
| **AC-F1-4** | Los cuatro siguen con `poll() == True` | Directo. **D-49/D-49b rechazan el gating por `poll`** |
| **AC-F1-5** | El panel dibuja **el mismo operador** con `is_host` falso que con verdadero | Ya existe el ayudante `_drawn_commit_operator` (`:592`) |
| **AC-F1-6** | `SessionToggleLiveSync` con `is_host() == False` **aún puede desarmar** un nodo ya armado, y sigue sin publicar | El desarmado es local; no debe romperse |

**AC-F1-2 es el criterio decisivo de la fase.** No mide «el botón avisa»: mide que **no sale nada por la red**.

### 3.2 Manuales, dos peers — los ejecuta el mantenedor

Misma máquina, Host + Cliente, `Pose Live Sync` ON y `Live Sync` OFF en ambos.

| ID | Acción en el **Cliente** | Antes del parche (esperado: el defecto) | Después (obligatorio) |
| --- | --- | --- | --- |
| **AC-F1-7** | Pulsar el botón de commit de un datablock | El Host recibe el commit | Aviso al Cliente, **el Host no recibe nada** |
| **AC-F1-8** | Pulsar ✖ sobre un objeto | `Delete` del nodo **y su subárbol**, reemitido a todos; la replicación se corta en silencio | Aviso, el objeto sigue replicándose |
| **AC-F1-9** | Pulsar 🔓 | Se abre el diálogo y permite cambiar el propietario | Aviso inmediato; **el diálogo no se abre**; el propietario no cambia |
| **AC-F1-10** | Crear una escena nueva | `add`+`commit`+`push` de la escena sin UUID | El Host no recibe la escena |
| **AC-F1-11** | Editar un Action del que otro nodo depende | `update_external_dependencies` publica el Action | No se publica |

**Sobre el síntoma esperado «antes»:** el docstring de `can_publish` (`handlers.py:150-154`) documenta el daño observado cuando un visor publicaba Collections — el Host las aplicaba, los objetos se destruían y reconstruían, el log se llenaba de `StructRNA of type Object has been removed`, la armadura perdía el enlace a su Action y **los keyframes del visor desaparecían**. Es evidencia registrada en el código, no una predicción mía. Aun así, **si alguna fila «antes» no reproduce el defecto, se anota tal cual**: no se fuerza la observación para que encaje.

### 3.3 Regresión — lo que NO puede cambiar

**Este bloque es el más importante de la fase.** Es el camino que el mantenedor declaró funcionando, y la regla es no alterarlo sin evidencia medida de fallo.

| ID | Comportamiento observado bueno | Obligatorio tras el parche |
| --- | --- | --- |
| **RG-01** | Host transforma un hueso → la transformación llega al Cliente | Igual |
| **RG-02** | Seleccionar un hueso **sin curvas** crea keyframe temporal + curvas | Igual |
| **RG-03** | Deseleccionar limpia el temporal y las curvas | Igual |
| **RG-04** | Insertar y borrar keyframes llega al Cliente por porcelain, **sin toggles F1** | Igual |
| **RG-05** | El Cliente **sí puede seleccionar** | Igual |
| **RG-06** | Cadencia del canal | **No debe empeorar.** Los parches no añaden llamadas a `is_host()` en el camino caliente: `handlers` reutiliza `host_peer`, ya resuelta por lote |

Si cualquier RG falla, **la fase se revierte** y se registra el intento fallido en el diario. No se parchea encima.

### 3.4 No verificable en la plataforma del mantenedor

**AC-F1-12 · `AnnotationUpdates`.** El temporizador **solo se activa en Blender < 5.0.0**. El mantenedor está en 5.2.0 LTS y 5.2.2, así que **no puede ejercitarlo**. Se cierra por revisión de código y queda como verificación pendiente en 4.5.0, que es el mínimo declarado. **No se declara probado.**

---

## 4. Auditoría de `sanitize_deps_graph` — DD-02 la pedía, aquí está el resultado

§10.5 pide auditar si la biblioteca acepta `RP_COMMON` para cualquier peer en la ruta `rm`. **Respuesta: sí, lo acepta.** Cadena leída:

- `handlers.py:47-49` → `porcelain.rm(session.repository, node.uuid, remove_dependencies=False)` — **solo el nodo, no el subárbol**, a diferencia de ✖
- `replication/porcelain.py:387` `rm()` → primera sentencia ejecutable: `repository.assert_modification_rights(node_id)`
- `replication/repository.py:269-276` → `if node and node.owner not in [self.username, RP_COMMON]: raise`

Es decir: **un nodo `COMMON` pasa el control desde cualquier peer, incluido un Cliente.** Y como `porcelain.add` crea los nodos `COMMON` por defecto y los hijos lo heredan, la mayoría del grafo es `COMMON`.

**Consecuencia:** la ruta existe y hay que restringirla al Host. Pero `sanitize_deps_graph` también la usa el **Host** para limpiar nodos huérfanos, y se invoca desde `resolve_deps_graph` tras un undo. **Tocar `porcelain.rm` afectaría a la biblioteca vendida**, que está excluida del build (D-25) y no es nuestra.

**Errata de esta orden, corregida el 22 nov 2026.** Aquí se decía que `sanitize_deps_graph` «se llama desde varios sitios». **Falso: tiene exactamente un llamador** —`handlers.py:345`, dentro de `resolve_deps_graph`, registrado en `undo_post` y `redo_post` (`:363-364`)—. Verificado por búsqueda en todo el árbol. La ruta `rm` **solo se dispara al deshacer o rehacer**, no en el camino por tick.

**P11 — APROBADO el 25 nov 2026.** El guard va **dentro de `sanitize_deps_graph`, sobre el bloque de borrado**, no en el llamador:

```diff
-                if remove_nodes:
+                if remove_nodes and live_sync.is_host():
                     try:
                         porcelain.rm(session.repository,
```

**Por qué ahí y no en la llamada.** La función hace **dos cosas distintas**: re-resuelve los punteros de cada nodo (`node.instance = rdp.resolve(node.data)`, `:43`) y, si `remove_nodes`, borra los huérfanos publicando un `Delete`. **La primera la necesita también el Cliente** después de un undo —es la razón de ser de `resolve_deps_graph`, según su propio docstring—. Guardar la llamada completa (`if live_sync.is_host(): sanitize_deps_graph(...)`) dejaría al Cliente con punteros sin resolver tras Ctrl+Z: **cambiaría un camino que hoy funciona**. Solo la segunda debe ser exclusiva del Host.

**Sin import nuevo**: `live_sync` ya está importado en `handlers.py:28`. **Sin coste en el camino caliente**: `is_host()` se evalúa una vez por nodo huérfano, y solo en undo/redo. RG-06 no se ve afectada.

**Inconveniente aceptado y registrado.** El Cliente dejará de podar nodos huérfanos de su grafo tras un undo; se acumulan hasta la siguiente actualización del Host o una reconexión. Es la misma clase de residuo que DD-06. **Se acepta a cambio de que el Cliente no publique `Delete`.** Debe comprobarse en la prueba de dos peers que un Ctrl+Z en el Cliente no rompe su sincronización.

**Aprobado por el mantenedor el 25 nov 2026.** Entra en fase 1. La re-resolución de punteros del Cliente tras undo/redo no se toca.

---

## 5. Parches exactos

Nueve parches de fase 1: **P1–P8 + P11**. P9 queda excluido. La única excepción de imports es la necesaria para `can_publish` en `operators.py`. Ninguno toca `replication/`, `ui.py`, ni el filtro por tipo.

### P0 · Import de `can_publish` — `operators.py`

```diff
-from .handlers import on_scene_update
+from .handlers import can_publish, on_scene_update
```

Alternativa válida: `from . import handlers` y llamar `handlers.can_publish(...)`. La orden usa la primera forma para mantener el ayudante corto.

### P1 · Ayudante único — `operators.py`, insertar antes de la línea 557

```python
def _host_may_publish(operator, node_uuid) -> bool:
    """D-49 / D-49b: only the Host may publish, on every explicit route.

    Wraps the existing can_publish predicate; no new permission logic.
    The buttons are drawn exactly as before and are never greyed out.
    """
    node = session.repository.graph.get(node_uuid)
    if node is None:
        operator.report(
            {'WARNING'},
            "Only the Host publishes changes; this session is a viewer.")
        return False
    check_common = session.repository.rdp.get_implementation(node.instance).bl_check_common
    if can_publish(node, session.repository.username,
                   check_common, live_sync.is_host()):
        return True
    operator.report(
        {'WARNING'},
        "Only the Host publishes changes; this session is a viewer.")
    return False
```

### P2 · ✖ — `SessionPropertyRemoveOperator.execute`

```diff
     def execute(self, context):
+        if not _host_may_publish(self, self.property_path):
+            return {"CANCELLED"}
         try:
             porcelain.rm(session.repository, self.property_path)
```

### P3 · 🔓 — `SessionPropertyRightOperator.invoke` y `.execute`

```diff
     def invoke(self, context, event):
+        if not _host_may_publish(self, self.key):
+            return {"CANCELLED"}
         wm = context.window_manager
         return wm.invoke_props_dialog(self)
```

```diff
     def execute(self, context):
+        if not _host_may_publish(self, self.key):
+            return {"CANCELLED"}
         runtime_settings = context.window_manager.session
```

**La guarda en `invoke` evita abrir el diálogo en Cliente. La guarda en `execute` blinda una invocación programática directa.** Ambas usan el mismo ayudante; no añaden lógica de permisos nueva ni cambian la UI.

### P4 · Commit explícito (D-49) — `SessionCommit.execute`

```diff
     def execute(self, context):
+        if not _host_may_publish(self, self.target):
+            return {"CANCELLED"}
         try:
             porcelain.commit(session.repository, self.target)
             porcelain.push(session.repository, 'origin', self.target, force=True)
```

### P5 · Toggle (D-11) — `SessionToggleLiveSync.execute`, **solo la rama de armado**

```diff
         if live_sync_nodes.get(self.target, False):
             live_sync_nodes.pop(self.target, None)
             logging.info(f"Live Sync: disarmed {self.target}")
             return {"FINISHED"}
 
+        # D-11: arming promises an immediate push, so it is Host-only.
+        # Disarming above only touches a local dict and stays available.
+        if not _host_may_publish(self, self.target):
+            return {"CANCELLED"}
+
         # Arm the node, but only once the immediate push it promises succeeds.
         try:
```

### P6 · Escena sin UUID — `handlers.py:319-323`

```diff
             elif isinstance(update.id, bpy.types.Scene):
-                scene = bpy.data.scenes.get(update.id.name)
-                scn_uuid = porcelain.add(session.repository, scene)
-                porcelain.commit(session.repository, scn_uuid)
-                porcelain.push(session.repository, 'origin', scn_uuid)
+                if host_peer:
+                    scene = bpy.data.scenes.get(update.id.name)
+                    scn_uuid = porcelain.add(session.repository, scene)
+                    porcelain.commit(session.repository, scn_uuid)
+                    porcelain.push(session.repository, 'origin', scn_uuid)
```

### P7 · Dependencias externas — `handlers.py:333`

```diff
-        update_external_dependencies()
+        if host_peer:
+            update_external_dependencies()
```

### P8 · Anotaciones — `timers.py:252`

```diff
-                if is_annotating(bpy.context):
+                if is_annotating(bpy.context) and live_sync.is_host():
                     # try to get the right on it
                     if registered_gp.owner == RP_COMMON:
```

### P11 · `sanitize_deps_graph` — `handlers.py`, bloque de borrado

```diff
-                if remove_nodes:
+                if remove_nodes and live_sync.is_host():
                     try:
                         porcelain.rm(session.repository,
```

**No se guarda la función completa.** El Cliente sigue re-resolviendo punteros tras undo/redo. Solo deja de publicar `Delete` de nodos huérfanos.

### P9 · EXCLUIDO — `handlers.py:42-44`

DD-02 registra el hallazgo: `node.instance` se asigna antes del test `if node is None`, así que ese test es inalcanzable. **No se incluye en fase 1** (decisión del mantenedor, 25 nov 2026). Es código defensivo sin fallo observado; cambiarlo mezclado con las guardas de rol contaminaría el diagnóstico. Queda como candidato futuro con criterio propio.

## 6. Protocolo de ejecución

1. **Orden cerrada el 25 nov 2026:** P11 aprobado, P9 excluido, D-49b reconciliada al TDD. No queda punto de aprobación previo al primer parche.
2. Se aplican **P1–P8 + P11** sobre `f00d655`. Un commit por parche, o dos commits: P0–P5 (operadores) y P6–P8 + P11 (handlers/timers): son dos superficies de fallo distintas.
3. **Arnés:** `blender --background --python tests\test_live_sync.py` → `RESULT: PASS`. Las **22 funciones `test_`** existentes **más** AC-F1-1…6, incluyendo 🔓 en `invoke` sin diálogo. **Registrar la línea `N/M checks passed` tal cual la imprima**: el «52/52» heredado del TDD upstream no está verificado (§15.1). Si alguna de las 22 existentes falla, es regresión: se revierte.
4. **Dos peers:** AC-F1-7…11 y, sobre todo, **RG-01…06**. Añadir prueba de undo/redo en Cliente para P11: no publica `Delete` y no rompe la sincronización.
5. **Contraste y registro** en `DIARIO-DESARROLLO.md`: entrada con el criterio fijado, el diff aplicado, lo observado y el veredicto. **Los intentos fallidos no se reescriben.**
6. Al cerrar: pase de erratas (§0.2 del diario) y **decisión del orden de las fases 2–13**, que sigue sin aprobar.

**Reversión — corregida el 20 nov 2026.** El punto de retorno del **código** es `r1-base` (`f00d655`), pero **`git checkout r1-base` NO es la herramienta**: aquel commit tenía 25 archivos en la raíz —legado y reportes de sesión que después se movieron a `docs/`— y volver ahí desharía también esa limpieza. Lo que se quiere deshacer es el código, no la organización del repositorio.

| Situación | Comando |
| --- | --- |
| Cambios **sin commitear** en un archivo | `git restore handlers.py` |
| Tirar **todo el código de la fase** y conservar el repo tal cual | `git restore --source=r1-base -- handlers.py timers.py operators.py` |
| Deshacer **un commit ya hecho**, dejando constancia | `git revert <sha>` |

El segundo es el importante: restaura **solo esos tres archivos** a su contenido en la línea base y **no toca nada más**. Funciona porque los 73 `.py` de `f00d655` son idénticos a los previos a la fase. Sintaxis equivalente en git antiguo: `git checkout r1-base -- handlers.py timers.py operators.py`.

**Se prefiere `revert` a `reset --hard`** porque el protocolo del diario (§0) exige no reescribir los intentos fallidos: `revert` añade un commit que deshace y deja el rastro; `reset --hard` lo borra.

**Control de alcance de la fase:** `git diff --stat r1-base..HEAD -- "*.py"` debe listar **solo** `handlers.py`, `timers.py` y `operators.py`. `tests/test_live_sync.py` puede cambiar para los criterios automáticos; no es código del addon. **`live_sync.py` no debe aparecer**: D-51 se retiró de esta fase el 22 nov 2026. Cualquier otro archivo en esa lista es alcance no previsto y se revisa antes de seguir.

---

## 7. Riesgos honestos

| Riesgo | Por qué | Mitigación |
| --- | --- | --- |
| El Host depende de alguna de estas rutas para su propio flujo | `update_external_dependencies` y la rama de Scene también las usa el Host | Las guardas son `if host_peer:` — **el camino del Host no cambia en absoluto**. RG-04 lo comprueba |
| Un Cliente necesita desarmar un toggle que quedó armado | El desarmado es local | P5 deja el desarmado intacto a propósito. AC-F1-6 lo fija |
| `AnnotationUpdates` no se puede probar en 5.2 | El temporizador solo corre en < 5.0.0 | Declarado **no probado**, §3.4. No se afirma lo contrario |
| El Cliente deja de podar nodos huérfanos tras undo | P11 aprobado | Residuo aceptado: se acumulan hasta la siguiente actualización del Host o reconexión. Probar Ctrl+Z en Cliente |

---

_Fase 1 de catorce. Ninguna otra fase está aprobada. Este documento vive en el repositorio de ingeniería._

---

## 8. D-51 diferida — material preparado, NO se aplica en esta fase

**Estado:** aprobada en diseño, **medida** (VP-15, 22 nov 2026) y **sin fase asignada**. Se retiró de la fase 1 el mismo día por decisión del mantenedor. Nada de este apartado se ejecuta ahora.

### 8.1 Por qué se difirió

No por riesgo alto: el riesgo está acotado estructuralmente (§8.2). Se difirió por **coste de diagnóstico**. D-51 toca `_set_keyframe`, que es el mecanismo exacto detrás de **RG-02** (seleccionar un hueso sin curvas crea temporal + curvas) y **RG-03** (deseleccionar limpia). Aplicar el parche de D-51 (§8.5) junto a P1–P8 y ver fallar RG-02 o RG-03 dejaría **dos sospechosos sin forma de distinguirlos** salvo una segunda ronda. Separarlos no cuesta nada, y el beneficio del azul es puramente visual.

### 8.2 Análisis de riesgo verificado en código — 22 nov 2026

**Lo que D-51 no puede romper:**

| Miedo | Evidencia leída en el código |
| --- | --- |
| Que los keyframes **reales del Host** se vuelvan azules | **Imposible.** `LiveSyncEngine._tick` hace `if self._is_host: self.streamer.tick(...) else: self._drain_inbox()` (`live_sync.py:1537-1544`). `ClientPoseApplier` solo actúa en el `else`, así que `_set_keyframe` —único llamador en `:1277`— es **estructuralmente inalcanzable en el Host** |
| Que la **limpieza** deje de funcionar | `_restore` decide por `backup["created"]`: borra el punto creado o restaura **solo `co`, `handle_left`, `handle_right`** (`live_sync.py:1359-1372`). **Nunca lee ni escribe `type`.** Es agnóstico al tipo |
| Que cambie la **forma de la curva** | El único `.type` en todo el código de overlay y Action es `bl_action.py:199`, en el load. Ningún otro sitio lo lee |
| Que el Cliente lo publique por la ruta **principal** | Ya cerrada: `can_publish` hace `if not host_peer: return False` (`handlers.py:157-158`) |
| Que lo publique `ContinuousActionPushTimer` | **Código muerto, y ya estaba registrado.** Hace `commit`+`push` de Actions sin guarda de rol (`timers.py:449-465`), pero **nunca se instancia**: la única referencia en todo el árbol es su propia definición en `timers.py:441`. **No es un hallazgo nuevo**: el TDD ya lo recogía en la tabla de temporizadores (§10), en **M-04** y en la reverificación de §17. Se comprobó antes de dar la alarma |

**El riesgo real, que sí existe:**

**`update_external_dependencies` no pasa por `can_publish`** (`handlers.py:80-95`). Filtra solo por *ownership* —`if dep.owner not in (username, RP_COMMON): continue`— y luego hace `commit` + `push` del Action. El campo `type` **viaja** (`bl_action.py:40`) y **se escribe en el peer receptor** (`:199`). Por tanto **el azul puede llegar al Dope Sheet del Host por esa ruta**, y si un fantasma azul cae en un frame donde el animador inserta después un keyframe real, el tipo puede persistir —es la observación 1 del mantenedor, mecanismo A.

**Esa ruta la cierra P7.** De ahí una condición dura: **D-51 no se aplica hasta que las rutas de publicación del Cliente estén cerradas y verificadas.** No es una preferencia de orden, es lo que impide la fuga.

**Lo que sigue sin estar verificado, y no debe afirmarse:**

- VP-15 cronometró **solo `_set_keyframe`**. Un tag al depsgraph pagado fuera de esa ventana no lo habría detectado.
- **No hay prueba empírica** de que el azul no llegue al Host tras P7. Es deducción de código, no observación. Por eso existe AC-F1-16.
- No se ha probado si algún operador de Blender trata `BREAKDOWN` de forma especial. El manual describe los tipos como visualización; el que sí tiene semántica de «safe to remove/re-generate» es `GENERATED`, descartado por el mantenedor.

### 8.3 Criterios de aceptación, ya fijados

| ID | Acción en el **Cliente** | Antes (esperado) | Después (obligatorio) |
| --- | --- | --- | --- |
| **AC-F1-13** | Seleccionar un hueso **sin keyframe** en ese frame y mirar el Dope Sheet del Cliente | El temporal aparece con el color por defecto (`KEYFRAME`) | El temporal aparece **azul `BREAKDOWN`**, el mismo color del playhead |
| **AC-F1-14** | Situarse en un frame **que ya tiene keyframe real** y transformar | El overlay sobrescribe el valor y conserva el tipo del keyframe real | **Igual**: el tipo del keyframe real **no se toca**. El azul solo aparece donde el overlay inventó el punto |
| **AC-F1-15** | Deseleccionar el hueso tras AC-F1-13 | El temporal y las curvas inventadas se limpian | **Igual**: la limpieza no depende del tipo. Ni rastro azul ni residuo |
| **AC-F1-16** | Con P1–P8 + P11 aplicados y en verde, transformar un hueso sin keyframe en el Cliente y **mirar el Dope Sheet del Host** | — | **No aparece ningún keyframe azul en el Host.** Si aparece, la fuga de §8.2 sigue viva: se revierte D-51 y se registra. **Esta prueba se hace en un `.blend` desechable, nunca sobre animación real** |

### 8.4 Regresión añadida

| ID | Comportamiento | Obligatorio |
| --- | --- | --- |
| **RG-07** | La **forma de la curva** del overlay: valores, `handle_left`, `handle_right` e `interpolation` del punto y de sus vecinos | **Idéntica bit a bit salvo el campo `type`.** Confirmado por el mantenedor y por el manual: el tipo es solo visual. VP-15 midió además que el setter desplaza toda la distribución de tiempos, no la cola: no dispara recálculo diferido. **Si la forma cambia, se revierte** |

### 8.5 El parche, cuando se retome

#### Parche propuesto — `live_sync.py:1296`

Es la **variante B medida en VP-15**, sin desviaciones. **Precondición: P1–P8 + P11 aplicados y RG-01…RG-06 en verde** (§8.2).

```diff
-        fcurve.keyframe_points.insert(frame, value, options={"FAST"})
+        kf = fcurve.keyframe_points.insert(frame, value, options={"FAST"})
+        kf.type = 'BREAKDOWN'      # D-51 · solo el punto que inventó el overlay
         fcurve.update()
```

**Tres condiciones, ninguna opcional:**

1. **El tipo se asigna ANTES del `fcurve.update()` que ya existe**, nunca después. Ese `update()` rehace ordenamiento y handles (**P-04**); poner el tipo primero deja un solo recálculo.
2. **Solo en la rama de inserción.** El camino rápido (`:1288-1293`) **no se toca**: ahí el punto puede ser un keyframe real del animador y reetiquetarlo sería destructivo. Es lo que garantiza AC-F1-14.
3. **No se usa el kwarg `insert(..., type=...)`.** Su disponibilidad en 4.5 **no está verificada**: la sonda de VP-15 no se ejecutó. La variante B no depende de ninguna característica de versión.

**Coste medido:** +2,90 µs por inserción → **17,6 µs por tick de apply sobre 121,7 ms de presupuesto (0,014 %)**. No añade llamadas al camino por tick ni cambia el tamaño del payload: `type` ya viajaba en `bl_action.py:40`.

**Sin `_restore` que tocar.** `_restore` (`:1364-1372`) borra los puntos creados y restaura `co` y handles; **nunca lee el tipo**, así que la limpieza funciona igual con `BREAKDOWN` (AC-F1-15).


### 8.6 Sitio de intervención

| # | Sitio | Qué hace hoy | Cambio |
| --- | --- | --- | --- |
| — | `live_sync.py:1296` `LiveSyncTimer._set_keyframe`, rama de inserción | `fcurve.keyframe_points.insert(frame, value, options={"FAST"})` descarta el punto devuelto → tipo `KEYFRAME` por defecto | **No es una guarda.** D-51: capturar el punto y asignar `.type` **antes** del `update()` de `:1297` |
