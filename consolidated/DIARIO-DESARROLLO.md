# Diario de desarrollo — True Level: Playblast 1.0.0 (R1)

**Documento vivo. Solo para el repositorio de ingeniería. Nunca para el oficial.**
**Creado:** 20 nov 2026 · **Estado:** **FASE 1 CERRADA** el 25 nov 2026 en `0a0e511`; entradas 000–005; fases 2–13 sin aprobar
**Ámbito:** repositorio de ingeniería, hoy público por decisión del mantenedor. Ver §0.3.

---

## 0. Protocolo

Acordado con el mantenedor el 20 nov 2026, antes de escribir la primera línea de código de R1.

### 0.1 Para qué existe

El SRS y el TDD son **normativos**: dicen qué debe hacer el producto. Este diario es **histórico**: cuenta qué se intentó, qué pasó de verdad y por qué. Son cosas distintas y no deben mezclarse.

Un documento normativo que se mueve mientras se programa no sirve para decidir si el código es correcto: ante un resultado inesperado, la salida fácil es ajustar el documento al resultado en vez de admitir el fallo. Congelar el SRS y el TDD durante la implementación lo impide.

Y este diario guarda lo que normalmente se pierde: **los intentos que no funcionaron y su causa**. Es lo más caro de reconstruir meses después.

### 0.2 Qué toca el SRS y el TDD, y qué no

Cuatro clases de hallazgo. Solo una modifica los documentos normativos durante el trabajo.

| Clase | Dónde se registra | ¿Toca SRS/TDD? |
| --- | --- | --- |
| **Detalle de implementación** — el *cómo* se hizo | Diario | **No, nunca** |
| **Intento fallido** y su causa | Diario | **No** |
| **Divergencia de especificación** — el TDD manda X, la realidad exige Y | Diario, marcada `ERRATA` + §3 de este documento | **No durante la fase.** Se reconcilia en un único pase controlado al cerrarla |
| **Error factual del TDD** — número de línea, nombre de API, versión mal citada | Diario + corrección inmediata | **Sí**, parche menor, sin cambio de diseño |

**Por qué la tercera fila no se corrige al momento:** el TDD tiene que seguir siendo un objetivo fijo mientras se trabaja. Pero la divergencia no desaparece: queda en la lista de erratas (§3), explícita y acumulada. Al cerrar la fase se hace **un** pase de reconciliación con el diario como fuente. Así nunca se publica un TDD que se sabe falso, y tampoco se reescribe sobre la marcha.

**Por qué la cuarta sí:** si el TDD cita una línea que no es, dejarla mal no protege nada; solo hace perder tiempo buscando.

**Regla de cierre de fase.** Una fase de §10.10 del TDD no se cierra con erratas sin resolver. O se aplican, o se registran como known issue con su identificador y su justificación.

### 0.3 Privacidad — dónde vive y dónde no

Decisión del mantenedor: **el diario vive en el repositorio de ingeniería**. Nunca en el repositorio oficial.

`docs/` está excluido del `.zip` de la extensión (`blender_manifest.toml`, `paths_exclude_pattern`), **pero no del repositorio git**. Un diario acumula rutas del equipo, nombres de `.blend` y contexto personal, y todo eso queda visible en el repositorio donde se suba. Conviene saberlo, no evitarlo: la decisión de abajo lo acepta.

**Decisión del mantenedor (20 nov, posterior).** El repositorio de ingeniería sigue siendo público y **eso se acepta explícitamente**. Su razonamiento: nada de lo que él declare en público como owner de True Level: Playblast apuntará a ese repositorio; todo apuntará al oficial. Que alguien lo encuentre por su cuenta no se considera grave.

**El bloqueo queda levantado.** El diario puede subirse al repositorio de ingeniería tal como está, sin esperar a la release y sin ponerlo en privado.

**Decisión posterior del mantenedor (22 nov 2026): la documentación se queda en el espacio de trabajo del asistente.** No se sube al repositorio de ingeniería. El repo queda para el **código**; el TDD, el SRS, el checklist, este diario, la orden, los informes y los arneses de medición viven en el espacio de trabajo, que es la fuente de verdad.

**No contradice lo anterior**: la decisión del 20 nov levantaba un bloqueo de privacidad y decía dónde *podía* ir el diario; esta decide dónde *va*. Las tres reglas vinculantes de abajo siguen intactas —el diario nunca al repo oficial, ningún enlace oficial → ingeniería, y los README/LICENSE de `para-repo/` no se suben a ingeniería—.

**Consecuencia aceptada y registrada.** Los documentos del espacio de trabajo **no tienen historial de versiones**: no hay `git` para ellos, así que no existe un «deshacer» documental como el que sí tiene el código. Lo que se pierde es la trazabilidad de los cambios de documento; lo que se gana es que nada personal sale del espacio de trabajo. **El código sigue bajo git y sigue siendo el único que se versiona.**

**Efecto en el protocolo de fase.** El tag `fase-01-inicio` ya no necesita incluir documentación: marca el commit de código anterior al primer parche. La copia de staging `para-ingenieria/docs/` se **eliminó** por redundante —duplicaba 19 documentos que ya estaban en la raíz del espacio de trabajo, y dos copias del mismo documento derivan; es exactamente el defecto que corrigió la subida a TDD v4.6—. Se reconstruye con una copia si algún día se decide subirlos. `para-repo/docs/` se conserva: su destino es el repo **oficial**, no el de ingeniería.

