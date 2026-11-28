# Discrepancias SRS ↔ TDD · True Level: Playblast

Análisis de la premisa: *"el addon cumple ~95% del SRS, pero está al ~50% de la release 1.0.0"*.
Fuentes: `uploads/SRS.md` (53 988 B) y `uploads/TDD.md` (TDD-PLAYBLAST-001 v3.0, revisión auditada `00b90a2`).
Nota: ni "95%" ni "50%" aparecen en ninguno de los dos documentos; son métricas externas de seguimiento.

---

## 1. Veredicto sobre los dos porcentajes

**No se contradicen entre sí: miden denominadores distintos.** Pero el "95% del SRS" es la cifra
discutible, y el TDD contiene una contradicción interna entre su marco de cumplimiento y su catálogo
de defectos.

| Métrica | Denominador | Qué cubre |
| --- | --- | --- |
| ~95% del SRS | 2 funcionalidades (F1 toggle commit/push, F2 live sync de Modo Pose) | El motor `live_sync.py` (1 663 líneas) + integración, arnés 52/52 |
| ~50% de R1 | SRS + 13 fases de trabajo correctivo/nuevo (§10.8) + aceptación (§16) | Identidad/adopción, host-only, payloads, imágenes/cache, onboarding modos B/C, handshake, empaquetado, diagnóstico, validación LAN, LICENSE, manual |

El TDD lo dice explícitamente en §0.3: *"El objeto de la release 1.0.0 no es implementar el SRS"*,
sino (1) corregir defectos que impiden la operación fiable y (2) incorporar capacidades no contempladas
en el SRS. Si el motor + las 2 funcionalidades es aproximadamente la mitad del alcance R1, entonces
95% × (peso del SRS) + ~0% × (trabajo nuevo) ≈ 50% del total. **Aritméticamente coherente.**

