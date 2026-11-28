# Checklist de implementación — True Level: Playblast 1.0.0

**Versión 1.7 · 2026-11-25 · Código de referencia: `0a0e511` (fase 1 aplicada y verificada) · línea base `r1-base` = `f00d655` · inicio de fase `fase-01-inicio` = `5e05db9`**

---

## 0. Cómo leer este documento

Reúne **todo** lo que está implementado y todo lo que falta, cruzando el SRS v2.1.1, el TDD v4.7, el mapa de arquitectura, el atlas de UI y el código del repositorio. Cada fila lleva su identificador normativo y la evidencia que la sostiene.

### 0.1 Leyenda de estado

| Marca | Significado |
| --- | --- |
| ✅ **Hecho** | Implementado y verificado en el código |
| 🛡️ **Protegido** | Funciona y **no se toca**. Cambiarlo sería una regresión |
| 🟡 **Parcial** | Implementado, pero incompleto o con defecto conocido |
| ❌ **Falta** | Requerido por R1 y **no implementado** |
| ⛔ **Sin soporte** | F1: se conserva intacto, no se mantiene, sus defectos no se corrigen |
| ⚪ **Aceptado** | Known issue asumido para R1; no se corrige |
| 🔍 **Verificar** | Pendiente de medición o comprobación en Blender, no de decisión |
| 🔵 **PKU** | Posterior a R1 — `Phantom Keyframe Update` |
| 🟣 **FUT** | Posterior a PKU — `Datalink TWS Update` |
| 📄 **Doc** | Trabajo de documentación o proceso, no de código |

### 0.2 De dónde sale cada afirmación

- **Verificado en código**: se cita `archivo:línea` del repositorio en `f00d655`.
- **Registrado en TDD**: se cita la sección. Los hallazgos de §17.J se verificaron contra el código en su momento.
- **Decisión del mantenedor**: se cita el ID `D-xx` / `DD-xx`.

> **Advertencia de alcance.** «Hecho» significa *presente en el código*, no *probado en producción*. Las verificaciones `VP` (§15) son las que convierten «hecho» en «validado». **Solo VP-13 está ejecutada**; el resto sigue pendiente.

### 0.3 Identificadores locales de este checklist

No todos los identificadores de este documento son normativos. Estos **solo existen aquí**:

| Familia | Ámbito | Nota |
| --- | --- | --- |
| `PR-xx`, `F2-xx`, `F1-xx`, `SE-xx`, `I-xx`, `AP-xx`, `N-xx`, `RB-xx`, `UI-xx`, `PK-xx`, `QA-xx` | Filas de trabajo de este checklist | Cada una cita el ID normativo (`D-xx`, `DD-xx`, `A-xx`…) en su columna de evidencia |
| `VI-01…VI-08` | §8 Visibilidad | Desarrollan **DD-03** en filas comprobables. No existen como IDs en el TDD |
| `KI-10` | §11 | **Ya no es local.** Registrado como fila normativa en **TDD §11** en la v4.5. **Errata de cita corregida en v1.5**: antes decía §14, que es el modelo de amenazas; las filas `KI` viven en §11, «Defectos conocidos aceptados». El flicker de físicas se documenta además en TDD §17.K.8 punto 3 y SRS §3.8 / §9.15 |

**Numeración.** Las familias `AP`, `RB`, `UI`, `PK` y `QA` empiezan en **10** a propósito: los elementos ya protegidos de esas áreas se consolidaron en §2 como `PR-01…PR-18`. No faltan filas 01–09.

**Colisión a tener presente: `A-1` no es `A-01`.** `A-1…A-8` son **acciones de release** (`RELEASE-CHECKLIST.md`, §18 de este documento). `A-01…A-06` son **defectos de auditoría** (TDD §5.1, §23.1 aquí). El cero distingue familias distintas; no son la misma serie.

### 0.4 Corrección de identificador aplicada al construir este documento

`D-42` designaba dos decisiones distintas: la regla de colisión de nombre (TDD §9.2) y la retirada de la purga al conectar (§9.5). **La segunda se ha renombrado a `D-50`** en TDD, atlas y checklist de release. `D-42` queda reservada a la regla de colisión de nombre.

---

## 1. Resumen

Recuento **re-medido fila por fila** sobre este documento el 20 nov 2026, no estimado. Cuenta las filas con identificador de §2–§14, §16–§18 y §20; §15 (`VP`) y los registros históricos de §21–§22 se cuentan aparte.

| Estado | Filas | Qué significa |
| --- | --- | --- |
| ✅ **Hecho** | 74 | Presente en el código y verificado por lectura |
| 🛡️ **Protegido** | 19 | Funciona y no se toca |
| 🟡 **Parcial** | 10 | Mecanismo presente, defecto o cobertura incompleta |
| ❌ **Falta** | **73** | Requerido por R1 y no implementado |
| ⛔ **Sin soporte** | 3 | F1, se conserva intacto |
| ⚪ **Aceptado** | 9 | Known issues y hallazgos asumidos para R1 |
| 🔍 **Verificar** | 7 + **13 `VP` pendientes** de §15 | Mediciones y comprobaciones. **`VP-13` y `VP-15` ya ejecutadas**; las otras 13 no |
| 🔵 **PKU** | 7 | Posterior a R1 |
| 🟣 **FUT** | 6 | Posterior a PKU |
| 📄 **Doc** | 10 | Documentación o proceso, no código |
| Registros históricos | 22 | 12 enmiendas (§21) + 10 contradicciones (§22), ya cerradas |
| **Total** | **255** | 218 filas de trabajo + 15 `VP` + 22 históricas. Los mapas de §23 no se cuentan |

**Cobertura comprobada y acotada.** Los **157 identificadores normativos** que están **definidos como fila de tabla** en el SRS v2.1.1 o el TDD v4.6, dentro de las familias de implementación (`D`, `DD`, `A-0x`, `KI`, `VP`, `P`, `DEF`, `M`, `U`, `E`, `X`, `CT`, `INV`, `H`), aparecen **todos** en este documento. Verificado por búsqueda automática: **0 ausentes**.

La afirmación se limita a esas familias a propósito. Quedan fuera del recuento, porque no son filas de implementación: `AC-xx` (criterios de aceptación), `T-xx` (pruebas), `PV`/`PM`/`VE`/`HI` (verificaciones y hallazgos ya cerrados en el TDD), `R`/`S` (riesgos y seguridad) y `EM`/`C`/`V` (enmiendas y comprobaciones resueltas). Sí están citados donde corresponde, pero no se les abre fila propia.

**Cuatro se añadieron en la consolidación v1.3** por estar definidos en el TDD y no tener fila aquí: **D-01** y **D-40** (§2, principios rectores), **P-03** (§10 RB-24) y **U-02** (citado en RB-17). El paso de 153 a **154** en la v1.4 es **KI-10**, que el TDD v4.5 ya define como fila normativa: la cobertura sigue siendo **0 ausentes**.

### 1.1 Lectura honesta

El producto **ya hace lo que promete en el camino feliz**: el animador anima y el visor lo ve en vivo, con su propio timeline y su propia cámara. Eso son las **93** filas de «hecho» y «protegido» (74 + 19), y es lo que no hay que romper.

Las **73** filas de «falta» se concentran en cuatro frentes, no están repartidas al azar. El recuento de abajo es exacto, solo filas ❌:

| Frente | Filas aprox. | Por qué importa |
| --- | --- | --- |
| **Identidad y adopción** (§6) | 11 | Es la causa raíz de los objetos duplicados y las mallas mal escaladas al construir la escena del Cliente |
| **Fidelidad de los datos** (§7, §8) | 14 | Lo que el revisor ve no es todavía una copia fiel: visibilidad, modificadores, pesos, borrados |
| **Cierre de INV-1** (§9) | **0** | **Cerrado en fase 1** (25 nov 2026): las rutas explícitas y automáticas del Cliente están guarded |
| **Experiencia de conexión** (§5) | 6 | No hay diálogo, y por LAN la escena del revisor se borra sin aviso |

Esas 31 filas son el grueso del trabajo pendiente. Las otras 42 son correcciones puntuales, empaquetado, UI y pruebas. Añade 10 filas 🟡 parciales, que son mecanismo presente con defecto.


## 2. Lo que ya funciona y está protegido

Verificado en código. **No se modifica.** Cualquier cambio aquí necesita evidencia medida de fallo.

