# Revisión de contradicciones · `uploads/decisiones.md`

| Campo | Valor |
| --- | --- |
| Documento | Contradicciones detectadas en las 21 respuestas + preámbulo del mantenedor |
| Entrada | `uploads/decisiones.md` (58 líneas) |
| Base de verificación | `repo/` @ `f00d655` — **ningún `.py` cambió** respecto al `00b90a2` auditado, así que todas las referencias de línea son válidas hoy |
| Método | Cada afirmación empírica tuya se contrastó contra el fuente, no contra el SRS ni contra el TDD. Se cita fichero:línea en todos los casos |
| Referencias cruzadas | `Decisiones_SRS-v2.md`, `TDD-PLAYBLAST-001.md`, `MAPA-ARQUITECTURA_v1.0.md` |
| Resultado | **10 contradicciones** (3 bloqueantes, 4 fácticas, 3 de forma) + **2 errores míos** que tus respuestas corrigen + **6 confirmaciones** |

> Respondiendo a tu instrucción «Si encuentras contradicciones en lo que yo digo, hazmelo saber»: sí, hay varias, y una es grave. **No he emitido todavía el SRS v2** porque tres de ellas cambian su contenido normativo.

---

## 0 · Resumen ejecutivo

| ID | Tipo | Dónde | Gravedad | ¿Bloquea el SRS v2? |
| --- | --- | --- | --- | --- |
| CT-01 | Tu respuesta vs tu requisito vinculante | DEC-02 vs «R1 sin keyframes fantasma» | **Crítica** | **Sí** |
| CT-02 | Tu decisión vs el código | Retirar F1 desconecta la publicación del Action | **Crítica** | **Sí** |
| CT-03 | Tu respuesta vs el alcance acordado | DEC-01 multi-armadura: de FUT a R1 | **Alta** | **Sí** |
| CT-04 | Tu afirmación vs el código | Preámbulo: «se limpian al deseleccionar si no hubo keyframe» | Alta | No (correctiva) |
| CT-05 | Tu afirmación vs el código | DEC-09: «en el Cliente se crea un Action» | Media | No (correctiva) |
| CT-06 | Tu duda, resuelta | DEC-10: ¿quién crea las curvas? | Baja | No (confirma DEC-10a) |
| CT-07 | Error en tu enumeración | DEC-12: propiedad mal atribuida + omisión | Media | No (correctiva) |
| CT-08 | Respuesta fuera de pregunta | DEC-13 no responde a DEC-13 | Baja | Sí (menor) |
| CT-09 | Opción inexistente | DEC-21 «c» no estaba ofertada | — | No (válida) |
| CT-10 | Tu decisión vs documentos vigentes | Retirar F1 invalida §4 del SRS y §0.3 del TDD | Alta | Sí |
| EM-01 | **Error mío** | DEC-18: califiqué tu analogía de «texto ajeno» | Media | Sí (corrijo yo) |
| EM-02 | **Error mío** | DD-03: tipo inexistente + 2 switches omitidos | Media | Sí (corrijo yo) |

---

## 1 · Contradicciones bloqueantes

### CT-01 · DEC-02 — *[RECLASIFICADA: ver §10.2. No era una contradicción entre tus principios, sino una ambigüedad de frontera. La gravedad «crítica» estaba sobrevalorada]*

**Lo que dices (DEC-02).** «El keyframe temporal debe permanecer hasta que el usuario decida si insertar keyframe, moverse en el dope sheet, etc.»

**Lo que dijiste antes, y sigue vinculante.** «R1 sin keyframes fantasma.» Y: «Insertar un keyframe = intención de conservar la pose; confirmar R/G/S no lo es.»

**Lo que hace el código.** `live_sync.py:1133-1163`, rama de confirmación de `_on_end`:

```python
edit = self._edits.pop(key, None)      # :1139  el registro sale del índice
...
is_cancelled = message.get("is_cancelled", True)   # :1148
if is_cancelled:
    self._restore(edit)                # limpia
else:
    edit.created_curves.clear()        # :1157  se borra la contabilidad
    edit.backups.clear()
```

Esa rama **es** la retención que pides, y es la causa registrada de **A-02** (TDD §6.2): el edit ya no está en `_edits`, y `cleanup()` (`:1388-1393`) sólo recorre `_edits`, así que ninguna de esas dos rutas lo limpia.

> **CORRECCIÓN POSTERIOR — ver §10.1. Aquí afirmé que el keyframe queda «para siempre, sin nadie que pueda limpiarlo». Es FALSO y lo retiro.** Lo limpia el siguiente apply de ese Action: `load_fcurve` borra **todos** los puntos y los recarga del dump (`bl_action.py:169-171`), y la poda elimina las curvas ausentes del dump (`:477-483`). El mantenedor lo describió correctamente. El defecto es que persiste **sin plazo definido**, no que sea permanente.

**La contradicción, exacta.** «Permanecer hasta que el usuario decida» tiene dos lecturas y sólo una es compatible con tus requisitos:

| Lectura | Frontera | Consecuencia |
| --- | --- | --- |
| **Acotada por selección** | El overlay vive mientras el hueso siga seleccionado | Sin fantasmas. El overlay está indexado y se limpia al deseleccionar. **Compatible** |
| **Sin acotar** | El overlay sobrevive a la deselección esperando una decisión futura | Es la rama `else` de `:1157` → **A-02** → viola «R1 sin fantasmas». **Incompatible** |

Tu propio preámbulo dice «si dejan de seleccionar, son limpiados automáticamente», lo que apunta a la lectura acotada. Pero DEC-02 tal como está redactado pide la otra.

**Resolución que propongo (DEC-02a′).** La «ventana de decisión» **es la selección misma**. Mientras el hueso esté seleccionado el overlay persiste indefinidamente — puedes moverte por el dope sheet, cambiar de frame, insertar o no — y el Cliente lo sigue. Al deseleccionar, R1 restaura siempre (D-02/03/04). Esto te da todo lo que describes sin reintroducir A-02, y **mantiene DEC-02a**: se reescribe §5.4 con el orden de §6.4, y la retención-hasta-push sigue diferida (D-05, FUT). No hay que implementar el grace-period.

**Necesito que confirmes cuál de las dos lecturas querías.**

---

### CT-02 · Retirar F1 rompe la única ruta que publica el Action al insertar un keyframe

**Lo que dices (preámbulo).** «Si insertas o eliminas keyframes en el host, también se transmiten las confirmaciones al cliente por medio de porcelain sin necesidad de que `Live Sync` de F1 esté activado. Esto es un comportamiento esperado e ideal.»

**Es cierto para el Object. Es condicional para el Action.** `handlers.py:297-310`:

```python
if is_live or node.state == UP:          # :297  el Object sí publica sin toggle
    porcelain.commit(...); porcelain.push(...)
    if is_live:                          # :309  ← AQUÍ
        push_animation_dependencies(node)
```

`push_animation_dependencies` **sólo se ejecuta con el toggle armado**. Y su propio docstring (`handlers.py:69-77`) explica por qué existe:

> «Inserting a keyframe reports the *Object* in depsgraph.updates, never the Action, and porcelain.commit only queues dependencies still in the ADDED state. An Action left in UP holding brand new keys therefore never reaches the server, so viewers never see the edit.»

El test del propio repo lo confirma — `tests/test_live_sync.py:792-796`, `test_animation_dependency_push`:

> «An **armed** push must reach the Action behind the datablock. porcelain.commit only queues dependencies still in ADDED, so an Action sitting in UP with brand new keyframes is never published on its own.»