**Lo que sigue siendo vinculante**, porque es lo que la decisión protege de verdad:

1. **El diario no va al repositorio oficial** (`SoilentDot`). Nunca, ni saneado.
2. **Nada en R1 ni en el repo oficial apunta al repositorio de ingeniería.** La dirección del enlace es lo que importa: oficial → ingeniería no existe. Ingeniería siendo descubrible por separado sí se acepta.
3. El `LICENSE` y los README de `para-repo/` apuntan a `SoilentDot` y **no se suben al repo de ingeniería**: crearían el enlace en la dirección prohibida.

**Consecuencia aceptada, registrada una sola vez.** Subir el diario a un repositorio público hace visibles las rutas del equipo y los nombres de `.blend` que contenga. Es coherente con lo que ya hay publicado en `docs/logs/` (37 archivos). Ver `RELEASE-CHECKLIST.md` U-3 y U-4 para el detalle de lo que ya es público hoy.

### 0.4 El bucle de trabajo

**Restricción verificada:** el asistente no dispone de Blender ni de `bpy` en su entorno. No puede ejecutar el addon. Comprobado el 20 nov 2026.

Por tanto el bucle no es «programar y verificar», sino:

1. **Criterio de aceptación primero.** Se escribe qué se espera observar **antes** de tocar el código. Va en la entrada, campo `ESPERADO`.
2. **Parche exacto.** Diff contra una revisión conocida, con archivo y línea.
3. **El mantenedor ejecuta.** Aplica, prueba y devuelve evidencia: consola, `.jsonl`, captura.
4. **Contraste.** Se compara lo observado contra el criterio previo, no contra una expectativa reescrita después.
5. **Nada se declara funcionando sin evidencia del mantenedor.** Esta regla es la que habría evitado las afirmaciones retractadas de la auditoría (`CHECKLIST-IMPLEMENTACION.md` §22).

**Medición antes de cambiar.** Cuando un cambio toque una ruta cuyo comportamiento ya se declaró correcto, se mide antes y después con el mismo arnés. El patrón de `medicion_livesync.py` (VP-13) es reutilizable: observación pura, envuelve métodos en runtime, no modifica el addon, restaura al parar.

### 0.5 Identificadores

Una entrada por commit. Los nombres ya están fijados en el TDD **§10.11 (D-36)**, y el orden de las fases en **§10.10**:

`identidad-adopcion` · `host-only` · `payload-modificadores` · `imagenes-packed` · `apply-idempotente` · `borrados-explicitos` · `flags-linkado` · `sin-fantasmas` · `correcciones-puntuales` · `onboarding` · `handshake` · `packaging` · `diagnostico-pruebas`

Si un commit necesita más de un intento, las entradas se numeran: `sin-fantasmas.1`, `sin-fantasmas.2`. **Los intentos fallidos no se borran ni se reescriben**: se cierran con su veredicto y se abre la siguiente.

---

**Comprobación de cierre de fase.** Antes de dar una fase por cerrada, ejecutar `python3 verificar_docs.py repo`. Verifica que ningún ID tenga dos definiciones, que las citas `archivo.py:línea` sigan dentro de rango, que las tablas estén alineadas, que §10.10 del TDD y §19 del checklist coloquen las mismas decisiones en las mismas fases, y que la cobertura de IDs siga siendo completa. Si algo falla, se registra aquí antes de tocar nada.

### 0.6 Línea base y tags

**Decisión del mantenedor, 20 nov 2026.** El punto de partida se identifica con un **tag de git**, no con un número de versión. El manifiesto ya declara `1.0.0` (`D-19`) y seguirá declarándolo durante toda la R1, así que el número no distingue el antes del después. El tag sí.

| Tag | Commit | Qué fija |
| --- | --- | --- |
| **`r1-base`** | **`f00d655`** | La línea base del código. Es el commit al que apuntan las citas `archivo.py:línea` del TDD |
| `tdd-v4.6` *(opcional)* | el commit donde aterrice el TDD v4.6 | La línea base del documento, si se quiere separar del código |
| **`fase-NN-inicio`** | commit **antes** del primer parche de la fase | Referencia para deshacer un error **sin** perder la documentación vigente |
| `r1-fase-NN` | cierre de cada fase | Ancla mecánica de cada entrada del diario. **Adoptado: `r1-fase-01` → `d62755a`** |

**Creación** — la ejecuta el mantenedor, en el repositorio de ingeniería:

```
git tag r1-base f00d655
git push origin r1-base
```

Tag **ligero** a propósito: no guarda nombre ni correo del que lo crea. Un tag anotado (`-a`) sí los guardaría. `git push` a secas **no** sube tags.

**Comprobación de que el código no se ha movido** — sirve en cualquier momento y es la respuesta a «¿cambié algo sin darme cuenta?»:

```
git diff --stat r1-base..HEAD -- "*.py"
```

**Salida vacía = ningún `.py` ha cambiado.** Si aparece algo, eso es exactamente lo que se ha tocado. Mientras la salida esté vacía, las citas del TDD siguen siendo válidas sin renumerar.

**Reversión — no usar `git checkout r1-base`.** `r1-base` es el ancla del **código**, no una foto del repositorio deseable: en `f00d655` la raíz tenía 25 archivos, con el legado y los reportes de sesión que después se movieron a `docs/`. Volver ahí desharía esa limpieza. Para deshacer un error de programación se restauran **solo los archivos de código**:

```
git restore --source=r1-base -- handlers.py timers.py operators.py
```

Deja el resto del repositorio intacto. Si el error ya está commiteado, `git revert <sha>` lo deshace **dejando constancia**, que es lo que exige §0.2 sobre los intentos fallidos; `git reset --hard` los borra y no se usa.

**Tag de inicio de fase.** Antes de aplicar el primer parche de una fase se marca el commit de arranque:

```
git tag fase-01-inicio
git push origin fase-01-inicio
```

Ese tag **sí** incluye toda la documentación vigente, y es la referencia natural para «volver a antes de equivocarme» dentro de la fase: `git restore --source=fase-01-inicio -- "*.py"`. `r1-base` queda para comparar el avance total de la R1 y para resolver las citas del TDD.

Un tag es fijo **por convención**, no por candado: `git tag -f` puede moverlo, así que no se fuerza nunca.

**Dónde vive esto:** en este diario, que es proceso. **No se acuña un `D-xx` nuevo**: no es una decisión de diseño del producto y §9 del TDD es la fuente normativa de decisiones, no de convenciones de repositorio.

---

## 1. Plantilla de entrada

```
## <nombre-de-commit> · fase <n> · intento <k>
Fecha:            · Revisión base: · Parche:
Estado:           ABIERTA | CERRADA

HIPÓTESIS      qué se creía que causaba el defecto
CAMBIO         qué se tocó, archivo:línea
ESPERADO       criterio de aceptación fijado ANTES de aplicar el parche
OBSERVADO      evidencia del mantenedor, sin interpretar
VEREDICTO      funcionó | no funcionó | funcionó a medias
POR QUÉ        causa, si no funcionó o funcionó a medias
ERRATA         ninguna | SRS §x.x | TDD §x.x   → pasa a §3
SIGUIENTE      qué se intenta ahora, o cierre
```

`OBSERVADO` se rellenó con lo que el mantenedor reportó, literal. La interpretación va en `VEREDICTO` y `POR QUÉ`. Separarlas es lo que impide que una expectativa se disfrace de resultado.

---

## 2. Entradas

### 000 · Línea base — **ABIERTA (20 nov 2026)**

El mantenedor autorizó **empezar la fase 1 mientras el TDD sigue en revisión**. Se congela solo el alcance de la fase en curso (DD-02, D-11, D-49, D-49b), no el documento entero. **Enmienda del 22 nov 2026: el alcance congelado se amplió con D-51** — ver entrada 001. La congelación original no se reescribe; queda como estaba y la ampliación se registra aparte. Línea base fijada:

| Campo | Valor fijado |
| --- | --- |
| Revisión del código | `f00d655`, tag **`r1-base`**; **73/73 `.py` idénticos** al auditado, reverificado en remoto `f7c5449`. **Este es el punto de retorno** (§0.6) |
| TDD | **v4.5**, *en revisión*. Congelado **solo** el alcance de la fase 1 (§9.1 D-11/D-49/D-49b, §9.4 DD-02, §10.5) |
| SRS congelado | **v2.1.1**, cerrado por el mantenedor |
| Orden de fases | **solo fase 1 aprobada**; el resto se decide al cerrarla. `P-01` sigue en la fase 9 |
| Arnés de medición | `medicion_livesync.py`, verificado |

**A la apertura, el código sigue intacto**: los parches de `ORDEN-FASE-1.md` están escritos pero **no aplicados**. Este es el punto al que volver si algo se rompe. La primera entrada de cambio real será la 001.

### 001 · Ampliación de alcance de la fase 1 — D-51 · **DECIDIDA y REVERTIDA el mismo día (22 nov 2026), código sin tocar**

> **Esta entrada no se reescribe.** La decisión se tomó y se deshizo el mismo día; la reversión está en la entrada **002**. Se conserva tal cual para que el razonamiento de ida quede a la vista, como exige §0.

**No es una entrada de cambio de código.** Es el registro de una decisión de alcance, que el protocolo exige dejar por escrito antes del parche.

**Qué se decidió.** Dos cosas, en el mismo acto:

1. **Revisar el umbral de VP-15 a términos absolutos** e implementar D-51 en la **variante B**.
2. **Ampliar la fase 1** con D-51, en lugar de esperar a la fase del overlay.

**Criterio fijado antes de medir, y por qué se revisa.** `MEDICION-VP15.md` §5 fijó `B − A ≲ 1 µs` como umbral de irrelevancia. **Salió +2,90 µs: el umbral no se cumple en su letra.** Se revisa porque **lo construí sobre una premisa falsa**: estimé ~430 inserciones/s por hueso multiplicando el scrub del Host por 10 canales, cuando **P-01 fija el Cliente en 8,22 apply/s** — medido: **55,5 inserciones/s, 7,7× menos**. En términos absolutos el coste es **17,6 µs por tick sobre 121,7 ms de presupuesto (0,014 %)**. **Queda constancia de que el criterio se movió después de ver el número**, con la razón a la vista, y de que lo aprobó el mantenedor y no yo.

**Evidencia que sostiene la decisión.** `INFORME-VP15.md`: delta estratificado por `nkeys` (+2,90 µs), positivo en las cuatro ventanas temporales, desplazamiento de toda la distribución (p10…p99) y **control negativo involuntario** en la rama `fast` —código idéntico en A y B— con delta de **+0,21 µs**, que fija el suelo de ruido.