| ID | Elemento | Estado | Evidencia |
| --- | --- | --- | --- |
| PR-01 | El Cliente nunca pausa su timeline: ni `is_animation_playing = False` ni `frame_set()` | 🛡️ Protegido | SRS §3.1, §13.3 |
| PR-02 | Sin `fcurve.mute`; el hueso no se congela ni se desconecta | 🛡️ Protegido | SRS §3.2 |
| PR-03 | Sin Action swapping; no se crea Acción vacía ni se sustituye `animation_data.action` | 🛡️ Protegido | SRS §3.3; `_get_action` es solo lectura, `live_sync.py:1017-1021` |
| PR-04 | Un keyframe temporal por hueso, **actualizado** en lugar de recreado | 🛡️ Protegido | `_set_keyframe`, `live_sync.py:1281-1297` |
| PR-05 | Inserción por `keyframe_points.insert(..., options={'FAST'})` + `fcurve.update()` | 🛡️ Protegido | `live_sync.py:1296`; X-07 satisfecho. **VP-13: coste medido de 0,23 ms por escritura**; P-04 no es el cuello del scrub, pero sigue abierto para multi-hueso y curvas largas |
| PR-06 | Nada de `threading` sobre `bpy.data`: timers y handlers nativos | 🛡️ Protegido | SRS §3.7 |
| PR-07 | Lectura del hueso **evaluado** con `evaluated_get(depsgraph)` | 🛡️ Protegido | `live_sync.py:727-731` |
| PR-08 | Sin commit/push de porcelain durante el arrastre interactivo | 🛡️ Protegido | `handlers.py:170-174`; el gate existe (su defecto es A-01) |
| PR-09 | Cambio de frame a mitad de edición: restaurar el frame anterior y mover el overlay | 🛡️ Protegido | `live_sync.py:1122-1130` |
| PR-10 | Orden `end` → limpiar → aplicar datos del repositorio | 🛡️ Protegido | SRS §6.4, PK-12 |
| PR-11 | El Cliente **sí** puede seleccionar armaduras y huesos | 🛡️ Protegido | SRS §3.8; `timers.py:312-318` |
| PR-12 | Las físicas de terceros se **componen** con el keyframe temporal, no lo sustituyen | 🛡️ Protegido | Aclaración del mantenedor, SRS §3.8 / §9.15 |
| PR-13 | Un Host + N Clientes simultáneos | 🛡️ Protegido | Capacidad heredada, SRS §2.6 |
| PR-14 | Los keyframes llegan al Cliente por porcelain **sin** los toggles de F1 | 🛡️ Protegido | Comportamiento observado como bueno por el mantenedor |
| PR-15 | «snap to user time» se conserva **tal cual** | 🛡️ Protegido | DD-41; elección explícita y reversible del usuario |
| PR-16 | La tabla de peso por datablock es **orientativa**, no un filtro | 🛡️ Protegido | DD-37; el addon no bloquea ningún tipo |
| PR-17 | **Insertar keyframe = intención de conservar. Confirmar R/G/S no compromete** | 🛡️ Protegido | **D-01**, principio rector del mantenedor (TDD §1.4). Gobierna todo el diseño del overlay |
| PR-18 | El overlay de **un solo frame**, en el frame del Host, es el comportamiento deseado | 🛡️ Protegido | **D-40**; satisface SRS §5.5, confirmado por el mantenedor |

---

## 3. F2 · Live Sync de Modo Pose — el núcleo de R1

### 3.1 Transporte y emisión

| ID | Elemento | Estado | Evidencia / qué falta |
| --- | --- | --- | --- |
| F2-01 | Rol decide el transporte: Host → broadcaster, Cliente → receiver | ✅ Hecho | `live_sync.py:1490-1495` |
| F2-02 | Emisión a 60 Hz (`UPDATE_INTERVAL = 1/60`) | 🟡 Parcial | La constante existe (`live_sync.py:61`) pero **la cadencia efectiva no es 60 Hz**. VP-13 midió 8–26 mensajes/s y un techo de **10 apply/s** en el Cliente: el vaciado del socket (P-01, RB-14) y la inanición del Host (P-05, RB-23) lo impiden |
| F2-03 | Latido periódico cuando no hay movimiento (`HEARTBEAT_INTERVAL = 0.1`) | ✅ Hecho | `live_sync.py:104` |
| F2-04 | Rotación como **canales crudos**, no derivada de la matriz (multi-vuelta) | ✅ Hecho | `live_sync.py:748-754`, `_channel_values:1170-1200` |
| F2-05 | `matrix_basis` también enviado como respaldo para builds antiguas | ✅ Hecho | `live_sync.py:781` |
| F2-06 | Detección de movimiento por **payload**, no por matriz (270°→630° cuenta) | ✅ Hecho | `live_sync.py:759-767` |
| F2-07 | Cinco precondiciones de arranque: ARMATURE activo, modo POSE, con uuid, huesos seleccionados, transform modal | ✅ Hecho | `_begin`, `live_sync.py:580-600` |
| F2-08 | `start` por hueso + primer `update` inmediato con `force=True` | ✅ Hecho | `live_sync.py:618-633` |
| F2-09 | Cambio de selección: `end` para los que salen, `start` para los que entran | ✅ Hecho | `_update_selection`, `live_sync.py:635-712` |
| F2-10 | `is_cancelled` por comparación de `matrix_basis` contra la foto inicial | ✅ Hecho | `live_sync.py:656-662` |
| F2-11 | Coalescado de la bandeja: solo el `update` más reciente por hueso; `start`/`end` conservan orden | ✅ Hecho | `_drain_inbox`, `live_sync.py:1546-1570` |
| F2-12 | `pose_live_sync` gatea **ambos** lados | ✅ Hecho | `live_sync.py:1533-1544` |
| F2-13 | **Emisión multi-armadura simultánea** | ❌ Falta | `_active_armature` mira solo `context.active_object`, `live_sync.py:483-490`. Agrupar por propietario. **Sin cambio de protocolo ni de esquema** |
| F2-14 | Detección del cambio de armadura activa a mitad de stream | ❌ Falta | **A-03**: `self.armature_uuid` queda viejo. D-06 revisada |
| F2-15 | El receptor ya indexa por `(armature_uuid, bone_name)` | ✅ Hecho | `live_sync.py:979`; por eso F2-13 no requiere protocolo nuevo |

### 3.2 Overlay del keyframe temporal en el receptor

| ID | Elemento | Estado | Evidencia / qué falta |
| --- | --- | --- | --- |
| F2-20 | Buscar curva, crearla si falta y anotarla en `created_curves` | ✅ Hecho | `_write_pose`, `live_sync.py:1270-1277` |
| F2-21 | Respaldo del estado del canal, una sola vez por canal | ✅ Hecho | `_backup`, `live_sync.py:1299-1315` |
| F2-22 | Cancelación → `_restore` devuelve el canal exactamente a su estado | ✅ Hecho | `live_sync.py:1148-1150`, `1325-1384` |
| F2-23 | Confirmación → **retiene** el temporal y vacía respaldos | 🟡 Parcial | `live_sync.py:1153-1158`. Es el mecanismo de **A-02**; R1 debe restaurar (D-02) |
| F2-24 | Sin Action o sin slot → `matrix_basis` directo y reversible, sin temporal | ✅ Hecho | `live_sync.py:1232-1246` |
| F2-25 | `invalidate_overlays` descarta **sin** restaurar (el apply reconstruye los slots) | ✅ Hecho | `live_sync.py:1395-1417` |
| F2-26 | `cleanup` restaura y limpia | ✅ Hecho | `live_sync.py:1388-1393` |
| F2-33 | El keyframe temporal **inventado por el overlay** se marca `type = 'BREAKDOWN'` | ❌ Falta | **D-51**. Hoy `live_sync.py:1296` inserta sin tipo → `KEYFRAME` por defecto. Parche: asignar `.type` al punto devuelto, como ya hace `bl_action.py:199`, **antes** del `update()` existente y **solo en la rama de inserción**: el camino rápido (`:1288-1294`) no debe tocar el tipo de un keyframe preexistente. **VP-15 EJECUTADA**: +2,90 µs/inserción = 0,014 % del presupuesto por tick; **aprobada en variante B**. **DIFERIDA, sin fase asignada** (22 nov 2026): su entrada en la fase 1 se intentó y se revirtió el mismo día por coste de diagnóstico —toca `_set_keyframe`, el mecanismo de RG-02/RG-03—. **Precondición dura**: cerrar antes las rutas de publicación del Cliente, porque `update_external_dependencies` puede llevar el azul al Host. Parche y criterios en `ORDEN-FASE-1.md` §8 |
| F2-27 | Escritura en el **slot gobernante**, no en `slots[0]` | 🟡 Parcial | **DD-35 / KI-09**: `live_sync.py:928-930` toma `slots[0]` si `action_slot` es `None` |
| F2-28 | Tolerancia de frame `1e-4` en `_find_point` | ❌ Falta | **D-07 / A-04**: sigue `abs(co.x - frame) < 0.5`, `live_sync.py:905`. Una llave en 10.3 se sobrescribe |
| F2-29 | Constante `PHANTOM_KEYFRAME_MODE = False` como gating de R1 | ❌ Falta | **D-03**: sin coincidencias en el código |
| F2-30 | Registro `_retained` como puente a PKU | ❌ Falta | **D-04**: sin coincidencias en el código |
| F2-31 | R1 sin fantasmas para el usuario | ❌ Falta | **D-02**: depende de F2-23, F2-29, F2-30 |
| F2-32 | La procedencia del overlay sobrevive a las **cuatro** rutas de teardown | ❌ Falta | TDD §10.8: `:1414`, `:1157`, `:1128`, `:1383` |

---

## 4. F1 · Toggle global de commit/push constante

**Decisión del mantenedor: dejar de dar soporte, no retirar.** El código y la UI quedan intactos.