Esto ya estaba registrado como **KI-08 / V-02**, y su mitigación registrada es literalmente *«armar el toggle»*.

**La contradicción.** Tu observación es correcta en el caso favorable (Action en ADDED, o con update propio en el depsgraph). Pero **quitar los toggles elimina la única mitigación de KI-08** y deja el fallo intermitente sin cobertura: el animador inserta un keyframe y el visor no lo ve. Eso choca de frente con tu condición «cuidado de que al quitarle soporte, no rompa lo que ya funciona».

**Condición obligatoria para retirar F1.** Descondicionar la llamada: `push_animation_dependencies(node)` debe ejecutarse en **toda** publicación del Host, no sólo en las armadas. Es un cambio de una línea, y **conservando intacta la lógica `stranded`** (`handlers.py:105-118`): el docstring advierte que forzar indiscriminadamente manda el nodo completo, `BlAction.load` reconstruye el Action y **destruye el keyframe temporal del visor** — el bug del scrubbing que ya se arregló una vez. No se toca eso.

Con esa línea cambiada, tu afirmación pasa a ser cierta **incondicionalmente**, y F1 se puede retirar sin pérdida. Sin ella, no.

---

### CT-03 · DEC-01 escala a R1 una capacidad que estaba diferida

**Lo que dices (DEC-01).** «Es importante que el usuario pueda tanto seleccionar un solo hueso, como varios, incluso seleccionar varias armaduras y a su vez seleccionar varios huesos.»

**Tu sospecha técnica es correcta.** Sólo se transmite la armadura activa:

- `_active_armature()` (`live_sync.py:483-490`) devuelve **únicamente** `bpy.context.active_object`.
- `_begin` (`:593-601`) toma todos los huesos seleccionados pero los marca con **un solo** `self.armature_uuid = armature.uuid`.
- `_update` (`:741-744`) resuelve cada hueso contra esa única armadura: `evaluated.pose.bones.get(bone_name)` → si es de otra armadura, `continue` silencioso.

Es decir: no es que «sólo se transporte la última armadura» por azar; es que **todas las demás se descartan en silencio**, y un hueso con nombre coincidente en otra armadura se direccionaría mal.

**La contradicción no es técnica, es de alcance.** Esto ya está registrado como **A-03** y confirmado empíricamente en **VE-06** («Selección simultánea de huesos de varias armaduras → conflicto de transmisión»). Y está **diferido a FUT** (TDD §14, línea 1631: «Multi-objeto · UUID por hueso (`bone.id_data.uuid`) en el protocolo») porque exige **cambiar el esquema de mensajes** — hoy `armature_uuid` es un campo plano por mensaje (§7.2).

Al decir «es importante», lo estás promoviendo a R1. Eso implica cambio de protocolo, y por tanto incompatibilidad entre un Host nuevo y un Cliente viejo.

**Opciones.**
- **a)** Mantener A-03 diferido. R1 documenta la limitación como known issue: *una armadura activa por stream*. Cero riesgo.
- **b)** Promover A-03 a R1. Requiere UUID por hueso en el protocolo, bump de versión de esquema y una entrada nueva en §7. Retrasa R1.

No decido esto por ti. **Es la única de las tres que añade trabajo de verdad.**

---

## 2 · Contradicciones fácticas (tus afirmaciones vs el fuente)

### CT-04 · «Se limpian al deseleccionar si no hubo inserción de keyframe» — está invertido

**Lo que dices (preámbulo).** «...y si dejan de seleccionar, son limpiados automáticamente si no hubo una inserción de keyframe.»

**Lo que hace el código.** `_update_selection` (`live_sync.py:656-662`) no mira si insertaste un keyframe. Compara **poses**:

```python
is_cancelled = True
if armature is not None:
    bone = armature.pose.bones.get(bone_name)
    if bone is not None:
        is_cancelled = matrices_equal(bone.matrix_basis, record["original"])
```

| Tu acción en el Host | `is_cancelled` | Qué pasa en el Cliente |
| --- | --- | --- |
| Seleccionar y **no mover** → deseleccionar | `True` | Se limpia ✅ — **esto es lo que probaste** |
| Mover, **confirmar R/G/S, no insertar keyframe** → deseleccionar | `False` | **No se limpia en ese momento**: queda el fantasma (**A-02**), que se elimina al siguiente apply de ese Action. Ver §10.1 |
| Mover y **cancelar** (Esc / clic derecho) → deseleccionar | `True` | Se limpia ✅ |

El criterio es **«¿cambió la pose?»**, no **«¿se insertó un keyframe?»**. El caso que describes como limpio — confirmar sin keyear — es precisamente el caso que **deja el fantasma**. Tu prueba de DEC-09 (seleccionar sin transformar) cae en la primera fila, y por eso la viste limpia.

Esto no invalida tu decisión: **refuerza** que A-02 hay que arreglarlo en R1, y es la evidencia empírica que faltaba para CT-01.

---

### CT-05 · DEC-09: el overlay no crea ningún Action — cero llamadas en todo `live_sync.py`

**Lo que dices (DEC-09).** «Creo que es falso decir que "no crea ninguna Acción" [...] en el cliente se crea un action y los keyframes.»

**Verificación exhaustiva.** Búsqueda de `actions.new`, `animation_data_create`, `animation_data.action =`, `bpy.data.actions` en `live_sync.py`: **ninguna coincidencia**. Las únicas dos creación de Action del addon están en la **replicación**:

| Fichero:línea | Llamada | Ruta |
| --- | --- | --- |
| `bl_types/bl_action.py:393` | `bpy.data.actions.new(data["name"])` | `BlAction.load` — aplica un nodo Action recibido |
| `bl_types/bl_action.py:253` | `datablock.animation_data_create()` | `load_animation_data` — enlace Action↔ID replicado |

Y `_get_action` (`live_sync.py:1017-1021`) es sólo lectura: devuelve `armature.animation_data.action` o `None`. Si es `None`, `_write_pose` (`:1229-1246`) toma la ruta de **manejo directo** y **no inserta ningún keyframe temporal** — emite el log `has no keyable Action ... driving '<hueso>' directly`.

**Lo que ves es real; la atribución no.** El Action que aparece en el Cliente llega por **porcelain**, replicando el Action que el Host ya tiene. Lo que el overlay crea son **FCurves nuevas para ese hueso dentro de un Action preexistente**. En el Dope Sheet eso se ve como «aparece el canal del hueso», que es fácil de leer como «se creó un Action».

**Discriminador empírico** (para que lo compruebes tú mismo, 30 segundos): mira el **outliner en modo Blender File → Actions**, o `len(bpy.data.actions)` en la consola del Cliente, antes y después de que el Host seleccione el hueso.
- Si el **conteo no cambia** → es el Action existente ganando curvas. La afirmación del SRS es literalmente correcta.
- Si el **conteo sube** → llegó por replicación, no por el overlay.
- Y si la armadura **realmente no tiene ningún Action**, no aparecerá keyframe temporal alguno: verás el log de manejo directo. Tu frase «el keyframe temporal junto con su action son creados al seleccionarse» no puede darse en ese caso.

**Consecuencia: DEC-09a se mantiene**, y la redacción «no crea ninguna Acción» es correcta **referida al overlay**. Propongo precisarla a: *«el overlay no crea datablocks Action; crea FCurves dentro del Action existente. Si no hay Action utilizable, maneja el hueso directamente sin keyframe temporal»*. Eso elimina la ambigüedad que te hizo dudar, sin cambiar comportamiento.

---