**Lo que se recomendó y no se tomó.** Se recomendó **no** ampliar la fase 1: mezcla un cambio visual con las guardas de rol y obliga a tocar `live_sync.py`, el camino caliente y la sede de RG-01…RG-06. **El mantenedor eligió ampliar.** Se registra la recomendación y la decisión, sin reescribir ninguna de las dos.

**Mitigaciones acordadas en la orden.** P10 en **commit aislado y aplicado el último**, cuando RG-01…RG-06 ya hayan pasado con P1–P8. **RG-07** nuevo: la forma de la curva debe quedar idéntica salvo el campo `type`. **AC-F1-13/14/15** nuevos. Reversión selectiva de un solo archivo: `git restore --source=r1-base -- live_sync.py`.

**Erratas del arnés corregidas en el mismo acto** (`medicion_vp15.py`, 375 → 412 líneas): `Rec` no guardaba `self.path` → `AttributeError` al final del resumen; `rec.close()` sin `finally` → **89 registros perdidos** de la cola del buffer; el resumen no estratificaba → produjo un titular espurio de +2,7 µs por paradoja de Simpson. Añadidos `flush` cada 250 filas y registro de la versión de Blender. **El método original sí quedó restaurado**: `stop()` lo reasigna antes del resumen.

**Estado del código: intacto.** Ningún parche aplicado. `git diff --stat r1-base..HEAD -- "*.py"` debe seguir vacío.

### 002 · Reversión de la ampliación — D-51 sale de la fase 1 · **22 nov 2026, código sin tocar**

**Qué pasó.** El mantenedor expresó una duda concreta: *«no sé si va a romper lo que ya funciona»*. Se investigó en el código antes de responder, y la duda **resultó tener una base real**, aunque no donde parecía.

**Cuatro miedos descartados por lectura:**

| Miedo | Evidencia |
| --- | --- |
| Keyframes reales del Host marcados | `_tick` bifurca `if self._is_host: … else: self._drain_inbox()` (`live_sync.py:1537-1544`). `_set_keyframe` es **inalcanzable en el Host** |
| Limpieza rota | `_restore` decide por `backup["created"]`, restaura solo `co`/handles (`:1359-1372`), **nunca toca `type`** |
| Forma de la curva alterada | Único `.type` del código de overlay/Action: `bl_action.py:199`, en el load |
| Publicación por la ruta principal | Ya cerrada: `can_publish`, `handlers.py:157-158` |

**Una alarma que no llegó a darse.** Se sospechó de `ContinuousActionPushTimer` (`timers.py:449-465`, `commit`+`push` sin guarda de rol). **Nunca se instancia.** El TDD **ya lo tenía registrado** en la tabla de temporizadores, en M-04 y en §17: no era hallazgo nuevo. Se comprobó antes de afirmarlo.

**La fuga que sí existe.** `update_external_dependencies` (`handlers.py:80-95`) **no pasa por `can_publish`**: filtra por *ownership* y publica Actions. `type` viaja (`bl_action.py:40`) y se escribe en el receptor (`:199`). **El azul puede llegar al Dope Sheet del Host**, y persistir si el animador keyea después ese frame. La cierra el parche de `handlers.py:333`.

**Decisión: diferir D-51, sin fase asignada.** No por riesgo alto —está acotado estructuralmente— sino por **coste de diagnóstico**: D-51 toca `_set_keyframe`, el mecanismo exacto de **RG-02** y **RG-03**. Aplicarla junto a las guardas de rol dejaría dos sospechosos indistinguibles si esas regresiones fallan. El beneficio del azul es puramente visual; aplazarlo no cuesta nada.

**Qué se conserva.** Nada se tira: el parche, **AC-F1-13/14/15**, **RG-07**, el análisis de riesgo y un criterio nuevo **AC-F1-16** (*el azul no debe aparecer en el Dope Sheet del Host*, a comprobar en un `.blend` desechable) están íntegros en **`ORDEN-FASE-1.md` §8**. La orden vuelve a **P1–P8, tres archivos, dos commits**.

**Precondición dura registrada para cuando se retome:** las rutas de publicación del Cliente deben estar cerradas y verificadas **antes** de aplicar D-51. No es una preferencia de orden.

**Estado del código: intacto en todo momento.** Ni la ampliación ni su reversión tocaron un solo `.py`. `git diff --stat r1-base..HEAD -- "*.py"` debe seguir vacío.

### 003 · Cierre previo de fase 1 y consolidación documental · **25 nov 2026, código sin tocar**

**Qué pasó.** El mantenedor preguntó si fase 1 estaba lista para implementarse y qué TDD era la fuente buena. Se compararon los remotos: el TDD del repo de ingeniería y el del workspace son semánticamente el mismo v4.6; la diferencia era de formato. El workspace tiene además SRS v2.1.1, mientras el repo de ingeniería conserva SRS v2.1. Se confirmó que la fuente de verdad documental es el workspace y el código vive en el repo de ingeniería.

**Tres decisiones cerradas antes del primer parche:**

| Punto | Decisión | Efecto |
| --- | --- | --- |
| P11 | Aprobado | Entra en fase 1. Guarda solo el bloque `porcelain.rm` dentro de `sanitize_deps_graph`; no toca la re-resolución de punteros del Cliente |
| P9 | Excluido | El check defensivo `node is None` no se toca en fase 1; candidato futuro con criterio propio |
| D-49b | Reconciliada a favor del TDD | 🔓 se guarda en `invoke`, antes del diálogo, y en `execute` como blindaje, usando `can_publish(...)`. El Cliente recibe aviso y el diálogo no se abre |