| ID | Elemento | Estado | Evidencia |
| --- | --- | --- | --- |
| F1-01 | Toggle `Live Sync` por datablock (`global_live_sync`, default `False`) | ⛔ Sin soporte | `preferences.py:620`; `ui.py:705` |
| F1-02 | `draw_commit_control` elige toggle F1 o commit vanilla según el flag | ⛔ Sin soporte | `ui.py:550-554` |
| F1-03 | Avisos de armados continuos y de armados huérfanos | ⛔ Sin soporte | `ui.py:712-723` |
| F1-04 | Restricción de publicación al Host en `SessionToggleLiveSync` | ❌ Falta | **D-11**, R1 pese a ser F1: es una ruta de publicación del Cliente |
| F1-05 | Documentación completa de F1 conservada | ✅ Hecho | SRS §4 con banner de fuera de soporte |

> **No confundir con porcelain.** El commit/push/apply del repositorio está **en alcance y es fundamental**. F1 es solo el armado continuo por datablock.

---

## 5. Sesión, conexión e incorporación de escena

| ID | Elemento | Estado | Evidencia / qué falta |
| --- | --- | --- | --- |
| SE-01 | Hostear: `Host` levanta el servidor, `Init` arranca la sesión | ✅ Hecho | `ui.py:305`, `:242` |
| SE-02 | Presets de servidor: alta, baja, edición, refresco de estado | ✅ Hecho | `ui.py:205-222`; `operators.py:1100-1232` |
| SE-03 | Conexión del Cliente por preset | ✅ Hecho | `operators.py:307-360` |
| SE-04 | Lobby, barra de progreso, `Disconnect` | ✅ Hecho | `ui.py:227-257` |
| SE-05 | `init_method` del Host: `current scenes` / `an empty scene` | ✅ Hecho | `preferences.py:239-246` |
| SE-06 | Rango de frames heredado al conectar; después el Cliente lo cambia libremente | ✅ Hecho | `bl_scene.py:509-511`; `handlers.py:319-323`; `porcelain.py:182-203` |
| SE-07 | **Diálogo Combinar / Reemplazar / Nueva escena + «Recordar»** | ❌ Falta | **D-40a**. No existe ningún diálogo de conexión |
| SE-08 | «Reemplazar» afecta **solo** la escena activa | ❌ Falta | **D-41** |
| SE-09 | Reconexión automática: no reejecutar incorporación, adopción ni purga | ❌ Falta | **D-41a** |
| SE-10 | En Nueva escena, excluir objetos ya usados por escenas locales | ❌ Falta | **D-41b** |
| SE-11 | Sin colección de sesión; la jerarquía no se altera | ❌ Falta | **DD-34**. Verificado que no se crea colección, pero la jerarquía remota no se respeta |
| SE-12 | **Retirar la purga automática al conectar** | ❌ Falta | **D-50**: `operators.py:345-346`. Por LAN purga siempre; el preset `localhost` se libra |
| SE-13 | Política de identidad y adopción visible en el SRS | ✅ Hecho | SRS §2.3 puntos 5-11 |
| SE-14 | `clean_scene()` se invoca en cuatro puntos | 🔍 Verificar | TDD §17.J item 11. **Localizados**: `operators.py:346`, `:412`, `:490`, `:1034` (definición en `utils.py:113`). Hay que auditar los cuatro antes de D-50 |
| SE-15 | Análisis del papel de la contraseña de administrador y de la purga | ✅ Hecho | **DD-38**, TDD §17.K.9. El rol admin solo autoriza expulsar; la purga era un efecto colateral ajeno. Las contraseñas del preset se editan en los diálogos `+` y ✎, no en el sidebar |
| SE-16 | Contraseña por defecto `"admin"` hardcodeada en el preset `localhost` y en el servidor | 📄 Doc | `preferences.py:44`, `replication/server.py`. Riesgo bajo en LAN; registrado para PKU, sin cambio en R1 |

---

## 6. Identidad y adopción

| ID | Elemento | Estado | Evidencia / qué falta |
| --- | --- | --- | --- |
| I-01 | El UUID es la única identidad; el nombre nunca decide | ❌ Falta | **D-39**. Hoy el Cliente estampa UUIDs propios antes de resolver → **DEF-02** |
| I-02 | Pase de adopción único con informe («X adoptados, Y creados, Z renombrados») | ❌ Falta | **D-39b**. Sin coincidencias de adopción en el código |
| I-03 | Colecciones y Actions por la misma ruta de adopción que los Objetos | ❌ Falta | **D-39c** |
| I-04 | Guard estructural O(1) (nº vértices, nombres de huesos) + huella de contenido | ❌ Falta | **D-39d** |
| I-05 | Estampado de UUID obligatorio tras la adopción | ❌ Falta | **D-43** |
| I-06 | Dependencias de fichero identificadas por hash de contenido | ❌ Falta | **D-43** |
| I-07 | Resolución por nombre **exacto**, sin normalizar espacios | ❌ Falta | **DD-36** |
| I-08 | En colisión de nombre cede el remoto (`.001`); nunca se renombra lo local | ❌ Falta | **D-42** |
| I-09 | Orden topológico: padres antes que hijos | ❌ Falta | **DD-22**. Sin coincidencias en el código |
| I-10 | Prohibida la creación de objetos orphanados | ❌ Falta | **DD-33** |
| I-11 | Se rechaza el flujo «hostear, guardar, copiar después» como prescripción | ✅ Hecho | **D-39e**, decisión de alcance |
| I-12 | Mallas escaladas/desplazadas al construir la escena del Cliente | ❌ Falta | **DEF-01, DEF-02**. Consecuencia visible de I-01 |

---

## 7. Aplicación de datos y fidelidad del payload

| ID | Elemento | Estado | Evidencia / qué falta |
| --- | --- | --- | --- |
| AP-10 | Aplicación por identidad, nunca por posición | ❌ Falta | **D-44** |
| AP-11 | No suprimir contenido que el dump no describe | 🟡 Parcial | **D-44**: la poda de curvas es **incondicional** hoy, `bl_action.py:477-483` |
| AP-12 | Borrados propagados **solo** por señal explícita | 🟡 Parcial | **D-44**: el comando `Delete` existe (`objects.py:152`) pero no está cableado a la detección de borrados del Host |
| AP-13 | Resolución de la tensión poda ↔ D-44 | ❌ Falta | **X-01**, cuestión bloqueante ya resuelta en diseño |
| AP-14 | No podar curvas inventadas mientras el temporal siga vivo | ❌ Falta | **X-01**, SRS §7.10 |
| AP-15 | Aplicación idempotente por comparación de contenido en los loaders | ❌ Falta | **DD-14**. Sin coincidencias en el código |
| AP-16 | Unificación de las rutas create/update: ambas aplican el dump | ❌ Falta | **DD-20** |
| AP-17 | Payload completo de modificadores (`vertex_indices`, `matrix_inverse`, …) | 🟡 Parcial | **DD-19**: el dump de propiedades de geometry nodes existe (`bl_object.py:143-178`); el payload completo no |
| AP-18 | Orden de pesos por vértice transportado y reproducido | ❌ Falta | **DD-28** |
| AP-19 | Imágenes empaquetadas transportadas como datos empaquetados | 🟡 Parcial | **DD-13**: la rama `packed_file` existe con correcciones (`bl_image.py:113-125`) y resolución por uuid (`:99-100`) |
| AP-20 | Invalidar la caché de shaders tras el apply (`update_tag` + redraw) | ❌ Falta | **DD-05**: sin `update_tag`/`tag_redraw` en los loaders de objeto/escena/material |
| AP-21 | Corrección del linkado de colecciones en Modo B | ❌ Falta | **DD-08** |
| AP-22 | La jerarquía de colecciones se reconstruye **un solo nivel** | ❌ Falta | TDD §17.J item 8, con `TODO` explícito |
| AP-23 | Cobertura de orden y flags de modificadores y transforms delta | ✅ Hecho | **DD-09**, verificación ya realizada |
| AP-24 | `nodes.active` del árbol de shaders | ✅ Hecho | **DD-04** retirada: ya preservado (HI-11) |
| AP-25 | `rotation_mode` en el overlay | ✅ Hecho | **DD-07 / D-07 antigua** retirada: descartada por VE-04 |
| AP-26 | Rest pose / roll / B-Bone | ✅ Hecho | **DD-15** reclasificada: no eran campos perdidos |
| AP-27 | Payload type-specific de constraints | ✅ Hecho | **DD-17** descartada: todo idéntico |
| AP-28 | Mojibake UTF-8 en nombres | ✅ Hecho | **DD-21** descartada: artefacto de consola |

---

## 8. Visibilidad y restricciones

| ID | Elemento | Estado | Evidencia / qué falta |
| --- | --- | --- | --- |
| VI-01 | Serializar y restaurar **los 10** interruptores de restricción/visibilidad | ❌ Falta | **DD-03**. `Object`, `Collection`, `LayerCollection` |
| VI-02 | `hide_render` transportado | ✅ Hecho | `bl_object.py:823`, único presente en el filtro |
| VI-03 | `hide_select` transportado | ❌ Falta | **DD-03**. Ausente del `include_filter` |
| VI-04 | Visibilidad de huesos en la **DATA** de la armadura, no en la pose | ❌ Falta | **DD-03**. Es un bug confirmado por el mantenedor |
| VI-05 | `LayerCollection` (no `ViewLayerCollection`) y los `RESTRICT_*` del outliner | ❌ Falta | **DD-03**, EM-02 |
| VI-06 | **Regla de precedencia** entre restricción del Host y selecionabilidad por propiedad | ❌ Falta | **U-05**: `timers.py:312-318` reescribe `hide_select` cada 0,1 s. **Restricción vinculante para DD-03** |
| VI-07 | No forzar `hide_select` por propiedad o solo-lectura | 🟡 Parcial | SRS §7.11. Hoy el comportamiento es correcto con nodos `COMMON`, y deja de serlo si alguien se apropia del nodo |
| VI-08 | El ojo del outliner (`H`) es por View Layer | 🔍 Verificar | **VP-05**: decide si se añade una undécima propiedad |