### CT-06 · DEC-10: tu duda se resuelve — las curvas las crea el addon, explícitamente

**Lo que preguntas.** «No estoy seguro si las curvas son creadas explicitamente por el codigo del addon o implicitamente por Blender cuando el keyframe temporal llega al dope sheet.»

**Respuesta verificada: explícitamente, y por necesidad.** `live_sync.py:1272-1275`:

```python
fcurve = fcurves.find(data_path, index=index)
if fcurve is None:
    fcurve = _new_fcurve(fcurves, data_path, index, edit.bone_name)   # → fcurves.new(...)  :944
    edit.created_curves.append((data_path, index))
```

Y el punto se inserta con `fcurve.keyframe_points.insert(frame, value, options={"FAST"})` (`:1296`). **`keyframe_points.insert` opera sobre una FCurve que ya existe: no puede crearla.** Blender sólo crearía la curva implícitamente si se usara `bone.keyframe_insert()`, que §3.6 prohíbe explícitamente por ser la ruta lenta.

Tus dos afirmaciones anteriores son compatibles, no contradictorias: **la creación es explícita del addon; la evaluación posterior es automática de Blender** (no hace falta asignar slot por curva). **DEC-10a confirmada**, y queda protegida la regla «no podar ninguna curva inventada mientras el temporal siga ahí» (X-01).

---

### CT-07 · DEC-12: tu lista de objetos tiene una propiedad mal atribuida

**Lo que dices.** «Para los objetos al parecer solo hay 4: `Object.hide_select`, **`LayerCollection.hide_viewport`**, `Object.hide_viewport`, `Object.hide_render`.»

`LayerCollection.hide_viewport` **no es una propiedad de Object** — y ya la habías listado correctamente como la nº 3 de colecciones. Es un duplicado por copia-pega. **Objetos: 3, no 4.**

**Tu lista de colecciones (7) es correcta y además amplía DD-03.** Contrastada contra el addon completo:

| Propiedad | ¿En el TDD (DD-03)? | ¿En el código? |
| --- | --- | --- |
| `LayerCollection.exclude` | Sí (con nombre de tipo erróneo, ver EM-02) | Ausente |
| `Collection.hide_select` | Sí | Ausente |
| `Collection.hide_viewport` | Sí | Ausente |
| `Collection.hide_render` | Sí | Ausente |
| `LayerCollection.hide_viewport` | **No** | Ausente |
| `LayerCollection.holdout` | **No** | **Ausente en todo el addon** |
| `LayerCollection.indirect_only` | **No** | **Ausente en todo el addon** |

`grep` de `holdout` / `indirect_only` en los 54 `.py` propios: sólo `use_stroke_holdout` / `use_fill_holdout` de Grease Pencil en `bl_material.py:570,572`, que no tienen nada que ver. **Tu enumeración añade tres switches reales que el TDD no contemplaba.** Los incorporo a DD-03.

**Omisión probable, y potencialmente importante.** El **ojo del outliner** (tecla `H`) no es `Object.hide_viewport` — ese es el **monitor** (ocultación global). El ojo es **por View Layer** y se consulta con `Object.hide_get()` / `hide_set()`. `grep` de `hide_get`/`hide_set` en el addon: **cero**. Si tu escena de prueba (`OcultoVista`) ocultó objetos con `H`, serializar los 3 booleanos **no los restaurará**. Lo registro como verificación **VP-05** en 5.2.0 LTS antes de afirmarlo como hecho, y añado la candidata a la lista de DD-03.

---

## 3 · Contradicciones de forma y trazabilidad

### CT-08 · DEC-13 responde a otra pregunta

En `Decisiones_SRS-v2.md:213`, **DEC-13 = «Tabla de pesos de §8.3: ¿normativa u orientativa?»** (recomendación: orientativa, DD-37). Tu respuesta habla de los toggles y de la publicación del Cliente, que es otro asunto.

No hay conflicto de fondo — al retirar F1 la tabla de pesos queda fuera de R1 y por tanto orientativa por defecto. **Pero necesito el «a» explícito** para poder cerrar la decisión sin inventarla.

### CT-09 · DEC-21 «c» es una opción que no existía

Oferté sólo **a** y **b**. Tu **c** («sustituir §1.1 por la identidad del producto pero mantener la atribución») es una síntesis nueva y **es válida** — no es contradicción, es una tercera vía mejor que las mías. La adopto. Encaja además con el `LICENSE` ya verificado, que **ya contiene** los dos avisos (Soilent 2026 + Swann Martinez/Slumber 2019-2026 upstream), así que §1.1 puede ser producto-primero sin perder crédito legal. Compatible con tu reformulación de DEC-06.

### CT-10 · Retirar F1 invalida afirmaciones estructurales de los documentos vigentes

No es una contradicción tuya interna: es el **impacto** de tu decisión, y hay que declararlo para que los documentos no queden mintiendo.

| Documento | Afirmación que deja de ser cierta |
| --- | --- |
| SRS §4 completo | F1 descrita como funcionalidad de R1 |
| SRS §6.5 | Recomienda **armar el toggle** — deja de existir |
| SRS §8.3 | Tabla de pesos por datablock armada — fuera de alcance |
| SRS §9.11 | KI-08 con mitigación «armar el toggle» → pasa a requerir arreglo (CT-02) |
| TDD §0.3 | «Las dos funcionalidades del SRS están implementadas y operan conforme al comportamiento esperado» |
| TDD §4.12, §4.7 | Toggle global y `is_live` como mecanismo vivo |
| TDD KI-08 | Mitigación registrada inválida |
| Tu premisa inicial | «El addon cumple el 95% del SRS» — **cambia el denominador** |

**Y una decisión que no tomaste: ¿«retirar soporte» significa dormant o borrado?** Mi recomendación, por tu propia condición de no romper nada:

1. Quitar de la UI el toggle global `Live Sync` y el armado por datablock (`SessionToggleLiveSync`, `operators.py:822`). `live_sync_nodes` queda permanentemente vacío → `is_live` siempre `False`.
2. **Conservar** el botón manual `SessionCommit` («Force server update», `operators.py:800`) — es porcelain puro de Multi-User, no es F1, y es tu válvula de escape. Hay que ponerle guard de Host (DD-02).
3. **Descondicionar `push_animation_dependencies`** (CT-02). Obligatorio.
4. Conservar la documentación de F1 en un anexo marcado *«retirado de R1 — recuperable para la PKU»*, como pediste.
5. `Pose Live Sync` queda como único «live sync» visible, lo que **resuelve por sí solo tu queja de nombre**: el canal rápido TCP se queda con el término.

Diff mínimo, cero pérdida de comportamiento, y el objetivo «transmisión inteligente sobre transmisión masiva de commits» se cumple mejor que antes.

---

## 4 · Errores míos que tus respuestas corrigen

### EM-01 · DEC-18: tu analogía de War Thunder no es «texto ajeno». Me equivoqué.

Escribí en `Decisiones_SRS-v2.md`, tabla del apéndice, líneas 651-661: **«Texto ajeno al proyecto. Sin relación con el addon»**. Y en la opción **a**: *«El texto de War Thunder se elimina»*.

Tú explicas ahora que es **tu propia analogía** para nombrar la actualización de internet posterior a la PKU: guía multiobjetivo, un host → múltiples clientes en redes distintas → **`Datalink TWS Update`**. Estaba ahí porque las notas provisionales no tenían otro sitio donde vivir.