**Consecuencia técnica menor.** La orden decía que ningún parche añadía imports. Con D-49b reconciliada al TDD, `operators.py` necesita importar `can_publish` o `handlers`. Se registra como única excepción de imports de fase 1.

**Consolidación aplicada.** TDD pasa a **v4.7**; checklist a **v1.6**; `ORDEN-FASE-1.md` queda con P1–P8 + P11, P9 excluido y D-49b en `invoke`. D-51 queda con estado **DIFERIDA · sin fase** en la tabla normativa del TDD, coherente con el texto y la orden. No se implementa código en esta entrada.

**Estado del código: intacto.** `git diff --stat r1-base..HEAD -- "*.py"` debe seguir vacío. La fase 1 queda lista para implementación; el siguiente cambio real será el primer parche de código.

**Tag de inicio creado.** El mantenedor crea `fase-01-inicio` en `5e05db9` y confirma el 25 nov 2026 que `git diff --stat r1-base..5e05db9 -- "*.py"` está vacío. Ese es el punto de retorno de la fase.

---

---

### 004 · Fase 1 aplicada y primer arnés · **25 nov 2026, P0–P8 + P11 + tests AC-F1**

**Qué pasó.** El mantenedor creó `fase-01-inicio` en `5e05db9` y aplicó los tres parches de fase 1 en commits aislados: P0–P5 (`operators.py`), P6–P8 + P11 (`handlers.py`, `timers.py`) y los tests automáticos AC-F1-1…6 (`tests/test_live_sync.py`). Ejecutó el arnés en **Blender 5.2.0 LTS** (hash `fbe6228777e7`, build 2026-07-14) y entregó la salida literal.

**Resultado del arnés: `164/166 checks passed` · `RESULT: FAIL`.** Es la primera medida real del denominador: el «52/52» heredado nunca fue verificado. Con los 35 checks nuevos, la línea base del arnés era de **131 checks**.

**Los 35 checks de AC-F1-1…6 pasan todos.** En particular AC-F1-2, el criterio decisivo: en Cliente, commit, ✖, 🔓 (invoke y execute) y armado de toggle devuelven `CANCELLED`, emiten `WARNING`, **el contador de llamadas a `porcelain` es 0** y el diálogo de 🔓 no se abre. AC-F1-3 confirma que el Host emite las mismas llamadas de antes. AC-F1-4/5 confirman que no hay gating de UI. AC-F1-6 confirma que el desarmado sigue siendo local.

**Los dos fallos son del overlay, no de la fase 1:**

| Check fallido | Dónde | Qué ejercita |
| --- | --- | --- |
| `curves we created are removed on confirm` | `test_pose_overlay` | `live_sync.py::_on_end` con `is_cancelled=False` |
| `confirm leaves no orphan keyframe` | `test_pose_overlay` | la misma ruta |

Ambos viven en `live_sync.py`, archivo que **la fase 1 no toca**, y describen el hueco ya registrado en el análisis de R1: al confirmar, el overlay se retiene en lugar de podarse. **Hipótesis fuerte: fallos preexistentes.** Pero es hipótesis, no evidencia: falta ejecutar el arnés en `r1-base` y comparar. Hasta entonces no se afirma que la fase 1 no los causó.

**Ruido de entorno registrado.** La sesión de Blender del mantenedor tiene otros addons cargados que fallan al registrar/desregistrar: `DeepBump-7` (`ImportError` de `onnxruntime`), `VRM_Addon_for_Blender` (`ShaderNodeTexPointDensity` no existe en 5.2), `BlenderGPT-main` y `rigify`. También está instalada la extensión `true_level_playblast`, que colisiona en el unregister. Nada de eso lo causa la fase 1, pero **contamina el diagnóstico**: las próximas ejecuciones deberían usar `--factory-startup`.

**Repetición con `--factory-startup` (HEAD).** El mantenedor repitió el arnés en HEAD con entorno limpio: **`164/166 checks passed`**, los **mismos dos fallos** de overlay, `Unregister ... ok` y sin tracebacks de addons ajenos. Queda confirmado que el ruido de la primera ejecución era del entorno, no del código, y que el resultado de la fase es estable.

**Arnés en la línea base — ejecutado.** El mantenedor creó un worktree en `f00d655` (`git worktree add --detach ..\addon-r1-base r1-base`) y ejecutó el arnés con `--factory-startup`: **`129/131 checks passed`**, `RESULT: FAIL`, con exactamente los mismos dos fallos de overlay.

**Atribución cerrada por comparación literal de etiquetas.** Se compararon las líneas `ok -` de ambas ejecuciones: **130 en base, 165 en HEAD**; **ninguna etiqueta de la base desaparece en HEAD**, y las **35 etiquetas nuevas son todas `AC-F1-…`**. El `+1` de cada recuento respecto al denominador es la línea `ok - addon unregistered cleanly`, que no cuenta como check.

| Ejecución | Commit | Entorno | Resultado | Fallos |
| --- | --- | --- | --- | --- |
| Base | `f00d655` (`r1-base`) | `--factory-startup` | `129/131` · FAIL | los 2 del overlay |
| HEAD | `0a0e511` (fase 1) | `--factory-startup` | `164/166` · FAIL | los mismos 2 |