---

## 9. Permisos e INV-1

| ID | Elemento | Estado | Evidencia / qué falta |
| --- | --- | --- | --- |
| N-01 | INV-1…INV-5 adoptadas como propiedades normativas | ✅ Hecho | **DD-01** |
| N-02 | Puerta por rol `can_publish()` en el handler automático | ✅ Hecho | `handlers.py:127-160`, llamada en `:257-258` |
| N-03 | El Cliente no tiene broadcaster: no puede emitir por el canal live | ✅ Hecho | `live_sync.py:1490-1495` |
| N-04 | `_get_action` de solo lectura: el overlay no crea Actions | ✅ Hecho | `live_sync.py:1017-1021` |
| N-05 | **Auditar y cerrar TODAS las rutas de publicación del Cliente** | ✅ Hecho | **DD-02**. **Fase 1 aplicada y verificada el 25 nov 2026** en `0a0e511`: arnés `164/166` (base `129/131`, mismos 2 fallos preexistentes del overlay) y dos peers AC-F1-7…11 + RG-01…06 + P11 + control Host, todos PASS |
| N-06 | `update_external_dependencies()` fuera de todo guard | ✅ Hecho | **P7**: llamada guarded por `if host_peer:`. DEF-03 cerrado en la ruta del Cliente. AC-F1-11 PASS |
| N-07 | Rama de escena sin puerta por rol | ✅ Hecho | **P6**: bloque `add`/`commit`/`push` dentro de `if host_peer:`. AC-F1-10 PASS |
| N-08 | Guarda de rol en el **commit explícito** | ✅ Hecho | **D-49 / U-03**: `SessionCommit.execute`, `operators.py:812-816`, llama a `push(force=True)` sin pasar por `can_publish`. Guarda en `execute`. **P4 aplicado**; AC-F1-2/3 PASS |
| N-09 | Guarda de rol en ✖ `datablock_ignore` | ✅ Hecho | **D-49b**: `SessionPropertyRemoveOperator.execute`; `porcelain.rm` envía `Delete` del nodo y su subárbol; el servidor lo reemite a todos. **P2 aplicado** en `execute`; AC-F1-8 PASS |
| N-10 | Guarda de rol en 🔓 `datablock_owner_set` | ✅ Hecho | **D-49b reconciliada al TDD**: `SessionPropertyRightOperator.invoke`, antes de `invoke_props_dialog`, y `.execute` como blindaje; `porcelain.lock/unlock` cambia el propietario en todos los peers. El Cliente recibe aviso y el diálogo no se abre. **P3 aplicado** en `invoke` y `execute`; AC-F1-9 PASS |
| N-11 | Timer de anotación: `commit`/`push` sin puerta por rol | ✅ Hecho | **DD-02 / P8**, fase 1: `timers.py:252-266`. Cerrar la publicación no declara las anotaciones como flujo soportado de R1. **P8 aplicado** |
| N-12 | Ayudante único `_host_may_publish()` | ✅ Hecho | **D-49 / D-49b**, especificación consolidada en TDD §17.L.6/§17.L.8: envuelve `can_publish(...)` y emite aviso. **P0/P1 aplicados**: `from .handlers import can_publish, on_scene_update`. AC-F1-1 PASS |
| N-13 | El rol admin solo autoriza expulsar; no concede derechos de replicación | ✅ Hecho | `porcelain.py:380`, `repository.py:167` |
| N-14 | Prohibición explícita en el SRS de publicar por botones manuales | ✅ Hecho | SRS §7.12 — el requisito ya existía; falta implementarlo |

---

## 10. Rendimiento, transporte y robustez

| ID | Elemento | Estado | Evidencia / qué falta |
| --- | --- | --- | --- |
| RB-10 | Gate de publicación tras confirmar transformación | ❌ Falta | **A-01 / D-28a**, promovida a R1. `interactive_transform_active` lee `wm.operators[-1]` sin comprobar si sigue corriendo |
| RB-11 | La publicación de lo confirmado no depende de otro operador | ❌ Falta | **D-28a**, SRS §6.6 |
| RB-12 | Transporte muerto no reiniciado (`.is_alive()`) | ❌ Falta | **A-05 / D-08**: sin coincidencias de `is_alive()`; solo `_thread is not None`, `live_sync.py:1504` |
| RB-13 | Backoff de 5 s ante puerto ocupado | ❌ Falta | **A-06 / D-09**: no existe; `RECONNECT_INTERVAL` es otra cosa |
| RB-14 | Vaciado del socket a ~100 Hz (`settimeout(0.01)`) | ❌ Falta · **prioridad alta** | **D-10**: el listener usa `settimeout(0.1)`, `live_sync.py:270`. **VP-13 midió el techo: 10 apply/s, 0 excepciones en 258 s.** Causa dominante del retardo del keyframe temporal (TDD §5.2.1) |
| RB-15 | Eliminar `ContinuousActionPushTimer` y `_last_hashes` | ❌ Falta | **D-12**: presentes en `timers.py:441`, `:447` |
| RB-16 | Sustituir `bpy.data.window_managers["WinMan"]` por `bpy.context.window_manager` | ❌ Falta | **D-13**: **5 sitios**, no 4 — `live_sync.py:121`, `:1595`, `timers.py:296`, `operators.py:320`, **`operators.py:386`**. Recuento reverificado por búsqueda exhaustiva |
| RB-17 | `Apply delay` de fábrica `1` → `0` | ❌ Falta | **D-48 / U-02**: `preferences.py:263-267`. Con `1` el receptor aplica una vez por segundo. El mantenedor ya lo tiene en `0.00`, que es la configuración con la que verificó el comportamiento |
| RB-18 | Filtro por tipo que retiene ediciones de `Object` durante el stream | 🔍 Verificar | **H-04 / VP-10**: **medir antes de tocar**. `handlers.py:270-283` |
| RB-19 | `push_animation_dependencies` condicionada a `is_live` | 🔍 Verificar | **KI-08 / VP-08**: `handlers.py:309-310`. Decidir si se corrige o se cierra |
| RB-20 | Carreras de cierre de receiver, resurrección de overlay, desconexión por excepción | 🟣 FUT | **D-33**, diferido |
| RB-21 | `sanitize_deps_graph`: el test `node is None` es inalcanzable | 📄 Doc | **P9 excluido de fase 1** (25 nov 2026). TDD §17.J item 9, deuda registrada; candidato futuro con criterio propio |
| RB-22 | `on_scene_update` se registra dinámicamente, no en `handlers.register()` | ✅ Hecho | TDD §17.J item 5, comportamiento verificado |
| RB-23 | Inanición del hilo principal del Host durante el scrub | 🔍 Verificar | **P-05**, confirmada por VP-13: `_update` pasa de 0,11 a 9,90 ms/llamada, ocupa el 37 % del hilo (pico 68 %), ticks de 49 a 37/s, peor hueco 174 ms. **VP-14** debe atribuirlo por línea antes de tocar el emisor. TDD §5.2 |
| RB-24 | Log INFO por lote y por tick | ⚪ Aceptado | **P-03 / D-24**: registros de ~600 KB. Se conserva el nivel INFO por decisión explícita |

---

## 11. Interfaz de usuario

| ID | Elemento | Estado | Evidencia / qué falta |
| --- | --- | --- | --- |
| UI-10 | Atlas de UI derivado del código | ✅ Hecho | `MAPA-UI_v1.0.md`, 674 L |
| UI-11 | Paneles, presets, lista de usuarios, presencia, overlays | ✅ Hecho | `ui.py` completo, inventariado en el atlas |
| UI-12 | `sync_active_camera` de fábrica `True` → `False` | ❌ Falta | **DD-39** (no `D-39`, que es identidad por UUID): cambiar el `default` **y el getter**, `preferences.py:153`, `:167-170`. Verificado: ambos siguen en `True` |
| UI-13 | «snap to user» se autodesactiva al navegar | ❌ Falta | **DD-40**: hoy solo se sale con `Esc`/clic derecho. Fricción real al orbitar |
| UI-14 | «snap to user time» tal cual | 🛡️ Protegido | **DD-41** |
| UI-15 | Paréntesis ausentes en dos `poll` | ❌ Falta | **U-06**: `ui.py:269-274`, `:317-322`. Hosting y General Settings se ven en el primer arranque |
| UI-16 | «Clear cache (0 PB)» | ❌ Falta | **U-07**: `utils.py:199-204`, el formateador cae en la última unidad |
| UI-17 | `filter_owned` activado + nodos `COMMON` ⇒ lista «Empty» | ❌ Falta | **U-04**: fricción de descubrimiento. Icono sin etiqueta, `ui.py:727` |
| UI-18 | Nombres de flag de snap cruzados | 📄 Doc | **M-11**: la UI es coherente, no es defecto funcional |
| UI-19 | `is_node_readonly` / `is_selectable` con sentido invertido | 📄 Doc | **U-05**: doble inversión que se cancela. El comportamiento es correcto |
| UI-20 | Nomenclatura heredada `MULTIUSER_*` y orden cruzado de casillas | 📄 Doc | **U-09** |
| UI-21 | Traducción parcial de la interfaz por el catálogo de Blender | 📄 Doc | **U-08**: afecta al manual, no es defecto |
| UI-22 | Migración de la ruta de caché al cambiar el id del paquete | ❌ Falta | **U-01 derivado**: preferencia guardada apunta a `...\multi_user\cache`. **Sin cambio en R1**, pendiente de decidir |
| UI-24 | Ausencias verificadas en la UI: sin diálogo de combinación, sin UI de fantasmas, sin rama «soy Host», sin salida del snap salvo `Esc`/clic derecho | ✅ Hecho | **U-10 del atlas**, inventario de lo que falta. El control de rango propio no hace falta: se cambia con Blender vanilla |
| UI-23 | La instalación del mantenedor es anterior al renombrado | 📄 Doc | **U-01**: el código del repo es vigente; reinstalar antes de probar |