**Mi clasificación era falsa, y mi opción «a» tal como la redacté habría borrado la justificación del nombre de un producto futuro.** Corrijo: el bloque **se traslada a `ROADMAP.md`** como rationale de naming de la fase post-PKU, junto con el roadmap (una sola copia, sin el duplicado `<pre>`). No se elimina. Corrijo también la entrada correspondiente de la Parte B.

### EM-02 · DD-03: el TDD usa un tipo que no existe y omite dos switches

- El TDD escribe **`ViewLayerCollection.exclude`**. El tipo real es **`bpy.types.LayerCollection`** — como tú lo listaste. Corrijo el nombre en §6.4.2 y en DD-03.
- El TDD describe la familia como `RESTRICT_VIEW_OFF` / `RESTRICT_RENDER_OFF` / `RESTRICT_SELECT_OFF`. Esos son **identificadores de icono del outliner**, no propiedades RNA. Tu enumeración a nivel de propiedad es la correcta y la adopto como norma.
- Faltaban `LayerCollection.hide_viewport`, `holdout` e `indirect_only` (CT-07). Se añaden.

---

## 5 · Lo que NO es contradicción: tus afirmaciones confirmadas por el código

Esto importa tanto como lo anterior — no todo lo que dijiste está en duda.

| Tu afirmación | Veredicto | Evidencia |
| --- | --- | --- |
| «El cliente sigue publicando» (DEC-13 i) | **Cierto.** Y `can_publish` **no** es el culpable: ya devuelve `False` si no eres Host | Tres rutas vivas sin guard: rama Scene `handlers.py:319-323`; `update_external_dependencies` `:57-66`; botón `SessionCommit` `operators.py:814-815` con `poll() → True`. **Ya estaban las tres nombradas en DD-02** |
| «Las texturas del host se cambiaban con `Live Sync` y los toggles OFF en ambos peers» (DEC-13 ii) | **Cierto, y tu observación es la confirmación empírica exacta de DEF-03** | `update_external_dependencies()` se llama en `handlers.py:333` **fuera de todo guard**, al final de cada batch, y filtra **sólo por propiedad** (`owner in [username, RP_COMMON]`), nunca por rol ni por toggle. Publica `Image`/`WindowsPath`/`PosixPath`. Por eso ocurre con todo apagado |
| «La selección multi-hueso funciona» (DEC-01/03) | **Cierto** | `_bones` es un dict por nombre (`live_sync.py:603-611`); `_update_selection` añade y retira huesos en caliente (`:635-710`). Protegido |
| Defaults al conectar: `Pose Live Sync` ON, `Live Sync` OFF en ambos peers | **Cierto** | `pose_live_sync` default `True`; `global_live_sync` default `False` |
| DEC-06: el sistema de permisos viene de Multi-User, `can_publish()` es nuestra implementación | **Correcto** | El docstring de `can_publish` cita `porcelain.assert_modification_rights` y el README 1.4 upstream, y explica la añadidura propia (Host-only sobre nodos `RP_COMMON`) |
| «El objetivo es transmisión inteligente, no transmisión masiva de commits» + retirar F1 | **Coherente** | F1 es precisamente el mecanismo de commit masivo continuo. Retirarlo acerca el código al objetivo |
| «Los clientes no pueden ni deben pushear nada» + «hay que arreglar que el cliente publica» | **Coherente** | Es un defecto contra la regla, no una contradicción de la regla |

Dos rutas adicionales de publicación están **inertes** y no explican tus bugs: `ContinuousActionPushTimer` (`timers.py:441`, nunca se instancia) y `AnnotationUpdates` (`timers.py:266-267`, se registra sólo en Blender **< 5.0.0**, o sea muerta en tus dos plataformas probadas, 5.2.0 LTS y 5.2.2). Se cierran igual en DD-02 porque 4.5.0 es el mínimo declarado.

---

## 6 · Lo que necesito de ti para emitir el SRS v2.0

Sólo cuatro cosas. Todo lo demás queda cerrado con tus 21 respuestas.

| # | Pregunta | Mi recomendación |
| --- | --- | --- |
| 1 | **CT-01**: ¿la retención del keyframe temporal está acotada por la selección, o debe sobrevivir a la deselección? | Acotada por selección (DEC-02a′). Sobrevivir a la deselección **es** A-02 |
| 2 | **CT-02 + CT-10**: ¿confirmas retirar F1 con la condición de descondicionar `push_animation_dependencies`, conservando el botón manual y la documentación en anexo? | Sí. Sin esa condición, retirar F1 rompe la llegada de keyframes al visor |
| 3 | **CT-03**: ¿multi-armadura simultánea entra en R1 (cambio de protocolo) o sigue diferida con la limitación documentada? | Diferida. Es lo único de todo el conjunto que añade trabajo real y retrasa R1 |
| 4 | **CT-08**: ¿confirmas «a» (orientativa / fuera de R1) para la tabla de pesos de §8.3? | Sí, queda moot al retirar F1 |

## 7 · Impacto en los entregables (ya planificado, pendiente de tus 4 respuestas)

- **`SRS.md` v2.0** — identidad de producto en §1.1 (DEC-21c), atribución conservada; F1 marcada como retirada de R1 con anexo recuperable; §5.4 reescrita según la respuesta 1; DEC-09 y DEC-10 precisadas (CT-05/06); pseudocódigo marcado ilustrativo con el comportamiento descrito normativo (DEC-20); apéndice 629-737 retirado, rescatando antes la confirmación de INV-3 de la línea 722; «Playback» → «Playblast» en las 4 líneas de `repo/SRS.md`.
- **`ROADMAP.md`** — nuevo. Roadmap sin duplicar + **tu analogía TWS/datalink como rationale de `Datalink TWS Update`** (EM-01).
- **`TDD-PLAYBLAST-001.md`** — §0.3 y KI-08 reescritos por el retiro de F1; DD-03 ampliada con los 3 switches de CT-07 y el nombre de tipo corregido (EM-02); VP-05 añadida; §14 según la respuesta 3; checkbox de §16.2 marcado.
- **`Decisiones_SRS-v2.md`** — corregidas DEC-18 (EM-01) y la entrada de la Parte B sobre el texto de War Thunder; registradas DEC-21c y las respuestas con salvedades.
- **`repo/README.MD`** — lo borras tú (DEC-17a). No lo toco.
---

## 8 · Resoluciones recibidas (ronda 2) — prevalecen sobre las recomendaciones de §6

| Pregunta | Tu respuesta | Efecto |
| --- | --- | --- |
| CT-01 | **Acotada por selección** | DEC-02a′ adoptada. §5.4 se reescribe con el orden de §6.4; la ventana de decisión es la selección; al deseleccionar R1 restaura siempre (D-02/03/04). A-02 se corrige. Grace-period D-05 sigue FUT |
| CT-02 | **«Más que retirar, dejar de darle soporte»**, porque retirar F1 del todo podría romper el comportamiento actual y esperado | **F1 queda FUERA DE SOPORTE, no retirada.** Código y UI intactos. Sin cambios de comportamiento. Ver §8.1 |
| CT-03 | **Entra en R1** | A-03 se promueve de FUT a R1. Ver §8.2 — es más barato de lo previsto |
| CT-08 | «No entendí» → tras reexplicar: **a) Orientativa** | DEC-13 cerrada como orientativa (DD-37). La tabla de §8 punto 3 es consejo de uso; no se escribe ningún filtro por peso |

### 8.1 · F1 «fuera de soporte» ≠ F1 retirada — corrección de CT-02 y CT-10

Tu corrección es mejor que mi propuesta, y anula la parte destructiva de CT-10. Queda así:

| Aspecto | Disposición |
| --- | --- |
| Código de F1 (`SessionToggleLiveSync`, `live_sync_nodes`, ramas `is_live`, `draw_commit_control`) | **Se conserva tal cual. No se toca ni una línea** |
| UI del toggle `Live Sync` | **Sigue visible y utilizable.** Quitarlo sería un cambio de comportamiento |
| `push_animation_dependencies` (`handlers.py:309`) | **NO se descondiciona ahora.** Hacerlo sería cambiar una ruta que declaras funcionando sin fallo medido, contra tu regla permanente |
| SRS §4 (F1) | Se marca **«implementado; fuera de soporte en R1»**: no es requisito de la release, no se garantiza, no se mantiene, no se arregla |
| SRS §6.5 y §8.3 | Se conservan como están |
| Documentación de F1 | Se conserva completa, como pediste, con la nota de alcance |
| TDD §0.3 | Se ajusta a «F2 conforma el alcance de R1; F1 implementada y fuera de soporte» |
| KI-08 | **Sigue abierta**, con su mitigación registrada intacta |

**Consecuencia que debes conocer, y que no es una contradicción tuya sino un residuo de la decisión.** KI-08 dice: con el toggle desarmado, un Action que se queda en estado `UP` con keyframes nuevos puede no publicarse nunca. Su mitigación registrada es *armar el toggle*. Como tus defaults son `Live Sync` OFF en ambos peers y F1 queda fuera de soporte, **la mitigación de un defecto abierto consiste en usar una función sin soporte**. Es una posición coherente y documentable, pero es un residuo real.

Para no decidir a ciegas, registro una medición (**VP-08**, no bloqueante): con ambos toggles OFF, insertar un keyframe en un hueso cuyo Action ya esté en `UP` y comprobar si llega al Cliente. Si llega siempre, KI-08 se cierra como no reproducible. Si falla, se aplica el descondicionado de una línea **con evidencia medida**, que es exactamente la condición que tu regla permanente exige. Hasta entonces, cero cambios.

### 8.2 · CT-03 en R1: el receptor ya es multi-armadura. No hay cambio de protocolo

Verificado después de tu respuesta, y **reduce mucho el coste** frente a lo que decía el TDD (§14 lo listaba como «UUID por hueso en el protocolo», implicando ruptura de esquema):

| Capa | Estado real | Referencia |
| --- | --- | --- |
| Formato del mensaje | **Ya lleva `armature_uuid` en cada mensaje, por hueso.** No es un campo global de sesión | `live_sync.py:622`, `:667`, `:703`, `:777`, `:814` |
| Índice del Cliente | **Ya es multi-armadura**: `_edits` se indexa por `(armature_uuid, bone_name)` | `live_sync.py:979` |
| Resolución del Cliente | **Ya cachea por UUID**, una entrada por armadura | `_resolve_armature`, `:988-1014` |
| Emisor (Host) | **Aquí está todo el defecto**: colapsa a la armadura activa | `_active_armature` `:483-490`; `_begin` `:600-601`; `_update` `:741-744` |

**Conclusión: no hace falta cambiar el esquema, ni bumpear versión, ni romper compatibilidad Host-nuevo/Cliente-viejo.** El campo ya existe y ya es por hueso; el Host simplemente lo rellena mal. El arreglo es **sólo del lado emisor**:

1. Agrupar los huesos seleccionados por su **propia** armadura (`bone.id_data`) en lugar de por `context.active_object`.
2. Rellenar `armature_uuid` por hueso con el UUID de su armadura dueña.
3. En `_update`, resolver cada hueso contra el pose evaluado de **su** armadura (cache de evaluados por armadura y por tick).
4. `_update_selection` y `_finish`: idem, por armadura.
5. El Cliente **no se modifica**.

Verificaciones previas, porque no afirmo API no comprobada: **VP-06** — `PoseBone.id_data` devuelve el **Object** dueño (no el `Armature`), que es lo que `_resolve_armature` espera: comprueba `armature.type != "ARMATURE"` (`:1011`), y `.type` es atributo de Object. **VP-07** — `context.selected_pose_bones` abarca huesos de varias armaduras en Pose Mode multi-objeto. Si VP-07 fallara, el agrupamiento se haría recorriendo los objetos en modo POSE.

A-03 pasa a R1 con este alcance acotado. VE-06 queda como su repro.

### 8.3 · DEC-13 reexplicada (la pregunté mal)

No tiene nada que ver con los toggles ni con la publicación del Cliente. Es una tabla del SRS, en **§8 «Consideraciones de rendimiento», punto 3** (yo la abrevié «§8.3», y por eso no la encontraste). Dice literalmente:

> «**Filtrado de data blocks para el Toggle Global de Live Sync**: Cuando se hace commit/push constante, NO enviar data blocks pesados como `mesh`, `image`, `volume` en cada cambio. Priorizar data blocks ligeros y relevantes para animación *(aunque en realidad el toggle es el que le permite al usuario elegir)*»

Y debajo, una tabla de 9 filas con la columna **«¿Conviene Live Sync?»**: `object`, `scene`, `camera`, `armature`, `action`, `material` → ✅ Sí; `mesh`, `image`, `volume` → ❌ No.

**La pregunta es sólo esta: ¿esa tabla es un consejo o una prohibición?**

- **a) Orientativa** — es una recomendación de uso. El addon **no** bloquea nada: el usuario arma lo que quiera, incluidos `mesh` e `image`. Es lo que el código hace hoy (no existe ningún filtro por peso) y lo que el propio paréntesis del SRS admite.
- **b) Normativa** — el addon **debe impedir** armar `mesh`, `image` y `volume`. Habría que escribir ese filtro, y le quitaría al usuario la elección que el SRS dice que tiene.

Se contradice a media frase, y por eso había que decidir. Con F1 fuera de soporte, **a** es además la única opción que no exige tocar código.

**Resolución: a) Orientativa.** DEC-13 cerrada. La tabla se conserva en el SRS marcada explícitamente como recomendación de uso, no como restricción, y se corrige el paréntesis contradictorio. No se implementa ningún filtro por peso. Confirma DD-37.

---

## 9 · Estado: los cuatro bloqueos cerrados

| Bloqueo | Resolución final |
| --- | --- |
| CT-01 | Retención **acotada por selección** (DEC-02a′) |
| CT-02 / CT-10 | F1 **fuera de soporte**, código y UI **intactos**; KI-08 sigue abierta con VP-08 como medición |
| CT-03 | Multi-armadura **entra en R1**, arreglo sólo del emisor, sin cambio de protocolo (VP-06/VP-07) |
| CT-08 | DEC-13 **orientativa** |

Con esto las 21 decisiones están completas y sin ambigüedad. Procedo a emitir `SRS.md` v2.0, `ROADMAP.md` y las correcciones del TDD.

---

## 10 · Ronda 3 — retractación, reclasificación y una respuesta técnica

El mantenedor impugnó CT-01, aclaró CT-04 y preguntó por CT-06. Tenía razón en lo esencial.

### 10.1 RETRACTACIÓN FACTUAL — los fantasmas NO son permanentes

**Lo que afirmé, falso.** «El punto insertado y las curvas inventadas quedan en el Action del Cliente para siempre, sin nadie que pueda limpiarlos.»

**Lo que dijo el mantenedor, correcto.** «El keyframe no queda huérfano permanentemente: son podados cuando actualizas un keyframe en el host, ya sea si eliminas o insertas keyframes.»

