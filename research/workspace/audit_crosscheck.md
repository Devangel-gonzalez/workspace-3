# Cross-check de la sesión de auditoría (60% → 100%)

Regla aplicada: primer 60% (mensajes #1–#42, 13 nov 15:06 → 15 nov 19:46) = verdad absoluta.
Último 40% (#43–#65, 15 nov 21:07 → 16 nov 02:17, sesión nocturna con fatiga) = contrastado.
Límite 60% ≈ línea 9902 del export (cae dentro del borrador de TDD de la respuesta al msg #42).

## A. Incoherencias confirmadas que el TDD v4.0 corrige

### A-1 · DD-03 / hide_select (flip-flop nocturno revertido en v3.0)
- Verdad 60%: DD-03 propuesta (resp #12 §10) y aprobada (msg #14 "4.2 DD-03 Okay") = serializar
  `hide_viewport`, **`hide_select`**, flags de colección, `exclude`, visibilidad de bone collections.
- Noche #54: el asistente propone EXCLUIR hide_select ("en el Cliente significa permisos").
- Msg #56 (usuario): rechazo — "¿de dónde salió hide_select?... ya lo habíamos hablado... me preocupa
  que inventes cosas en vez de volver a leer lo que ya dijimos".
- Resp #56: RETRACTA la exclusión — "DD-03 se queda como la aprobaste. Sin cambios" (hide_select INCLUIDO),
  con nota de implementación sobre `DynamicRightSelectTimer` e INV-3.
- Resp #58: confirma "DD-03 con hide_select incluido".
- **TDD v3.0 §9.4/§6.4.2: EXCLUYE hide_select** → contradice la aprobación del 60% y la retractación.
- Corrección v4.0: DD-03 INCLUYE hide_select. §6.4.2 mantiene "pierde en ambos modos" con causa concreta
  (no está en el dump + el temporizador lo fuerza cada 0.1 s). Nota de reconciliación: el temporizador
  no debe gobernar la seleccionabilidad por propiedad (choca con INV-3) ni pisar el valor sincronizado.

### A-2 · X-01 (poda ↔ D-44) — resuelto en la auditoría, mal definido en v3.0
- Verdad 60%: D-44 = no borrar lo que el dump no describe. Invención de curvas = feature core
  (msg #50: huesos con solo location, o sin keys, deben recibir curvas inventadas para previsualizar).
- Msg #52 (usuario): "No hay que podar ninguna curva que haya inventado el keyframe temporal mientras
  el keyframe temporal siga ahí... el addon perdería su propósito y su feature core".
- Resp #49 §3: reconciliación = podar SOLO curvas creadas por el overlay y ausentes del dump; en R1
  restore-on-end ya las elimina; la poda solo aplica tras recarga que invalida el overlay; el registro
  `created_curves` debe sobrevivir a la invalidación.
- Resp #51: opción de implementación (i) para R1 (bl_action.load consulta el registro de live_sync con
  import diferido; exacta; deuda de acoplamiento aceptada), (iii) como refactor futuro.
- Resp #56: retracta la "poda acotada por procedencia" como PROPUESTA DE CAMBIO sobre ruta declarada
  funcionando (regla: sin cambio sin fallo medido). La poda existente post-recarga se conserva.
- **v3.0**: header "bloqueante X-01 resuelto" pero X-01 nunca se define; §4.8 conserva la poda excluida
  de D-44 sin precisar la restricción de procedencia ni la supervivencia del registro.
- Corrección v4.0: define X-01 y lo resuelve explícitamente: invención de curvas preservada; NUNCA poda
  con overlay vivo; poda post-invalidación acotada por procedencia (solo curvas creadas por el overlay
  y ausentes del dump, nunca legítimas); registro de procedencia persiste a la invalidación; opción (i)
  R1, (iii) FUT. Compatible con msg #52 y con D-44.

### A-3 · §0.3 / §17.G — sobreafirmación de cumplimiento (E.1(a) nocturno)
- Verdad 60% (msg #41): "el comportamiento actual del addon ya cubre el SRS... lo que importa ahora es
  corregir bugs o casos límite... y preparar la release 1 con features que no estaban contempladas".
- Noche E.1(a) (aprobado msg #49): "satisface el comportamiento observable especificado; presenta un
  incumplimiento literal registrado en §2.4".
- Msg #64: el comportamiento esperado del SRS es verdad absoluta; el pseudocódigo es ilustrativo.
- Problema: la afirmación global contradice el catálogo de defectos del propio TDD:
  A-02 viola §3.5/§7.9 (literal, PKU apagado); KI-01 "contraviene §6.4"; P-01 "contraviene §8.2";
  KI-02/A-01 viola §4.4/§6.2; DEF-03 viola §1.4 (cliente pasivo); DEF-01/02 son fallos observables
  de construcción de escena (§2.2). §2.4 dice que el incumplimiento literal (UUIDs) CAUSA DEF-02
  (observable) → lo observable no está satisfecho.
- Corrección v4.0: acota la afirmación al comportamiento observable de F1/F2 (overlay en bucle, sin
  pausa/mute/swap, reversible, un keyframe por hueso seleccionado, FAST, TCP directo, threading) y
  registra honestamente los incumplimientos conductuales que R1 corrige. Conserva el espíritu de E.1(a)
  (las features están implementadas; R1 = bugs + features nuevas) sin la sobreafirmación.

### A-4 · KI-01 y ambigüedad SRS §5.4 ↔ §6.4
- §5.4: el temporal "se mantiene momentáneamente" hasta que el push lo reemplace.
- §6.4: limpiar en `end` y luego aplicar el push.
- R1 sigue §6.4 (restore-on-end, D-02); el flicker resultante está aceptado (msg #7 "aceptar flicker
  menor pero guardar como known issue").
- v3.0 KI-01 dice "contraviene el orden de SRS §6.4" — al revés: R1 IMPLEMENTA el orden de §6.4; de lo
  que se aparta es de la retención-hasta-reemplazo de §5.4 (trade-off aceptado).
- Corrección v4.0: enmienda E-12 que fija el orden R1 = §6.4; la semántica de §5.4 se difiere al
  grace-period (D-05, FUT). KI-01 redactado correctamente.

### A-5 · DD-35 / fallback slots[0] (hueco defensivo, retractado como cambio)
- Noche #53/#54: Action con slots pero `action_slot=None` → el código toma `slots[0]` (no gobernante)
  → overlay escrito en contenedor no evaluable, sin fallback directo. Propuesto eliminar slots[0].
- Msg #55 (usuario): "no sé qué quieres arreglar". Resp #56: RETRACTA el cambio. No medido en práctica.
- v3.0: documenta slots[0] como comportamiento existente "sin cambio".
- Corrección v4.0: conserva slots[0] en R1 (sin cambio, conforme a la retractación y a la regla de no
  tocar rutas declaradas funcionando sin fallo medido); registra el hueco como limitación defensiva
  diferida (KI-09, FUT) con la recomendación de la auditoría (fallback directo) preservada. La
  corrección de DEF-02 (D-39) elimina el trigger de Action duplicada que lo hacía alcanzable.

### A-6 · DD-06 cache (refinamiento nocturno razonable + ajuste de seguridad)
- Verdad 60% (msg #13): cache no compartido; el cliente con subcarpeta propia.
- Noche: base `__file__/cache` (se evita la API `extension_path_user` sin verificar), subárbol
  `<hash_endpoint>/<username>/` sin pid (colisión benigna por hash de contenido + escritura atómica),
  purga de lo propio al cierre limpio, subárboles abandonados reportados vía DD-27.
- v4.0: conserva el diseño; añade que la purga debe alcanzar solo los ficheros escritos por la propia
  instancia (registro de escrituras propias) para no borrar contenido de un peer homónimo en la misma
  máquina (INV-3). Refinamiento seguro, no cambio de ruta funcionando.

## B. Elementos nocturnos VALIDADOS contra el 60% (se conservan)
- E.2(a): enmiendas normativas por sí mismas; §0.5 acotado a D/DD. ✔ coherente.
- E.3(a): cliente sin Action → manejo directo del hueso (ya implementado; E-09 invalida opción b de §9.05). ✔
- E.4: enmienda multi-hueso (E-08). ✔ describe el código real.
- E.5: excepción de retención de respaldos en PKU (E-10, acotada a §8.6). ✔
- E.6(b): estado "Borrador para revisión" hasta cerrar X-01. ✔
- E-11: stream por selección / end por deselección (deliberado en código; explica A-02 estructuralmente). ✔
- E-02 retirada: RESOLVING sí existe en código. ✔
- E-06 reformulada: canales crudos + rotation_mode como ADICIÓN, conserva matrix_basis. ✔
- V-01: filtro usa is_streaming() (supresión más amplia que el snippet SRS §4.7; deliberado). ✔
- V-02: rama state==UP existe pero push_animation_dependencies condicionada a is_live → KI-08 aplicable. ✔
- DEF-03 causa exacta: update_external_dependencies sin can_publish/host_peer. ✔ (msg #41.8 "el cliente escribe en el host")
- DD-02 cuatro rutas + auditoría de sanitize_deps_graph. ✔
- DD-14 reformulada: idempotencia por contenido en loaders, complementaria al guard de nodo de ApplyTimer. ✔
- Inventario completo de handlers/temporizadores; load_pre_handler → session_quit. ✔
- Esquema de mensajes plano + rotation_mode + end.frame. ✔
- P-04 (fcurve.update incondicional tras FAST); _VALUE_EPSILON muerta; tolerancia por dominio. ✔
- DD-37 (§8.3 orientativa); D-46 en §9; C-02/X-07/T-03 resueltos. ✔
- D-40a/D-41/D-41a/D-41b/DD-34 (onboarding, sin colección de sesión, jerarquía intacta). ✔ (msg #41.2)
- DD-10/DD-11/D-15/D-38 (LAN R1, internet post-PKU, relay futuro sin cuentas, Tailscale descartado). ✔ (msg #13.8)
- PKU: D-29 ID Properties fuera del dump del Action; D-30 cliente efímero; D-31 replay gated; D-32 preguntas. ✔ (msg #4/#5/#6)

## C. Referencias colgantes / colisiones de identificadores corregidas
- X-01: definido y resuelto (A-2). C-02/X-07/T-03/V-01/V-02: verificaciones de código resueltas (§17.I).
- S-xx: en la noche se usó S-01..S-06 para "huecos de cobertura del SRS", colisionando con S-01..S-04 de
  seguridad. v4.0: S-xx = seguridad únicamente; los huecos de cobertura se resuelven como enmiendas
  (E-08..E-12, DD-37) y mapeo (§2.7). Los C-xx/F-xx/T-xx nocturnos (contradicciones/errores/trazabilidad)
  se registran como resueltos en §0.6 y §17.I, no como serie normativa activa.
- D-29..D-32 y D-34: incorporados a §9 (fuente normativa única) aunque v3.0 los había diluido en §12/§15.
- Decisiones retiradas registradas: E-02, DD-04 (nodes.active ya preservado), DD-07 (rotation_mode),
  DD-09 (reformulada a verificación), DD-15/DD-17/DD-21 (hipótesis descartadas).

## D. Nota sobre el SRS entregado (línea base)
El SRS.md subido (53 988 B) difiere del auditado (45 145 B según §4.1): incluye apéndice de chat, roadmap
y texto ajeno (War Thunder), título "Documento de Diseño Técnico y Arquitectura", y contradicciones
internas (§1.4 vs §4.7; §5.4 vs §6.4; §5.10 vs §10). El TDD v4.0 toma como normativo el COMPORTAMIENTO
ESPERADO del SRS (msg #64), no su pseudocódigo ni su apéndice. Se recomienda limpiar y versionar el SRS
(SRS v2) como línea base estable; el TDD no depende del apéndice.