El problema no es la aritmética: es que **el SRS dejó de ser la vara de medir la release**. Usarlo como
proxy de progreso infla la cifra. La vara correcta es §10.8 (13 fases, ninguna ejecutada formalmente)
y §16.2 (checklist de publicación, íntegramente sin marcar; estado del TDD: "Borrador consolidado —
pendiente de aprobación final"). El "50%" es defendible como juicio; el "95%" no se sostiene contra el
texto original del SRS (§2–§3 abajo).

---

## 2. Discrepancia central del TDD: cumplimiento declarado vs. defectos registrados

§0.3 y §17.G afirman: *"El sistema… satisface el comportamiento observable especificado en el SRS"*
y *"El único incumplimiento literal vigente… es §2.2 punto 3 (asignación de UUIDs idénticos)"*.
El propio TDD registra incumplimientos que contradicen ambas frases:

| Hallazgo del TDD | Requisito SRS que incumple | Tipo |
| --- | --- | --- |
| **A-02** keyframes fantasma persisten (`_on_end` retiene sin push que reemplace) | §3.5 y §7.9: ninguna modificación temporal sobrevive fuera del flujo commit/push; no dejar huérfanos (PKU no existe/apagado en la revisión auditada → la retención es incondicional) | **Literal y observable** |
| **KI-01** flicker al confirmar | El TDD dice textualmente "Contraviene el orden de SRS §6.4" | Observable |
| **P-01** vaciado a ~10 Hz | El TDD dice textualmente "Contraviene SRS §8.2" (30–60 FPS) | Rendimiento |
| **KI-02 / A-01** publicación bloqueada tras confirmar hasta otro operador | §4.4 ("10 cambios → 10 commit/push") y §6.2 Fase 3a (commit/push al confirmar) | Observable |
| **DEF-03** el Cliente publica dependencias de imagen y muta el `.blend` del Host | §1.4: "el Cliente actúa como receptor pasivo de los cambios" | Observable |
| **DEF-01 / DEF-02** mallas escaladas 5–10× / desplazadas al conectar | §2.2: el Cliente construye la escena local con los mismos UUIDs y datos del Host | Observable, en cada conexión (no caso límite) |

**Contradicción explícita dentro del TDD:** §0.3 sostiene "comportamiento observable satisfecho + un
único incumplimiento literal (UUIDs)"; §2.4 sostiene que ese incumplimiento literal *"es la causa raíz
de DEF-02"* (mallas desplazadas/deformadas, observable). Si lo literal causa lo observable, lo
observable no está satisfecho. El TDD no puede sostener ambas frases a la vez. §5/§6/§11 tratan estos
hallazgos como defectos a corregir en R1 — lo cual es incompatible con el marco de cumplimiento de
§0.3/§17.G.

**Conclusión:** contra el texto original del SRS el cumplimiento real es bastante menor que 95%.
El 95% solo se sostiene midiendo contra el SRS *ya enmendado* y contando los defectos como "el 5%
restante" — pero varios de esos defectos incumplen requisitos nucleares (§3.5, §7.9, §1.4, §4.4),
no de borde.

---

## 3. Circularidad de las enmiendas (E-xx)

§0.3 fija el criterio: se enmienda el SRS solo *"cuando la implementación difiere del texto… pero
satisface el comportamiento esperado"*. Dos enmiendas no cumplen ese criterio:

- **E-08 / E-11** cambian el disparador del stream de *inicio de transformación R/G/S* a *selección de
  hueso*, y `end` de *confirmación* a *deselección*. Es el corazón semántico de F2, no un detalle.
- El TDD reconoce (§5.1, A-02) que la persistencia de fantasmas *"es consecuencia estructural de
  E-11"*. Es decir: **la enmienda produce la violación de §3.5/§7.9, que no están enmendadas**.
  Una enmienda que genera el incumplimiento de otro requisito no "satisface el comportamiento
  esperado" según el propio criterio del TDD.

Medir "95%" contra un SRS enmendado a posteriori para ajustarse al código es circular: la cifra sube
por redefinición de la línea base, no por corrección del código. Otros cambios de comportamiento
respecto al texto original quedan absorbidos como enmiendas: E-04 (rechaza el flujo "copiar y
reconectar" de §9.08/09/10), E-06 (canales crudos además de `matrix_basis`), E-09 (invalida "crear una
Acción" de §9.05), E-10 (extiende la excepción de §8.6).

---

## 4. Discrepancias en el SRS mismo (la línea base está sucia)

1. **Título equivocado.** El encabezado del SRS dice "Documento de Diseño Técnico y Arquitectura"
   (etiqueta de TDD) y repite "True Level: Playblast" tres veces.
2. **Apéndice no normativo.** Tras §12 (Resumen ejecutivo) el archivo contiene: el roadmap, un texto
   de **War Thunder (TWS / Datalink / misiles)** totalmente ajeno al proyecto, y chat en crudo con
   decisiones sin resolver ("Necesito ayuda", "No lo se", D-40…D-47) y reportes de prueba H1–H7.
   El TDD §0.5 declara que solo su §9 es normativo para D-xx/DD-xx (correcto), pero el SRS entregado
   no es una línea base de requisitos limpia: cualquier "% de cumplimiento" medido contra este archivo
   es sobre un blanco móvil.
3. **§5.10 vs §10 (ubicación del motor).** §5.10 sitúa `live_sync.py` en `libs/replication/`; §10 lo
   sitúa en la raíz. El TDD lo resuelve (E-03: raíz), pero el SRS no se actualizó.
4. **§1.4 vs §4.7 (permisos).** §1.4 afirma "la modificación… no altera este sistema de permisos";
   su propio §4.7 introduce `can_publish(node, …, host_peer)` (gate host-only), y el TDD lo extiende a
   todo el sistema (DD-02, D-11). El SRS se contradice a sí mismo: sí altera el modelo de permisos.
5. **§5.4 vs §6.4 (orden de limpieza del keyframe temporal).** §5.4 Paso 3a: el temporal *se mantiene
   momentáneamente* hasta que el push lo reemplace (10→11→12). §6.4: el Cliente *limpia en `end`* y
   luego aplica el push. Son semánticas de limpieza distintas y ninguna E-xx las reconcilia. El KI-01
   del TDD hereda esta ambigüedad y la etiqueta al revés: dice "contraviene el orden de §6.4" cuando
   el diseño R1 (§10.1, restaurar en `end`) implementa justamente el orden de §6.4; lo que se rompe es
   la retención-hasta-reemplazo de §5.4 (el flicker es el vacío que §5.4 quería evitar y que §6.5
   reconoce para el toggle desarmado).
6. **§2.1 vs su propio apéndice.** El cuerpo solo describe el Modo A (copia del .blend); el apéndice
   (D-45, punto 6.2) ya discute modos B/C y purga/nueva escena. Cuerpo desactualizado respecto a sus
   propias decisiones; el TDD lo consolida (E-01, D-40a).
7. **Deriva de versión.** TDD §4.1 declara `SRS.md = 45 145 B`; el archivo entregado pesa **53 988 B**
   (≈8.8 KB más, consistente con el apéndice de chat añadido tras la auditoría). El SRS auditado ≠ el
   SRS entregado. Menor: la nota al pie de §4.1 cita D-45 para el renombrado del archivo, pero D-45 en
   §9.5 es "documentación de los tres modos" (reuso de ID).

---

## 5. Notas menores del TDD

- **Referencia colgante `X-01`.** La cabecera dice "bloqueante X-01 resuelto", pero X-01 no está
  definido en ninguna parte (ni en el esquema de identificadores §0.4, que no contempla prefijo `X-`).
  Mismo tipo de defecto editorial que la `S-06` que eliminaron en v3.0.
- **Validación de versiones.** §15.1 declara arnés 52/52 en Blender 4.5 y 5.1; §15.4 lista como
  pendiente la validación en versiones anteriores a 5.2.0 LTS y D-35 fija validación en 5.2.0 LTS y 5.2.2. No es
  contradicción estricta (arnés ≠ validación completa), pero el mínimo declarado 4.5.0 se apoya solo
  en el arnés, no en validación funcional.
  **Acotado el 22 nov 2026 (TDD v4.6).** El «52/52» es **heredado del upstream y no verificable estáticamente**:
  el archivo tiene **22 funciones `test_`**, **123 llamadas a `check()`** y **0 `assert`**, e imprime
  `{_checks - len(_failures)}/{_checks} checks passed` (`:1617`). Cuenta **comprobaciones, no funciones**, así que
  22 y 52 no son la misma unidad; pero el denominador real solo se conoce ejecutándolo, y 123 puntos de llamada
  hacen improbable que sea 52. El TDD §15.1 ya lo marca como **sin respaldo hasta ejecutar el arnés**.
  La orden de fase 1 exige registrar la línea `N/M checks passed` literal.
- **§17.E** lista 7 entradas de commit frente a "28 commits" de la cabecera: agrupados, no es error.

---

## 6. Recomendaciones

1. **No usar "% del SRS" como métrica de progreso de la release.** Medir R1 por fases de §10.8 y
   checklist de §16.2. Los dos porcentajes son compatibles pero no conmensurables.
2. **Corregir el marco de cumplimiento del TDD (§0.3, §17.G).** No afirmar "satisface el comportamiento
   observable" cuando §2.4/§5/§6/§11 registran incumplimientos observables (A-02, KI-01, KI-02, P-01,
   DEF-01/02/03). Reformular como: "las 2 funcionalidades operan en el camino feliz; la operación
   fiable requiere las 13 fases de R1".
3. **Limpiar y versionar el SRS.** Retirar apéndice/diario/War Thunder; corregir el título; resolver
   §5.4↔§6.4 y §1.4↔§4.7; actualizar §5.10 y §2.1. Emitir el SRS enmendado como línea base explícita
   (p. ej. SRS v2) o re-baseline contra el texto original, para que el "% de cumplimiento" tenga un
   denominador estable y no circular.
4. **Revisar E-08/E-11** contra el criterio de §0.3: una enmienda que causa A-02 (violación de §3.5/§7.9)
   no satisface el comportamiento esperado; o se enmiendan también §3.5/§7.9, o se reconsidera el
   disparador por selección.
5. **Definir o eliminar `X-01`** en la cabecera del TDD.

---

### Resumen en una frase

Los dos porcentajes no chocan (el SRS son 2 funcionalidades; R1 es eso + 13 fases de trabajo nuevo y
correctivo, casi todo pendiente). La discrepancia real es que **el "95% del SRS" está inflado por
enmiendas circulares y contradice el propio catálogo de defectos del TDD**, y que **el SRS entregado
no es una línea base limpia** (apéndice de chat, texto ajeno, contradicciones internas y deriva de
versión respecto al auditado).