**Verificado en el fuente.** Cuando el Host inserta o elimina cualquier keyframe **de ese mismo Action**, el Action se commitea, se pushea y el Cliente ejecuta `BlAction.load`. Ahí ocurren dos cosas, y entre las dos limpian el fantasma entero:

| Caso | Mecanismo | Referencia |
| --- | --- | --- |
| Curva que el overlay **inventó** (el Host nunca la keyeó, así que no viene en el dump) | Se elimina la curva completa: `channelbag.fcurves.remove(stale_curve)` para toda curva cuya `(data_path, array_index)` no esté en `dumped_keys` | `bl_action.py:477-483` |
| Curva **legítima** donde el overlay añadió o movió un punto | `load_fcurve` **borra todos los puntos** y los recarga del dump: `for i in range(len(keyframe_points)): keyframe_points.remove(keyframe_points[0], fast=True)` | `bl_action.py:169-171` |

El propio comentario del código describe el fenómeno con precisión: la curva que el overlay tuvo que inventar «would survive the reload» **si no existiera esa poda**. Es decir: **la poda es el mecanismo de limpieza**, no un defecto colateral.

**Corrección del alcance del defecto A-02.** El fantasma:

- **Sí** sobrevive a `_on_end`, a `cleanup()` y a `shutdown()` — ninguna de esas rutas lo alcanza.
- **No** sobrevive al siguiente apply de ese Action.
- Por tanto persiste **sin plazo definido**, no para siempre. Si el Host no vuelve a tocar ese Action, el visor lo muestra durante el resto de la sesión; y si el Cliente guarda el `.blend` antes de ese apply, se escribe a disco.

A-02 sigue siendo un defecto, porque «R1 sin keyframes fantasma» significa *ninguno*, no *ninguno al final*. Pero la gravedad que le atribuí estaba inflada por una premisa falsa. **Corregido en el SRS §5.4 y en §2 de este informe.**

### 10.2 CT-01 RECLASIFICADA — tus tres principios sí son complementarios

**Tenías razón.** «R1 sin keyframes fantasma», «insertar keyframe = intención de conservar la pose» y «el temporal permanece hasta que el usuario decida» **no se contradicen entre sí**. Los tres se satisfacen a la vez. Presentarlo como contradicción lógica fue un error de exposición mío.

**Lo que sí hay, y es mucho más pequeño: una frontera de nombre.** En el código no existen dos entidades distintas. «Keyframe temporal» y «keyframe fantasma» son **el mismo punto de la misma curva F**. Lo único que cambia es cuándo se mira:

| Momento | El mismo punto se llama | ¿Legítimo? |
| --- | --- | --- |
| Hueso seleccionado, Host editando | **Keyframe temporal** | Sí, es la característica |
| Hueso seleccionado, Host ya confirmó, aún no decide | **Keyframe temporal** | Sí — y por eso puede esperar todo lo que quiera |
| Hueso **deseleccionado** tras confirmar sin keyear | **Keyframe fantasma** (A-02) | No: R1 pide que no exista |

Nada del dato cambia al deseleccionar. Cambia la etiqueta. De ahí que las dos frases operativas sean:

- «R1 sin fantasmas» → **restaurar al deseleccionar**.
- «Permanece hasta que decida» → **permanece mientras esté seleccionado**.

**Son la misma regla dicha por sus dos extremos.** Compatibles, complementarias, y es exactamente la lectura acotada que elegiste. No había que deliberar nada: había que escribirlo sin ambigüedad, que es lo que hace §5.4 del SRS v2.0.

**Nota práctica que sí conviene tener presente**: para trabajar en el Dope Sheet **no hace falta deseleccionar el hueso** — el Dope Sheet muestra los canales de los huesos seleccionados. Así que la ventana de decisión que describiste cabe entera dentro de la selección. Si en algún momento necesitas deseleccionar para decidir después, ahí la regla de R1 limpia; eso no es un fallo, es la frontera.

**Reclasificación: CT-01 pasa de «contradicción crítica» a «ambigüedad de redacción, resuelta».** La única contradicción real de todo el conjunto que sobrevive a esta ronda es la de alcance (CT-03, multi-armadura de FUT a R1), y ya está resuelta.

### 10.3 Lo que tu aclaración SÍ destapó — y es importante

Tu descripción del comportamiento actual demuestra que **la poda incondicional está haciendo trabajo útil del que dependes**. Eso choca con la forma naive de implementar X-01:

- X-01 protege la invención de curvas: **no podar con overlay vivo**, y podar después de la invalidación **acotado por procedencia** (solo curvas que el overlay creó).
- Hoy la poda es **incondicional**: borra toda curva ausente del dump, sin preguntar procedencia. Por eso limpia tu fantasma aunque nadie sepa quién creó la curva.
- Pero en tu escenario exacto, `_on_end` con `is_cancelled=False` ejecuta `edit.created_curves.clear()` en **`live_sync.py:1157`**: **la procedencia se destruye**.
- **Consecuencia**: si se implanta la poda acotada por procedencia capturando el registro solo en `invalidate_overlays` —que es lo que §10.8 del TDD prescribe hoy—, en tu escenario no habría registro que consultar, la curva inventada **no se podaría**, y **tu limpieza actual dejaría de funcionar**.

**Requisito añadido a X-01 / §10.8**: la captura de procedencia debe cubrir **todas** las rutas de desmontaje, no solo la invalidación — `_on_end` (ambas ramas), `cleanup()`, el cambio de frame en `_on_update` y `invalidate_overlays`. Sin eso, la poda acotada es una regresión sobre un comportamiento que ya funciona, justo lo que tu regla permanente prohíbe.

En R1 esto queda en gran parte cubierto porque se restaura al deseleccionar y no hay fantasma que limpiar; pero la ruta de invalidación sigue viva, y la PKU dependerá de ello. Registrado en el TDD.

### 10.4 CT-06 — qué diferencia hay entre que la curva la cree el addon o Blender

**En el resultado, ninguna.** La curva F es el mismo datablock, con los mismos campos, y Blender la evalúa igual. No hay «curvas del addon» frente a «curvas de Blender» dentro del `.blend`. Tu intuición de que Blender la evalúa sola es correcta.

**La diferencia está en el coste, el control y el deshacer.** Solo hay dos formas de poner un keyframe en un canal:

| Vía | Quién crea la curva | Coste |
| --- | --- | --- |
| `bone.keyframe_insert(data_path=..., frame=...)` | **Blender**, implícitamente | Ruta lenta: pasa por el sistema de animación de RNA, recalcula tangentes/handles, marca el depsgraph. **No tiene opción `FAST`** |
| `fcurves.new(...)` + `fcurve.keyframe_points.insert(frame, value, options={'FAST'})` | **El addon**, explícitamente | Ruta rápida. `FAST` omite el recálculo de handles |

**¿Es absolutamente necesario que las cree el addon? No por sí mismo: lo es *dado* §3.6.** La cadena es:

1. `keyframe_points` es una colección **sobre** una curva F. No se puede insertar un punto en una curva que no existe.
2. La opción `FAST` **solo existe en `keyframe_points.insert`**, no en `keyframe_insert`.
3. §3.6 exige `FAST` y prohíbe `bone.keyframe_insert()` precisamente por el coste.
4. Por tanto: para usar la vía rápida hay que tener la curva antes, y si no existe, **alguien tiene que crearla**. Ese alguien es el addon.

Si se relajara §3.6 y se aceptara `bone.keyframe_insert()`, Blender crearía las curvas y `_new_fcurve` sería innecesario — pero se perdería la vía rápida, que es lo que hace viable el overlay a 60 Hz sobre un rig de ~500 huesos sin lag. **Es consecuencia de una decisión que ya tomaste, no una imposición nueva.**