---

## 12. Empaquetado, identidad y licencia

| ID | Elemento | Estado | Evidencia |
| --- | --- | --- | --- |
| PK-10 | Nombre `True Level: Playblast`, id `true_level_playblast` **en el manifiesto** | ✅ Hecho | **D-18**; `blender_manifest.toml:2-3`. **Acotado al manifiesto**: el nombre visible en la UI no está renombrado, ver PK-29 |
| PK-11 | Versión `1.0.0` | ✅ Hecho | **D-19**; `blender_manifest.toml:4` |
| PK-12 | Maintainer `Soilent` | ✅ Hecho | **D-20**; manifiesto |
| PK-13 | Tagline propio | ✅ Hecho | «Zero-render live playblast. Animate while it plays.» |
| PK-14 | `LICENSE` GPL-3.0 completo con aviso propio y upstream | ✅ Hecho | **D-21**; 35 770 B, ambos copyright |
| PK-15 | Rango de versiones de Blender sin modificar (min 4.5.0), validación en 5.2.0 LTS y 5.2.2 | ✅ Hecho | **D-35** |
| PK-16 | Exclusión de build de vendorizados, documentación y reportes | 🟡 Parcial | **D-25**: `*.md`, `*.MD`, `*.txt`, `replication/`, `deepdiff/`, `orderly_set/` excluidos. **Falta `docs/`** |
| PK-17 | Reportes de sesión fuera de la release | ✅ Hecho | **D-22**, excluidos por `*.txt` |
| PK-18 | `README2.MD` y `test.MD` sin valor normativo y excluidos | ✅ Hecho | **D-23** |
| PK-19 | Nivel de log INFO conservado | ✅ Hecho | **D-24** |
| PK-20 | Vendorizados de uso exclusivo del entorno de desarrollo | ✅ Hecho | **D-27** |
| PK-21 | Eliminar `net.py` de la fuente del wheel y corregir `__version__` a `0.10.3` | ❌ Falta | **D-26**: `replication/net.py` **presente** |
| PK-22 | Base de caché `extension_path_user` conservada | ✅ Hecho | **DD-06**; `preferences.py:49-53` |
| PK-23 | Purga de caché por propietario, sin compartir entre peers | ❌ Falta | **DD-06** revisada, SRS §7.13 |
| PK-24 | Renombrado a `SRS.md` y retirada de `README.MD` | ✅ Hecho | DEC-17a. **Verificado en el remoto `27b812b`**: la raíz tiene 15 archivos, `README.MD` ausente y `README.md` presente |
| PK-25 | README de GitHub bilingüe con huecos de medios | ✅ Hecho | `README.md`, `README.es.md`, `docs/media/README.md` |
| PK-26 | Manual de usuario real | ❌ Falta | **D-45**: se emite cuando la release esté completa |
| PK-27 | Commits separados por área de responsabilidad | 📄 Doc | **D-36**, proceso |
| PK-28 | El TDD incorpora código ilustrativo y funcional | ✅ Hecho | **D-37** |
| PK-29 | Nombre del producto en la **interfaz**, no solo en el manifiesto | ❌ Falta | **D-18**, cobertura incompleta. El literal `"Multi-user"` sigue en **cuatro sitios**: `ui.py:141` (cabecera `f"Multi-user - v{get_version()}"`), `ui.py:756` y `operators.py:913` (`bl_label`), `operators.py:1283` (`"Multi-user's doc"`). La versión **sí** es correcta: `get_version()` lee el manifiesto (`utils.py:157-166`), fuente única. Al instalar HEAD la cabecera dice **«Multi-user - v1.0.0»**. **U-01 explicaba el `v0.8.2` como instalación desactualizada — correcto — pero no cubría el literal del nombre.** Hallazgo del 20 nov 2026. **Entra en R1, fase 12** (decisión del mantenedor, 20 nov 2026): cae bajo **D-18**, que ya está en esa fase. No adelanta trabajo ni abre fase nueva |

---

## 13. Diagnóstico, cobertura y pruebas

| ID | Elemento | Estado | Evidencia / qué falta |
| --- | --- | --- | --- |
| QA-10 | Operador de diagnóstico con comparación Host↔Cliente y JSON por categorías | ❌ Falta | **DD-24**: no existe; solo comentarios con la palabra «diagnostic» |
| QA-11 | Registro de cobertura del serializador por tipo, con lista de no cubiertas | ❌ Falta | **DD-25** |
| QA-12 | Detección e informe de archivos dañados por versiones anteriores + reparación | ❌ Falta | **DD-27** |
| QA-13 | Extensión del arnés de tests para los fixes de R1 (regresiones T-xx) | ❌ Falta | **D-34**, TDD §15.3 |
| QA-14 | Matriz {Modo A, B, C} × {ligera, pesada, real} + determinismo por N conexiones + homónimos | ❌ Falta | **D-46** |
| QA-15 | Arnés de tests existente | ✅ Hecho | carpeta `tests/`, excluida de la build |

---

## 14. Known issues aceptados para R1

| ID | Elemento | Estado | Nota |
| --- | --- | --- | --- |
| KI-01 | Flicker breve al confirmar, keyear y deseleccionar en rápida sucesión | ⚪ Aceptado | **D-05**. Coste de restaurar en `end` antes del push real |
| KI-02 | Publicación demorada con auto-key o ediciones de panel | ❌ Falta | **Deja de ser known issue por decisión** (D-28a), pero **la corrección no está implementada**: RB-10 y RB-11 siguen sin hacer. No puede darse por cerrado antes de eso |
| KI-03 | Sesión sin contraseña: canal live sin autenticación | ⚪ Aceptado | **D-16**, fricción nula en LAN |
| KI-04 | Un cliente lento puede bloquear la emisión hasta 1 s | ⚪ Aceptado | TDD P-02 |
| KI-05 | Transmisión en claro en LAN | ⚪ Aceptado | TDD S-02 |
| KI-06 | Carreras de cierre, resurrección de overlay, desconexión por excepción | ⚪ Aceptado | TDD R-01…R-03, diferido por D-33 |
| KI-07 | Operación por internet no soportada ni validada | ⚪ Aceptado | **DD-10** |
| KI-08 | Con toggles desarmados el Action puede no publicarse al confirmar | 🔍 Verificar | **VP-08** decide si se corrige o se cierra |
| KI-09 | Action con slots pero `action_slot=None`: escritura en `slots[0]` no gobernante | 🟡 Parcial | **DD-35**. Hueco defensivo leído en código, no reproducido |
| KI-10 | Flicker con físicas en el mismo hueso que se transforma | ⚪ Aceptado | Comportamiento de vanilla, ocurre sin el addon. **Normativo desde TDD v4.5**, fila `KI-10` de **§11**. El hecho se documenta además en TDD §17.K.8 punto 3 y SRS §3.8 / §9.15. Físicas y keyframes **se componen**; esto no excluye la capacidad |
| KI-11 | Sesión mixta 4.5 ↔ 5.x: el `load` de escena escribe `Scene.grease_pencil`, renombrada en 5.0 | ⚪ Aceptado | **TDD §11, fila `KI-11`.** El dump está acotado por versión (`bl_scene.py:569`, `:587`), el load no (`:441-443`). Con ambos peers en 5.2 la rama es inalcanzable. Latente, no observado; se asume en R1 |

---

## 15. Verificaciones pendientes

**VP-13 ejecutada** (2026-11-20); el resto pendiente. Son comprobaciones contra Blender, no decisiones.