**Conclusión medida, no supuesta: la fase 1 no introduce ninguna regresión automática.** Los dos fallos son **deuda preexistente del overlay al confirmar** (`live_sync.py::_on_end`, `is_cancelled=False`), fuera del alcance de esta fase. Quedan registrados como defecto abierto del overlay, no como fallo de fase 1. **No se tocan aquí**: hacerlo mezclaría el diagnóstico, igual que se decidió con D-51.

**Pendiente inmediato.** Pruebas de dos peers AC-F1-7…11 y RG-01…06, más undo/redo en Cliente por P11. **La fase 1 no se declara cerrada** hasta tener esa evidencia.

---

### 005 · CIERRE DE FASE 1 — dos peers en verde · **25 nov 2026, `0a0e511`**

**Qué pasó.** El mantenedor ejecutó la prueba de dos peers completa (`PRUEBA-FASE-1-DOS-PEERS.md`) en Blender **5.2.0 LTS**, con un `.blend` real de personaje animado y el Cliente conectando desde un `.blend` fresco. Devolvió la hoja con los cuatro bloques en **PASS** y documentó, por iniciativa propia, varios defectos que ya existían antes de los parches.

**Evidencia de cierre:**

| Bloque | Criterios | Resultado |
| --- | --- | --- |
| A · el Cliente no publica | AC-F1-7, 8, 9, 10, 11 | **PASS** |
| B · regresión | RG-01…RG-06 | **PASS** |
| C · undo/redo en Cliente (P11) | P11-a, P11-b, P11-c | **PASS** |
| D · control positivo del Host | H-a, H-b, H-c | **PASS** |

**Alcance respetado.** Tres commits sobre `fase-01-inicio` (`5e05db9`) hasta `0a0e511`. Archivos: `operators.py`, `handlers.py`, `timers.py`, `tests/test_live_sync.py`. **`live_sync.py` no aparece**, ni `replication/`, ni `ui.py`. Sin cambios de UI.

**Conclusión.** DD-02, D-11, D-49 y D-49b quedan **implementadas y verificadas**. El Cliente ya no publica por ninguna de las rutas auditadas. El Host conserva exactamente sus llamadas anteriores. **La fase 1 se cierra.**

**Defectos preexistentes registrados, no corregidos.** El mantenedor los observó durante la prueba y los atribuye a la versión previa. Se registran en `DEFECTOS-PREEXISTENTES-R1.md` con IDs locales `OBS-F1-01…07`: transferencia de pose incompleta en `.blend` pesado (mejora al seleccionar todos los huesos con `A`), limpieza del overlay diferida hasta insertar keyframe, lag del Host solo en `.blend` pesado y solo hosteando, log engañoso `owner is 'COMMON' ... and not common`, los 2 checks del overlay al confirmar, y el placeholder `{e}` sin formatear. **Ninguno entra en fase 1.** RG-01/03/06 se marcaron PASS precisamente porque el comportamiento es idéntico al previo, que es lo que exige el criterio.

**Un hallazgo queda SIN ATRIBUIR: OBS-F1-05.** Durante AC-F1-11, al mover el keyframe temporal en el hueso que el Host estaba trabajando, el Cliente crasheó con `EXCEPTION_ACCESS_VIOLATION` en `ntdll.dll`. **No se ha reproducido en `r1-base`**, así que no se afirma que sea preexistente ni que lo cause la fase 1. AC-F1-11 se marcó PASS porque su criterio —el Action no se publica desde el Cliente— se cumplió; el crash es adyacente. **Protocolo de atribución escrito en el registro**: repetir el escenario 3 veces en cada versión con `.blend` desechable y guardar el `.crash.txt` con el stack. Tiene prioridad sobre abrir cualquier fase nueva.

**Verificación documental.** Checklist a **v1.7**: N-05…N-12 pasan de ❌ a ✅; recuento re-medido ✅ 66 → **74**, ❌ 81 → **73**, total de filas sin cambio (218 trabajo + 15 VP + 22 históricas = 255). §19 marca la fase 1 como cerrada. `python3 verificar_docs.py repo` → **TODO CORRECTO**.

**Addendum al cierre — stack del crash recibido.** El mantenedor aportó `blender.crash.txt` de OBS-F1-05. La pila es **exclusivamente del backend Vulkan de Blender**: `vmaUnmapMemory` → `VKBuffer::~VKBuffer` → `VKStorageBuffer` → `draw::overlay::Armatures::begin_sync` → `DRW_draw_view` → `WM_main`. **`# Python backtrace` vacío**: ningún frame de Python. Driver AMD (`amdvlk64.dll`) presente en decenas de hilos. Lectura de `0xFFFFFFFFFFFFFFFF` en el destructor de un buffer del overlay de armaduras. **Queda descartado el código Python de la fase 1 como lugar del fallo**; la hipótesis fuerte es backend Vulkan + driver AMD, disparado por el cambio frecuente de datos de armadura. Falta la prueba barata: repetir con **GPU Backend = OpenGL**, y reproducir en `r1-base`. Análisis completo en `DEFECTOS-PREEXISTENTES-R1.md`.

**Addendum 2 — OBS-F1-05 ATRIBUIDO: PREEXISTENTE. Hipótesis Vulkan falsada.** El mantenedor reprodujo el crash **en `addon-r1-base` (`f00d655`, sin parches)** y **con el backend OpenGL**. Por tanto: **no lo causa la fase 1**, y **la hipótesis «Vulkan + driver AMD» queda descartada**. Se registra la reversión en lugar de borrarla, como exige §0.2.