Dos ventajas adicionales de crearla explícitamente, ambas ya en uso:

- **Procedencia**: el addon sabe que la creó él y la anota, así que puede deshacer exactamente eso y nada más. Si la creara Blender implícitamente, habría que comparar antes/después para adivinar qué apareció, sin poder distinguirlo de una curva legítima del animador. Es justo el registro que §10.3 necesita.
- **Precisión**: el addon escribe la ruta de datos, el índice y el grupo exactos que quiere. `keyframe_insert` los deriva del contexto y puede keyear más canales de los deseados.

**Y lo más importante: DEC-10a no cambia ni una línea de código.** Solo escribe como requisito lo que ya ocurre, para que una futura «limpieza» no borre la invención de curvas creyendo que mejora algo. Tu objeción de entonces —«no sé qué quieres arreglar si el addon ya funciona bien al insertar keyframes»— era correcta, y esta decisión no la contradice: es **protectiva**, no correctiva.

---

## 11 · Ronda 4 — puntos abiertos del SRS v2.0

Revisión del SRS emitido buscando ambigüedades reales. Tres correcciones propias ya aplicadas y tres puntos que requieren criterio del mantenedor.

### 11.1 Correcciones propias aplicadas

| # | Qué estaba mal | Corrección |
| --- | --- | --- |
| 1 | **D-06 del TDD contradice al SRS §5.11.** D-06 prescribía «cierre y reapertura al cambiar el UUID activo», que hace correcto el caso de una armadura a la vez pero cancela los streams de las demás — justo lo que §5.11 punto 5 prohíbe | D-06 revisada: agrupamiento real por armadura dueña (`id_data`), el cambio de armadura activa no cierra nada |
| 2 | **§17.K.2 decía que A-03 se promovió a R1.** Falso: A-03 ya era R1 bajo D-06. Lo que estaba diferido era la *capacidad multi-objeto simultáneo* | Precisión de trazabilidad añadida |
| 3 | **SRS §6.2/§6.3 llamaba «Porcelain / F1» a una sola columna.** Son dos rutas de código distintas: con el toggle desarmado publica el estado «modificado» (vía heredada); con el toggle armado publica además el armado continuo | Columna renombrada a «Porcelain (vía normal)» y distinción explicada en §6.1 |

### 11.2 ABIERTO · quitar los fantasmas desenmascara A-01

**Hallazgo verificado, no especulativo.** `interactive_transform_active()` (`live_sync.py:126-163`) toma `wm.operators[-1]` y comprueba su identidad, pero **nunca comprueba si el operador sigue ejecutándose**. `wm.operators` es historial acumulativo, así que un transform ya confirmado sigue en el tope y `on_scene_update` retorna prematuramente (`handlers.py:170-174`): **A-01**.

**La interacción que nadie había registrado:**

| Situación | Qué ve el Cliente tras confirmar + keyear + deseleccionar |
| --- | --- |
| **Hoy** (retención activa) | El overlay se **retiene**, así que el Cliente sigue mostrando la pose editada. **La retención enmascara A-01**: el push no llega, pero nadie lo nota |
| **R1** (D-02/03/04 restauran al deseleccionar) | El overlay se restaura → el Cliente muestra la pose **antigua**. Si A-01 sigue bloqueando el push, la pose antigua se queda **un tiempo indefinido**, no un parpadeo |

Es decir: **el fantasma era la máscara del otro defecto.** Al eliminarlo en R1, A-01 puede pasar de invisible a visible.

**Exposición real, acotada.** En el flujo normal del mantenedor (confirmar → pulsar `I` → deseleccionar) **no aparece**: pulsar `I` pone `anim.keyframe_insert` en el tope y destapa el gate. Aparece con **auto-key activado** (el keyframe se inserta dentro del propio operador de transform) o con **ediciones exclusivas de panel**. D-28 se difirió a la PKU con el rationale «atiende principalmente el auto-keying, que el mantenedor no usa; prioridad a defectos con síntoma visible». **Ese rationale pierde fuerza al desaparecer la máscara.**

**Opciones.** (a) Mantener D-28 en la PKU y registrar KI-01 con su severidad real —no «parpadeo», sino pose obsoleta indefinida en esos dos casos—. (b) Traer el fix de D-28 a R1: ya está diseñado en TDD §12.4, son ~15 líneas en dos ficheros (`transform_in_progress()` por recencia de movimiento + una reinvocación única del handler al abrirse el gate), y **preserva intacto el rationale anti-congelación** del gate durante el arrastre real.

### 11.3 ABIERTO · la política de adopción no está en el SRS

§2.3 del SRS describe los tres modos de incorporación pero **no dice qué pasa cuando un datablock local coincide en nombre con uno del Host**. Ese comportamiento ya está decidido en el TDD §9.2 (D-39b: pase de adopción único al conectar, emparejamiento por `(tipo, nombre)` sobre datablocks no reclamados, estampado del UUID del Host, **con informe «X adoptados, Y creados, Z renombrados»**; D-39c extiende la ruta a Colecciones y Actions; D-43 estampado obligatorio). Es comportamiento **visible para el usuario**, y por tanto pertenece al SRS, no solo al TDD. No es una decisión nueva: es propagar una ya tomada.

### 11.4 ABIERTO · físicas del Cliente frente al overlay

§3.8 permite al Cliente activar y desactivar físicas de terceros (Wiggle Bones) para evaluar su resultado, y prohíbe commitear ese resultado. **No dice qué ve el revisor en un hueso que tiene físicas Y que el Host está editando.** Las físicas se evalúan después de la animación, así que pueden sobrescribir visualmente la pose del keyframe temporal: el revisor podría no ver la edición del Host en esos huesos. Hace falta fijar el comportamiento esperado.

### 11.5 Nota informativa · §8.2 no se cumple hoy

El SRS fija 60 Hz como requisito. El vaciado real del canal es **~10 Hz** (`accept()` con timeout 0.1 s, `live_sync.py:270`), registrado como **P-01** y corregible en R1 vía D-10. Es correcto que el SRS declare el requisito y no el estado; se anota para que no se lea como una descripción del comportamiento actual.

### 11.6 Ronda 5 — respuestas recibidas

**Físicas: RESUELTO, y mi planteamiento estaba mal.** Pregunté «¿qué debe ver el revisor si las físicas sobrescriben la pose del Host?». La premisa era incorrecta. El mantenedor explicó el funcionamiento vanilla:

- Físicas activadas en el **mismo hueso que se transforma** → flickering, porque la física interfiere con la posición buscada. **Ocurre sin el addon.**
- Padre sin físicas + hijo con físicas **y con keyframes** → al mover el padre, el hijo combina correctamente lo que dicen los keyframes con lo que dice la física.
- **«Ese mismo principio hay que aprovechar con el keyframe temporal: en teoría no hay conflicto porque las físicas actúan sobre los keyframes ya insertados.»**

Las físicas **se componen** con la animación, no la sustituyen. Como el overlay escribe un keyframe real en el Action existente, la simulación lo toma como objetivo igual que un keyframe confirmado. **No hace falta ningún mecanismo especial ni decisión nueva.** Escrito en SRS §3.8 y §9.15, con el flickering de vanilla registrado como interacción de terceros, no como defecto del producto.

**PKU: visión registrada.** «Herramienta consolidada y no un bug»: control total desde la UI, mejor control de la generación, y activar/desactivar el modo. Trasladado a `ROADMAP.md` §3.1.1 con el repro exacto que aportó. Coincide con el repro ya registrado en TDD §6.2.