| ID | Qué se comprueba | Qué decide |
| --- | --- | --- |
| VP-01 | Propiedades de visibilidad de `Bone` frente a `EditBone` en 4.5 y 5.2; visibilidad de bone collections | Forma del bloque de visibilidad de DD-03 |
| VP-02 | Que la visibilidad de armadura aplicada fuera de modo EDIT persiste tras el apply | Si hay que reordenar el load |
| VP-03 | `bpy.utils.extension_path_user` en el mínimo 4.5.0, incluido el camino de `ValueError` | Validez de la base de caché de DD-06 |
| VP-04 | Que ampliar el `include_filter` basta para que el valor llegue y se escriba | Premisa del trabajo mínimo de DD-03 |
| VP-05 | Que el ojo del outliner (`H`) es por View Layer y se lee con `hide_get()`/`hide_set()` | Si se añade una undécima propiedad |
| VP-06 | Que `PoseBone.id_data` devuelve el **Object**, no el `Armature` | Corrección de `_resolve_armature` |
| VP-07 | Que `selected_pose_bones` abarca huesos de varias armaduras en Modo Pose multi-objeto | Forma del agrupamiento del emisor (F2-13) |
| VP-08 | Con todos los toggles desarmados, si el Action en estado `UP` llega al Cliente | **KI-08** |
| VP-09 | Si las físicas del Host escriben en los canales animables y viajan en el stream | Posible doble composición en el Cliente |
| VP-10 | Coste real de publicar un `Object` durante el stream, rig de ~500 huesos | **H-04**. Sin resultado no se toca nada |
| VP-11 | Asimetría de purga: LAN borra, `localhost` no | **D-50** |
| VP-12 | Instalación limpia: el Cliente aplica en el mismo tick con `Apply delay = 0` | **D-48** |
| **VP-13** | ✅ **EJECUTADA** · cadencia real del canal durante el scrub (7 fases, 7 pares, 258 s) | **P-01 confirmada** como causa dominante; **P-05 confirmada** como secundaria; **P-04 descartada** para el caso medido. `INFORME-VP13.md`, TDD §5.2.1 |
| VP-15 | Coste y efecto en la curva de asignar el tipo de keyframe en el overlay | ✅ **EJECUTADA** (22 nov 2026). **D-51**. Cliente con scrub en el Host, 53,7 s. **+2,90 µs por inserción** = **17,6 µs/tick sobre 121,7 ms (0,014 %)**. Control negativo (rama `fast`) en +0,21 µs. ~~430 inserciones/s~~ → **55,5/s medidas**: P-01 fija el ritmo del Cliente. **Variante C no corrida** (sonda omitida). **DECIDIDO**: umbral revisado a términos absolutos y **D-51 aprobada en variante B**, pero **DIFERIDA**: su entrada en la fase 1 se intentó y se revirtió el 22 nov. Material en `ORDEN-FASE-1.md` §8. `INFORME-VP15.md` |
| VP-14 | Medición por línea dentro de `HostPoseStreamer._update` | **P-05**. El candidato es el acceso al grafo evaluado (`:727-728`), sin verificar. Sin resultado no se toca el emisor |

---

## 16. PKU · Phantom Keyframe Update — fuera de R1

| ID | Elemento | Estado |
| --- | --- | --- |
| D-28b | Auto-keying como capacidad declarada con soporte y verificación | 🔵 PKU |
| D-29 | Persistencia de fantasmas del Host por **ID Properties** serializadas con el `.blend`; carrier fuera del payload replicado | 🔵 PKU |
| D-30 | Cliente efímero: los fantasmas desaparecen al desconectar; reaparecen al reconectar solo con el toggle del Host activo | 🔵 PKU |
| D-31 | Replay al conectar por handshake gateado por el toggle del Host | 🔵 PKU |
| D-32 | Preguntas de diseño de ID Properties guardadas | 🔵 PKU |
| PKU-UI | Toggle `Phantom Keyframe Mode` activable; botones borrar/confirmar → Dope Sheet del Host | 🔵 PKU |
| PKU-02 | Control fino de la generación de fantasmas; herramienta consolidada, no un bug | 🔵 PKU |

---

## 17. FUT · Datalink TWS Update — posterior a PKU

| ID | Elemento | Estado |
| --- | --- | --- |
| DD-10 | Internet descartado para R1; LAN y misma máquina únicamente | 🟣 FUT |
| DD-11 | Multiplexado del canal live en la conexión de replicación (elimina el segundo puerto) | 🟣 FUT |
| D-15 | Relay/rendezvous propio con código de sesión, sin cuentas ni configuración | 🟣 FUT |
| D-33 | Carreras de receiver, `_ended` y endurecimiento de `Timer.main` | 🟣 FUT |
| D-38 | VPN de terceros descartada como requisito | ✅ Decidido |
| — | Nombre propuesto `Datalink TWS Update`; la analogía de War Thunder es del mantenedor | 📄 Doc |

---

## 18. Release

| ID | Elemento | Estado | Cuándo |
| --- | --- | --- | --- |
| A-1 | Añadir `"docs/"` a `paths_exclude_pattern` | ❌ Falta | **Antes** de la release |
| B-1 | Limpiar la raíz del repo: 4 reportes `.txt`, `README2.MD`, `test.MD`, `Discrepancias.md`, `Arquitectura.md`, `DesicionesDeDiseno.md` | ✅ Hecho | Verificado en `27b812b`: raíz con 15 archivos, todos legítimos |
| B-2 | Borrar `README.MD` **antes** de añadir `README.md` (colisión en Windows/macOS) | ✅ Hecho | DEC-17a, ejecutado por el mantenedor. Verificado en `27b812b` |
| B-3 | Retirar el aviso de borrado de escena del README cuando D-40a/D-50 estén | ❌ Falta | El día de la release |
| B-4 | Comprobar la tabla de opciones del README contra los defaults reales | ❌ Falta | El día de la release |
| B-5 | Rellenar los 5 huecos de medios + banner opcional | ❌ Falta | Antes de publicar |
| B-6 | Verificar identidad y licencia en el paquete construido | 🔍 Verificar | El día de la release |
| — | **La release no está declarada.** El mantenedor avisará explícitamente | 📄 Doc | — |

Detalle en `RELEASE-CHECKLIST.md`, que además contiene **A-2…A-8** (implementaciones previas a la release, diario de desarrollo y visibilidad) y la sección **U**. Aquí solo se replica `A-1` por ser la única acción de empaquetado pendiente.

> **`A-1` ≠ `A-01`.** Ver §0.3: la serie sin cero son acciones de release; la serie con cero son defectos de auditoría (§23.1).

---

## 19. Orden de implementación

> **Autorizado: solo la fase 1** (20 nov 2026) — DD-02, D-49, D-49b, D-11. **Cierre previo (25 nov 2026): P11 aprobado, P9 excluido, D-49b reconciliada al TDD (`invoke` + `can_publish`). FASE 1 EJECUTADA Y VERIFICADA el 25 nov 2026 en `0a0e511` con P1–P8 + P11: arnés y dos peers en verde, sin regresión.** El resto de las fases **no está aprobado**; se decide al cerrar la fase 1. La reordenación de `P-01` sigue sin aprobar. Orden de trabajo: `ORDEN-FASE-1.md`.

Fases del TDD **§10.10** (no §12, que es el diseño de PKU). El orden no es arbitrario: cada una desenmascara o habilita la siguiente.

> **Divergencia con el TDD: CERRADA en v4.5.** Esta tabla era más completa que §10.10 del TDD v4.4. El TDD **v4.5 ya incorpora** **D-49/D-49b y D-11** en la fase 1, **D-42** en la 2, la precedencia de **U-05** en la 7, **D-48** en la 9 y **D-50** en la 10. **Verificado por comparación automática de las 14 fases (1–13 más 9b): 0 diferencias** en la colocación de decisiones, expandiendo la notación abreviada `D-39b/c/d` y `D-41a/b`. **VI-01…VI-08 siguen siendo filas locales de este checklist**: desarrollan DD-03 en comprobaciones y no existen como IDs en el TDD, así que su presencia aquí no es una divergencia.
>
> **Sin resolver, y es lo único que queda:** `P-01` (RB-14) sigue en la **fase 9** en ambos documentos, cuando VP-13 midió que es la **causa dominante** del retardo del keyframe temporal y se corrige con una línea. El TDD v4.5 lo registra como **decisión de orden pendiente** en la nota de §10.10. Adelantar el lote barato sigue **sin aprobar**: lo decide el mantenedor.

| Fase | Contenido | IDs |
| --- | --- | --- |
| 1 | Cierre de todas las rutas de publicación del Cliente — **CERRADA el 25 nov 2026** | DD-02, D-49, D-49b, D-11 |
| 2 | Identidad, adopción, orden, orphanados, nombres exactos | D-39, D-39b/c/d, D-43, DD-22, DD-33, DD-36, D-42 |
| 3 | Payload de modificadores y unificación create/update | DD-19, DD-20 |
| 4 | Imágenes empaquetadas y caché | DD-13, DD-06 |
| 5 | Idempotencia por contenido y orden de pesos | DD-14, DD-28 |
| 6 | Propagación explícita de borrados | D-44 |
| 7 | Flags/visibilidad, linkado, invalidación de shaders | DD-03, DD-08, DD-05, VI-06 |
| 8 | Eliminación de fantasmas y poda acotada | D-02, D-03, D-04, X-01 |
| 9 | Correcciones puntuales | D-06…D-13, D-48 |
| **9b** | **Gate de publicación** — debe ir **después** de la 8 | D-28a |
| 10 | Incorporación de escena | D-40a, D-41, D-41a/b, DD-34, D-50 |
| 11 | Handshake | D-14, D-16, D-17 |
| 12 | Empaquetado | D-18…D-26 |
| 13 | Diagnóstico, cobertura, reparación, pruebas | DD-24, DD-25, DD-27, D-46, D-34 |

> **Por qué 9b va después de 8.** Es la eliminación de fantasmas la que desenmascara A-01: mientras el temporal se retenía, enmascaraba el bloqueo de publicación. Arreglar el gate antes haría imposible verificar el arreglo de los fantasmas.