El stack con OpenGL es mucho más diagnóstico: `MEM_lockfree_freeN` → `BKE_fcurve_free` → `animrig::StripKeyframeData::~StripKeyframeData` → `bke::action_free_data` → `deg::deg_free_eval_copy_datablock` → `deg_update_eval_copy_datablock` → hilo TBB del depsgraph → `WM_main`. Mismo acceso inválido de lectura, `# Python backtrace` vacío otra vez. **Es la firma de un use-after-free / doble liberación de FCurve** al destruir la copia evaluada de un Action.

**Hipótesis fundada en código, pendiente de medir:** los dos sitios que borran curvas son `bl_types/bl_action.py:483` (poda de curvas ajenas al dump durante `BlAction.load`) y `live_sync.py:1379` (retirada de las curvas creadas por el overlay). El escenario —arrastrar el keyframe temporal en el Dope Sheet mientras llega un Action que se recarga— pone un puntero vivo del editor sobre una curva que el applier puede estar liberando. El propio comentario de `push_animation_dependencies` ya documenta que cada payload forzado reconstruye el Action y destruye el temporal.

**Familia:** vida media de las curvas del overlay — X-01, D-02/D-03/D-04 (fase 8) y la fase del overlay. **No es un defecto de permisos.** Fase 1 sigue cerrada; no lo causa ni lo arregla. **Propuesta, no decisión:** tratarlo antes de abrir la fase del overlay, porque es el único defecto conocido que tira Blender.

**Addendum — OBS-F1-08.** El log del Cliente repite en cada apply `image 'hiikaiti.mp4' points to a missing file` en la caché de la extensión. Es una instancia observada de **DD-13 / DD-06** (imágenes empaquetadas y caché), ya asignadas a la **fase 4**. **El mantenedor lo clasifica como problema pequeño**: severidad Baja. Registrado, no corregido.

**Trabajo detenido por decisión del mantenedor (25 nov 2026).** Cerrada la fase 1 y atribuido el crash, el mantenedor elige **parar y consolidar**: no se abre fase 2, ni investigación del crash, ni VP-10. Nada queda a medias: no hay parches sin aplicar ni criterios sin contrastar. Resumen de cierre en `CIERRE-FASE-1.md`.

**Addendum 4 — ancla de cierre y regla de evidencia.** El mantenedor comprueba antes de etiquetar: `git show --stat HEAD` confirma que el commit `d62755a` *Documentación de la fase 1* añade solo cuatro archivos bajo `docs/logs/fase1/` y **ningún `.py`**. `git diff --stat r1-base..HEAD -- "*.py"` devuelve exactamente `handlers.py` (14), `operators.py` (37), `tests/test_live_sync.py` (298) y `timers.py` (2): **343 inserciones, 8 supresiones, y `live_sync.py` ausente**. Con eso el HEAD de cierre es `d62755a` — no `0a0e511`, que era solo el commit de tests — y el mantenedor crea y publica el tag **`r1-fase-01` → `d62755a`** en `origin` (`Devangel-gonzalez/blender-sync`). Confirmado por `git rev-parse --short r1-fase-01` → `d62755a`. Ancla mecánica de esta entrada.

**Regla de ubicación de documentos, reconciliada.** La decisión del 22 nov («la documentación se queda en el espacio de trabajo») sigue en pie para los **documentos normativos**: SRS, TDD, checklist, orden, diario e informes viven solo aquí. Lo que el repo de ingeniería recibe es **evidencia de fase** — hojas de prueba, logs de arnés y `.crash.txt` en `docs/logs/faseN/`. No hay contradicción: la evidencia describe el código y conviene tenerla junto a él; los documentos normativos seguirían derivando si existieran en dos sitios. Detalle menor registrado: `fase1-harness.txt` entró como binario porque PowerShell lo escribió en UTF-16.

**Addendum 3 — protocolo de aislamiento del crash, sin código.** El mantenedor pidió continuar. Se elabora `PROTOCOLO-OBS-F1-05.md`: cuatro experimentos de una sola variable cada uno para discriminar entre los cuatro borrados candidatos, todos leídos en el código —`bl_action.py:483` (`fcurves.remove` de curvas ajenas al dump), `bl_action.py:510` (`slots.remove`), `bl_action.py:171` (`keyframe_points.remove` dentro de `load_fcurve`) y `live_sync.py:1379` (retirada de curvas creadas por el overlay)—. **No contiene parches ni modifica ningún `.py`.** Se registra que C1/C2/C3 viven en `bl_types/`, fuera de los tres archivos de fase 1, por lo que cualquier corrección futura exige autorización explícita de alcance.

**Qué NO se hace al cerrar.** No se aprueba ninguna fase siguiente: las fases 2–13 siguen sin autorización. No se adelanta `P-01`. No se toca `H-04` antes de VP-10. D-51 sigue diferida sin fase.

---

## 3. Registro de erratas

Divergencias entre lo que el TDD/SRS prescriben y lo que la implementación demostró.

Se aplica en un único pase al cerrar cada fase (§0.2). Ninguna se borra: si se decide no aplicar una, se marca `NO APLICADA` con su justificación y su identificador de known issue.