**A-01: sigue abierto.** La respuesta trató de la generación de fantasmas, no del gate de publicación. Son dos cosas distintas y la pregunta quedó mal enfocada por mi parte; se reformula en §11.7.

**Adopción: se pidió el recordatorio.** Contenido en §11.8.

### 11.7 A-01 reformulado — no va de fantasmas

Son dos defectos independientes que hoy se tapan mutuamente:

| | A-02 · fantasma | A-01 · gate de publicación |
| --- | --- | --- |
| Qué es | El Cliente **conserva** un keyframe temporal que nadie confirmó con keyframe | El Host **no publica** el cambio confirmado porque `wm.operators[-1]` sigue siendo el transform ya finalizado |
| Dónde | `live_sync.py:1148-1163` | `handlers.py:170-174` + `live_sync.py:126-163` |
| En R1 | **Se corrige** (D-02/03/04) | **Diferido a la PKU** (D-28) |

**La interacción.** Hoy, si el Host inserta un keyframe y A-01 bloquea su publicación, el Cliente **sigue mostrando la pose editada** porque el overlay se retiene: el fantasma tapa el fallo. Al corregir A-02 en R1, el overlay se restaura al deseleccionar y ya no tapa nada: si el push sigue bloqueado, el Cliente se queda con la **pose antigua**.

**Cuándo se nota y cuándo no.** En el flujo normal del mantenedor —confirmar, pulsar `I`, deseleccionar— **no se nota**: pulsar `I` coloca `anim.keyframe_insert` en el tope del historial y abre el gate. Se nota con **auto-key activado** (el keyframe se inserta dentro del propio operador de transform, que sigue en el tope) o con **ediciones hechas solo desde el panel**. El mantenedor no usa auto-key, y por eso D-28 se difirió con el rationale «prioridad a defectos con síntoma visible». **Ese rationale se debilita al desaparecer la máscara.**

**Opciones.** (a) Traer el fix de D-28 a R1: ~15 líneas ya diseñadas en TDD §12.4, preservando intacto el gate durante el arrastre real. (b) Dejarlo en la PKU y registrar KI-01 con su severidad real —pose obsoleta indefinida en esos dos casos, no «parpadeo breve»—. (c) Medirlo antes de decidir.

### 11.8 Adopción — lo ya decidido en el TDD §9.2 y cómo afecta

Todo esto está **aprobado y en R1**. No es una propuesta nueva; la pregunta es solo si se propaga al SRS.

| ID | Qué se decidió | Cómo afecta al usuario |
| --- | --- | --- |
| **D-39** | El **UUID es la única identidad** entre peers. El nombre nunca decide identidad | Elimina el desdoblamiento `.001` (DEF-02). Dos objetos con el mismo nombre dejan de fusionarse o duplicarse por azar |
| **D-39b** | **Un único pase de adopción al conectar**, con informe «X adoptados, Y creados, Z renombrados». Empareja por `(tipo, nombre)` **solo sobre datablocks no reclamados**, estampa el UUID del Host y **actualiza en lugar de recrear**. El Cliente **no estampa UUIDs propios antes** de la adopción. El Host puede emitir un manifiesto de identidad (nombre+tipo+huella → UUID) | Es lo que **elimina la necesidad de pasarse el `.blend` por Discord o Drive**. Conectas desde tu propio archivo y lo que coincide se adopta, no se duplica. El informe te dice qué pasó. Es una **heurística única y visible de onboarding**, no una regla de identidad permanente |
| **D-39c** | Colecciones y Actions pasan por la **misma ruta** de adopción que los Objetos | Corrige las colecciones `.001`, las Actions `.001/.002/.003` y la pérdida de flags de colección. Hoy el fallback por nombre solo cubría Objetos y sus datos |
| **D-39d** | **Guard estructural O(1)**: recuentos ya almacenados (nº de vértices, nombres de huesos) + huella de las primeras 32 coordenadas de vértice. Una vez por datablock al conectar | **Impide fusionar homónimos no relacionados**: tu «Cube» local no se convierte en el «Cube» del Host si son mallas distintas. Coste en milisegundos, cero bytes extra en el canal de alta frecuencia |
| **D-39e** | Se **rechaza** como prescripción el flujo «hostear, guardar, copiar después» | La transferencia por canal externo es fricción, y peor con internet. Coherente con la filosofía sin fricción |
| **D-43** | Estampado de UUID **obligatorio** tras la adopción. Dependencias de fichero por **hash de contenido** | `WindowsPath` no admite estampado, de ahí el hash. Evita la carrera de cache y el eco de commits |
| **DD-22** | Aplicación en **orden topológico**: padres antes que hijos | Hoy se cargan hijos antes que padres y funciona «de milagro» por el fallback de nombre |
| **DD-33** | **Prohibido crear objetos orphanados**: todo datablock creado queda vinculado y con su animación, o no se crea | Un orphanado sin Action usado como parent produce desdoblamiento silencioso (`rig.001`) |
| **DD-36** | Resolución por **nombre exacto**, sin normalizar espacios | Existe `'Eyes '` con espacio final; normalizar rompería la resolución |

**Por qué pertenece al SRS.** D-39b produce un **informe visible para el usuario** y determina si su contenido local se conserva, se adopta o se renombra. Eso es comportamiento observable, no detalle de implementación. Hoy §2.3 del SRS describe los tres modos de incorporación pero **no dice qué pasa cuando un nombre coincide**, que es justo la situación del modo «escena poblada». Sin esa cláusula, el SRS no tiene criterio de aceptación para el caso que más fricción eliminaba.

**Qué se añadiría a §2.3** (cuatro líneas, sin decisión nueva): el pase de adopción único con su informe, el guard estructural que impide fusionar homónimos no relacionados, la resolución por nombre exacto, y la regla de que tras la adopción la identidad es solo UUID.

### 11.9 Resoluciones de la ronda 5 — ambos puntos cerrados

| Punto | Decisión | Aplicado en |
| --- | --- | --- |
| **Adopción** | **Sí, propagar al SRS.** Tras el recordatorio de §11.8, aprobado | `SRS.md` §2.3 puntos 5-11; changelog entrada 27. TDD §17.K.8 |
| **A-01 / gate** | **Traer el fix a R1.** D-28 se desdobla: **D-28a** (gate) → R1; **D-28b** (auto-key como capacidad soportada) → PKU | `SRS.md` **§6.6** nueva, requisito normativo; TDD §12.4 promovido, D-28 desdoblada, KI-02 deja de ser known issue, fase **9b** en el orden de trabajo (después de la fase 8) |
| **Físicas** | Resuelto por aclaración del mantenedor: se componen, no compiten | `SRS.md` §3.8 y §9.15; TDD §17.K.8 |
| **Visión de la PKU** | Registrada como requisito de la fase | `ROADMAP.md` §3.1.1 |

**Secuencia crítica que no debe perderse**: D-28a se implementa **después** de eliminar los fantasmas. Es esa eliminación la que desenmascara A-01; hacerlo al revés dejaría una ventana en la que el revisor ve la pose antigua.

### 11.10 Estado del SRS v2.0

**No queda ningún punto abierto que requiera criterio del mantenedor.** Los cinco pendientes de verificación (VP-05…VP-08 y VP-01…VP-04) son comprobaciones técnicas contra Blender, no decisiones. El único trámite pendiente es la retirada de `README.MD` del repositorio, que ejecuta el mantenedor (DEC-17a).