---

## 20. Deuda de mantenimiento registrada

Hallazgos del mapa de arquitectura. No son requisitos de R1 por sí mismos; los que tienen fix asignado aparecen también en su sección funcional.

| ID | Hallazgo | Estado | Sección / fix |
| --- | --- | --- | --- |
| M-01 | Coexistencia de `net.py` y `net/`; el paquete sombrea al módulo, en repo y wheel | ❌ Falta | §12 PK-21 · D-26 |
| M-02 | Los vendorizados duplican los wheels; el runtime resuelve al wheel | ✅ Hecho | §12 PK-20 · D-27, uso exclusivo de desarrollo |
| M-03 | Wheel `0.10.3` con `__version__ = "0.10.2"` | ❌ Falta | §12 PK-21 · D-26 |
| M-04 | `ContinuousActionPushTimer` no registrado; si se activara, commit y force-push de todos los Actions cada 0,4 s | ❌ Falta | §10 RB-15 · D-12 |
| M-05 | `SessionToggleLiveSync` elude `can_publish` | ❌ Falta | §4 F1-04 · D-11 |
| M-06 | Acceso literal `"WinMan"` en **cinco** sitios | ❌ Falta | §10 RB-16 · D-13. Recuento corregido: faltaba `operators.py:386` |
| M-07 | Manipulación de `sys.path` en `server.py:30` y `ttl.py:28-29` | 📄 Doc | Deuda del vendorizado, sin fix en R1 |
| M-08 | Identidad del manifiesto heredada y ausencia de `LICENSE` | ✅ Hecho | §12 PK-10…PK-14 · D-18…D-21, ya resuelto |
| M-09 | Higiene del repositorio: reportes de sesión, documentación duplicada | ✅ Hecho | §18 B-1. Raíz limpia en `27b812b` (15 archivos). `docs/logs/` se conserva deliberadamente: el mantenedor aceptó que el repo de ingeniería sea público |
| M-10 | Colisión de puerto con dos sesiones en la misma máquina (5555/5556) | 🟣 FUT | §17 · DD-11, multiplexado del canal live |
| M-11 | Nombres de flag de snap cruzados (`time_snap_running` en el operador de vista) | 📄 Doc | §11 UI-18 · la UI es coherente, no es defecto funcional |

---

## 21. Enmiendas al SRS absorbidas

Correcciones de la auditoría ya incorporadas al SRS vigente (**v2.1.1**) y al TDD. Se listan para que ninguna quede sin traza.

| ID | Qué decía el SRS v1 | Resolución | Estado |
| --- | --- | --- | --- |
| E-01 | §2.1 describe solo el modo copia | Los tres modos están soportados y deben operar correctamente | ✅ Absorbida |
| E-02 | `RESOLVING` especificado y no implementado | El código define y usa `IDLE`/`INTERACTING`/`RESOLVING`; hecho verificado | ✅ Absorbida |
| E-03 | El motor se sitúa en `libs/replication/live_sync.py` | Ruta real corregida; registrado en `Discrepancias.md` | ✅ Absorbida |
| E-04 | Ante fallo, «crear otra copia y reconectarse» | Fricción incompatible con §1.4; rechazada por D-39e | ✅ Absorbida |
| E-05 | Denominación «True Level: Reviewer» | Sustituida por D-18 | ✅ Absorbida |
| E-06 | §5.7 especifica transporte de `matrix_basis` | Los canales crudos se **añaden**, no sustituyen; preservación multi-vuelta | ✅ Absorbida |
| E-07 | Transporte original ZMQ | Ya sustituido por TCP; hecho verificado | ✅ Absorbida |
| E-08 | «Hueso editado» en singular | El código abre stream sobre `selected_pose_bones` completo; multi-hueso es el caso normal | ✅ Absorbida |
| E-09 | «Crear una Acción» para el Cliente sin animación | Contradice SRS-3.3 y §7.4; el fallback directo ya está implementado | ✅ Absorbida |
| E-10 | Liberar los respaldos inmediatamente tras confirmar o cancelar | Requiere PKU; acotado a fantasmas bajo el toggle | 🔵 PKU |
| E-11 | `start` al inicio del transform y `end` en la confirmación | El stream se abre por **selección** y `end` se emite por **deselección**; divergencia deliberada | ✅ Absorbida |
| E-12 | §5.4 retener el temporal vs §6.4 limpiar en `end` | Resuelta a favor de §6.4; el flicker resultante es KI-01 | ✅ Absorbida |

---

## 22. Contradicciones de las decisiones, resueltas

Las diez contradicciones detectadas en las 21 respuestas del mantenedor, con su cierre. Detalle completo en `Contradicciones_decisiones.md`.

| ID | Contradicción | Cierre | Estado |
| --- | --- | --- | --- |
| CT-01 | «R1 sin fantasmas» vs «el temporal permanece hasta que decida» | **No era contradicción**: retención **acotada por selección**. Al deseleccionar, R1 restaura | ✅ Cerrada |
| CT-02 | Retirar F1 desconecta la publicación del Action | **«Más que retirar, dejar de darle soporte»**: código y UI intactos | ✅ Cerrada |
| CT-03 | Multi-armadura estaba en FUT | **Entra en R1**; arreglo solo del emisor, sin cambio de protocolo | ✅ Cerrada |
| CT-04 | «Se limpian al deseleccionar si no hubo keyframe» | Criterio real invertido: `is_cancelled` compara matrices, no la existencia de keyframe | ✅ Corregida |
| CT-05 | «En el Cliente se crea un Action» | Falso: `_get_action` es de solo lectura; el overlay no crea Actions | ✅ Corregida |
| CT-06 | ¿Quién crea las curvas? | El overlay del receptor, explícitamente; requerido por §3.6 FAST | ✅ Aclarada |
| CT-07 | Propiedad mal atribuida y omisión en la enumeración | Son 3 propiedades de Object, no 4; corregido en DD-03 | ✅ Corregida |
| CT-08 | DEC-13 no respondía a la pregunta | Tras reexplicar: **orientativa**, sin filtro de peso (DD-37) | ✅ Cerrada |
| CT-09 | La opción «c» de DEC-21 no estaba ofertada | Válida como decisión nueva | ✅ Aceptada |
| CT-10 | Retirar F1 invalida §4 del SRS y §0.3 del TDD | Reescritos con el banner de fuera de soporte | ✅ Cerrada |

**Errores propios retractados durante el trabajo**, registrados para que no se reintroduzcan:

| Error | Corrección |
| --- | --- |
| «Los fantasmas son huérfanos permanentes» | Se podan al siguiente apply del mismo Action. **Sobreviven el keyframe y la curva**, no solo la curva |
| «El texto de War Thunder es ajeno al usuario» | La analogía es **del mantenedor** (EM-01) |
| «Ninguna UI expone las contraseñas del preset» | Sí se exponen, en los diálogos `+` y ✎ de `operators.py` |
| «El botón peligroso es 🔓» | Es **✖**: un clic, sin diálogo, corta la replicación del nodo y su subárbol para todos |
| «El Cliente no puede cambiar su rango de frames» | Lo hereda al conectar y **después es suyo** |
| «Ocultar el campo de admin en el panel del Cliente» | Tal campo **no existe** en el flujo de conexión; la UI ya es correcta |
| «`is_node_readonly` está invertido, es un bug» | Doble inversión que **se cancela**; el comportamiento es correcto |
| Colisión de ID `D-42` | La decisión de purga se renombró a **D-50** |
| «El orden de correcciones de R1 no está escrito en ningún archivo» | **Falso.** Está en el TDD **§10.10** y en **§19** de este checklist. Lo que faltaba era colocar cuatro decisiones recientes en el TDD, no el orden entero |
| «D-48, D-49/D-49b y D-50 no están en ninguna fase» | Cierto **solo** para el TDD §10.10. **§19 de este checklist sí las coloca** (fases 1, 9 y 10). Afirmarlo sin comprobar este documento fue un error |
| «`sync_active_camera` es D-39» | Es **DD-39**. `D-39` es la identidad por UUID. El error estaba en UI-12 y en A-2 del checklist de release; ambos corregidos |
| «El manifiesto declaraba probada la 5.2.2» | El manifiesto **no declara versión probada**; solo `blender_version_min = "4.5.0"`. Rectificado también en `INFORME-VP13.md` §9 |
| «Los sitios con acceso literal a `WinMan` son cuatro» | Son **cinco**: faltaba `operators.py:386`. Corregido en RB-16, M-06 y el mapa de arquitectura |

---

## 23. Índice de trazabilidad

Todos los identificadores normativos y dónde encontrarlos en este documento.