| # | Entrada de origen | Documento y sección | Qué prescribe | Qué se observó | Estado |
| --- | --- | --- | --- | --- | --- |
| E-001 | 000 | TDD §9.1, fila `D-49` | Nombraba el punto de intervención como `SessionDatablockCommit.execute` | **Esa clase no existe.** La real es `SessionCommit` (`operators.py:812`), con `bl_idname = "wm.session_datablock_commit"`. El identificador de operador era correcto; el nombre de clase no | **APLICADA** en TDD v4.5 (error factual, §0.2: se corrige de inmediato). Cero impacto de diseño |
| E-002 | — | CHECKLIST §23, fila `KI-10` de §14-bis y §24 errata 3 | Citaban las filas `KI` del TDD en **§14** | **§14 es el modelo de amenazas.** Las filas `KI` viven en **§11**, «Defectos conocidos aceptados en la release 1.0.0» (`TDD:1651`). Tres citas corregidas en checklist v1.5 | **APLICADA (22 nov 2026)** |
| E-003 | — | `SRS.md` footer | Decía «Fin del SRS v2.1» con encabezado **2.1.1** y changelog «v1 → v2.1.1» | Errata de footer, **sin cambio de contenido**. El SRS sigue cerrado en 2.1.1 | **APLICADA (22 nov 2026)** |
| E-004 | — | TDD §15.1 y árbol de §4; `MAPA-ARQUITECTURA` | «52/52 checks en Blender 4.5 y 5.1» presentado como hecho | **Heredado del upstream, sin verificar.** Medido: 22 funciones `test_`, 123 `check()`, 0 `assert`; el arnés cuenta checks, no funciones, y el denominador real exige ejecutarlo. 4.5 y 5.1 no son las plataformas del mantenedor. Marcado como sin respaldo | **ACOTADA (22 nov 2026)**, no resuelta: falta ejecutar el arnés |
| E-005 | 002 | CHECKLIST fila `F2-33` | Una edición mía dejó el texto «**Fase 1** …, no entra en la fase 1», autocontradictorio | Detectado al releer, no por el verificador —que comprueba estructura, no sentido—. Fila reescrita entera | **APLICADA (22 nov 2026)** |
| E-006 | 003 | `ORDEN-FASE-1.md` P3 vs TDD §17.L.8 | La orden colocaba la guarda de 🔓 en `execute` con un predicado basado solo en `is_host()` | El TDD normativo exige `invoke` antes del diálogo y `can_publish(...)`. Se reconcilió a favor del TDD; el diálogo no se abre en Cliente | **APLICADA (25 nov 2026)** en orden, TDD v4.7 y checklist v1.6 |
| E-007 | 003 | TDD §9.1, fila `D-51` | La tabla normativa decía estado `R1` aunque el texto, la orden y el diario la dejan diferida sin fase | Incoherencia de estado, no de diseño. Se cambió la celda de estado a `DIFERIDA · sin fase` | **APLICADA (25 nov 2026)** en TDD v4.7 |

---

## 4. Cola de trabajo — sin resolver

El orden de ejecución existe en el TDD **§10.10** (catorce fases) y coincide con §19 del checklist, verificado fase por fase. **El hueco de colocación está cerrado** en TDD v4.5: D-49/D-49b en la fase 1, D-42 en la 2, D-48 en la 9, D-50 en la 10.

**Resuelto el 20 nov 2026:** el mantenedor aprobó **solo la fase 1** y decidió el resto al cerrarla. **Resuelto el 25 nov 2026:** P11 aprobado, P9 excluido y D-49b reconciliada al TDD. La orden de fase 1 queda cerrada para implementación con P1–P8 + P11.

El hueco de orden que sigue abierto es:

1. **Adelantar o no el lote barato.** `P-01` sigue en la fase 9 pese a que VP-13 midió que es la **causa dominante** del retardo del keyframe temporal y se corrige cambiando un `0.1` por un `0.01` (`live_sync.py:270`). Moverla no arrastra a `D-28a`, que sí debe ir después de la fase 8 por una razón distinta (la poda de fantasmas). **No está aprobado.**

El TDD sigue «En revisión por el mantenedor», pero el alcance de fase 1 está congelado y autorizado. El protocolo de §0 permite empezar por una fase mientras el documento general sigue en revisión.

**Verificaciones previas — actualizado el 22 nov 2026.** Hay **quince** `VP`; **dos ejecutadas** (`VP-13` y `VP-15`) y **trece pendientes**, todas requieren Blender. **La fase 1 no tiene puerta propia**: sus cuatro decisiones (DD-02, D-49/D-49b, D-11) no las cita ninguna VP. Heredó brevemente la de `VP-15` al ampliarse con D-51, y la devolvió al revertirse la ampliación el mismo día (entrada 002). La **fase 7 está gated por seis** (VP-01, VP-02, VP-04, VP-05, VP-06, VP-07), mientras que la **fase 7 está gated por seis** (VP-01, VP-02, VP-04, VP-05, VP-06, VP-07). Se pueden ir resolviendo por lotes conforme se acerque cada fase; no hace falta tenerlas todas antes del primer commit.

La fase 1 tiene orden aprobada, orden de trabajo escrita y cierre previo consolidado (`ORDEN-FASE-1.md`, TDD v4.7, checklist v1.6). Las fases 2–13 siguen esperando.

---

## 5. Lo que este diario no es

- **No es normativo.** Si una entrada contradice el SRS o el TDD, manda el documento normativo hasta que la errata se aplique. El diario no gana por ser más reciente.
- **No sustituye al changelog del TDD.** Ese cuenta versiones del diseño; este cuenta intentos de implementación.
- **No va al repositorio oficial.** Sí al de ingeniería, que es público por decisión explícita del mantenedor. Ver §0.3.