| Familia | IDs | Sección |
| --- | --- | --- |
| Protegidos | PR-01…PR-18 | §2 |
| F2 | F2-01…F2-32 | §3 |
| F1 | F1-01…F1-05 | §4 |
| Sesión | SE-01…SE-16 | §5 |
| Identidad | I-01…I-12 | §6 |
| Aplicación | AP-10…AP-28 | §7 |
| Visibilidad | VI-01…VI-08 | §8 |
| Permisos | N-01…N-14 | §9 |
| Robustez | RB-10…RB-22 | §10 |
| UI | UI-10…UI-24 | §11 |
| Empaquetado | PK-10…PK-28 | §12 |
| Pruebas | QA-10…QA-15 | §13 |
| Known issues | KI-01…KI-11, todos normativos | §11 |
| Verificaciones | VP-01…VP-14 (VP-13 ejecutada) | §15 |
| Rendimiento | P-01…P-05 (P-05 solo en TDD §5.2 hasta ahora) | §10 RB-14, RB-23, RB-24 |
| IDs locales | VI-01…VI-08 (KI-10 dejó de ser local en TDD v4.5) | §0.3, §8 |
| PKU | D-28b, D-29…D-32 | §16 |
| Futuro | DD-10, DD-11, D-15, D-33, D-38 | §17 |
| Release | A-1, B-1…B-6 (A-2…A-8 en `RELEASE-CHECKLIST.md`) | §18 |
| Defectos de auditoría | A-01…A-06 | §3, §10 (mapeados abajo) |
| Defectos de datos | DEF-01, DEF-02, DEF-03 | §6 I-12, §9 N-06 |
| Hallazgos de UI | U-01…U-10 del atlas | §11 |
| Hallazgos de flujo | H-01…H-04 | §5 SE-12, §10 RB-18/RB-19, §8 |
| Enmiendas | E-01…E-12 | §21; absorbidas en TDD §2.6 y §17.K.4 |
| Erratas del TDD | 4 pendientes de reconciliar | §24 |

### 23.1 Mapa de los defectos de auditoría

| Defecto | Descripción | Dónde está en esta checklist | Fix |
| --- | --- | --- | --- |
| A-01 | Bloqueo de publicación tras confirmar | §10 RB-10, RB-11 | D-28a, fase 9b |
| A-02 | Persistencia de keyframes fantasma | §3 F2-23, F2-31 | D-02/03/04, fase 8 |
| A-03 | Cambio de armadura activa no detectado | §3 F2-14 | D-06 revisada, fase 9 |
| A-04 | Captura de keyframes fraccionarios | §3 F2-28 | D-07, fase 9 |
| A-05 | Transporte muerto no reiniciado | §10 RB-12 | D-08, fase 9 |
| A-06 | Sin backoff ante puerto ocupado | §10 RB-13 | D-09, fase 9 |

### 23.2 Mapa de los hallazgos de flujo

| Hallazgo | Descripción | Dónde está | Estado |
| --- | --- | --- | --- |
| H-01 | Purga al conectar contra D-40a | §5 SE-12 | D-50, ❌ falta |
| H-02 | Toggles de sincronización no documentados | §11 UI-11, §12 PK-25 | ✅ documentados |
| H-03 | El rango de frames se hereda, no se impone | §5 SE-06 | ✅ corregido |
| H-04 | El filtro por tipo retiene ediciones de Object | §10 RB-18 | 🔍 medir VP-10 |

---

## 23.d Nota de versión — v1.7

Este checklist pasa a **v1.7** por el **cierre de la fase 1**. Ocho filas de §9 pasan de ❌ a ✅: **N-05…N-12**. El recuento se re-mide: ✅ 66 → **74**, ❌ 81 → **73**; el total de filas no cambia.

**Evidencia del cierre:**

- Código: `0a0e511`, tres commits sobre `fase-01-inicio` (`5e05db9`). Archivos tocados: `operators.py`, `handlers.py`, `timers.py`, `tests/test_live_sync.py`. **`live_sync.py` no aparece.**
- Arnés en Blender 5.2.0 LTS con `--factory-startup`: base `f00d655` → `129/131`; HEAD → `164/166`. Los **mismos dos fallos** en ambos, y las 35 etiquetas nuevas son todas `AC-F1-…`. **Sin regresión automática.**
- Dos peers: AC-F1-7…11, RG-01…06, P11-a/b/c y control positivo del Host, **todos PASS** según hoja del mantenedor.

**Los dos fallos del arnés son deuda preexistente del overlay al confirmar** (`live_sync.py::_on_end`, `is_cancelled=False`), medida en la línea base. No bloquean el cierre de fase 1 y no se corrigen aquí.

**Observaciones preexistentes registradas durante la prueba** (no son regresiones; ver `DEFECTOS-PREEXISTENTES-R1.md`): transferencia de pose incompleta en `.blend` pesado, limpieza del overlay diferida al insertar keyframe, lag del Host solo en `.blend` pesado, log `rejected - owner is 'COMMON' ... and not common` engañoso, y **un crash `EXCEPTION_ACCESS_VIOLATION` al mover el keyframe temporal en el hueso que el Host estaba trabajando**. El crash queda **sin atribuir**: falta reproducirlo en `r1-base`.

---

## 23.c Nota de versión — v1.6

Este checklist pasa a **v1.6** por el cierre previo de fase 1: P11 aprobado, P9 excluido y D-49b reconciliada a favor del TDD. No cambia el recuento de estados porque no se implementa código ni se añaden filas nuevas; solo se actualiza la evidencia de filas existentes. El TDD vigente pasa a **v4.7**.

**Cambios aplicados en v1.6:**

- N-08/N-09/N-10: clases reales y punto de guarda consolidados; 🔓 en `invoke`, no en `execute`.
- N-11: el timer de anotación se cierra por DD-02/P8 en fase 1; la decisión de soporte de anotaciones queda separada.
- N-12: el ayudante único envuelve `can_publish(...)`; se registra la excepción de import.
- RB-21: P9 excluido explícitamente.
- §19: fase 1 lista para implementación con P1–P8 + P11.

---

## 23.b Nota de versión — v1.5

Este checklist pasa a **v1.5** por la misma razón que el TDD a **v4.6**: su contenido cambió después de haberse declarado v1.4 (fila `KI-11`, `VP-15` ejecutada, `F2-33` diferida, cita del TDD vigente) y **dos documentos distintos con el mismo número** es el defecto que se está eliminando. El remoto no tenía checklist, así que no hay colisión publicada; la subida es por coherencia con el TDD.

**Erratas de cita corregidas en v1.5.** Las filas `KI` del TDD están en **§11** («Defectos conocidos aceptados en la release 1.0.0»), no en §14 («Modelo de amenazas y seguridad»). Tres citas de este documento apuntaban a §14: el mapa de §23, la fila `KI-10` de §14-bis y el registro de erratas. Corregidas. **Los recuentos de estado se verificaron y son correctos**: 218 filas de trabajo, ❌81, ✅66, ⚪9. Dos intentos de recuento automáticos dieron falsos fallos —uno incluía §15, otro excluía `PKU-UI` por no terminar en dígitos—; el criterio queda fijado y comprobado por `verificar_docs.py`.

---

## 24. Erratas del TDD — aplicadas en v4.5

Detectadas al consolidar este checklist en la v1.3, cuando el TDD estaba en revisión y no se tocaba. El mantenedor autorizó después la consolidación, y **las tres erratas de hecho ya están aplicadas en el TDD v4.5**. La cuarta no era una errata: es una decisión de orden que sigue siendo suya.

| # | Dónde | Qué decía | Estado en TDD v4.5 |
| --- | --- | --- | --- |
| 1 | TDD **§10.10**, fases 1–13 | No colocaba **D-48**, **D-49/D-49b** ni **D-50** en ninguna fase | ✅ **Aplicada.** Fase 1 incorpora D-49/D-49b + D-11; fase 2, D-42; fase 7, la precedencia de U-05; fase 9, D-48; fase 10, D-50. Coincide con §19 de este checklist |
| 2 | TDD **§15.4**, fila `VP-09` | Remitía a «§17.K.8 **H-03**» para las físicas, y `H-03` es el rango de fotogramas heredado | ✅ **Aplicada.** Ahora cita «§17.K.8 **punto 3**, Físicas: planteamiento corregido» |
| 3 | TDD **§11** | Registraba `KI-01…KI-09`; el flicker de físicas no tenía número `KI` | ✅ **Aplicada.** `KI-10` es fila normativa del TDD. Dejó de ser ID local de este checklist |
| 4 | TDD **§10.10** fase 9 | `P-01` se corrige después de quitar fantasmas | 🟡 **Sigue pendiente, y no es una errata.** VP-13 midió que es la causa dominante del retardo y se arregla con una línea. El TDD v4.5 lo deja como **decisión de orden pendiente explícita**. La propone el asistente; **la aprueba el mantenedor** |

**Además, la consolidación v4.5 cerró defectos de coherencia interna del TDD que este checklist no había detectado**: `DD-04`/`DD-07` estaban definidas a la vez como vigentes (§9.4) y como retiradas (§9.10); `D-28a`/`D-28b` se definían dos veces, contra la regla de fuente única de §0.5; y `T-03` designaba dos cosas distintas (prueba de regresión y chequeo nocturno). Todo ello queda con **una sola definición por ID**.

**Ninguna de estas correcciones cambia el diseño.** Son errores de cita, de colocación o de duplicidad documental. El comportamiento especificado no se ha movido.

---

_Fin del checklist v1.7. Construido cruzando SRS v2.1.1, TDD v4.7, `MAPA-ARQUITECTURA_v1.0.md`, `MAPA-UI_v1.0.md`, `ROADMAP.md`, `Contradicciones_decisiones.md`, `RELEASE-CHECKLIST.md` y el código en `f00d655`. Los estados «hecho» y «falta» se verificaron por búsqueda en el código, no por memoria. Corrección aplicada durante la construcción: colisión de ID `D-42` resuelta renombrando la decisión de purga a `D-50`._
