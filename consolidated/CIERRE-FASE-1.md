# Cierre de fase 1 — True Level: Playblast R1

**25 nov 2026.** Fase 1 **CERRADA**. Trabajo nuevo **detenido por decisión del mantenedor**.

---

## 1. Qué se implementó

Alcance congelado y respetado: **DD-02, D-11, D-49, D-49b**, con parches **P0–P8 + P11**. **P9 excluido.**

| Parche | Archivo | Qué cierra |
| --- | --- | --- |
| P0/P1 | `operators.py` | Import de `can_publish` + ayudante único `_host_may_publish()` |
| P2 | `operators.py` | ✖ `SessionPropertyRemoveOperator.execute` |
| P3 | `operators.py` | 🔓 `SessionPropertyRightOperator.invoke` **y** `.execute` |
| P4 | `operators.py` | `SessionCommit.execute` |
| P5 | `operators.py` | `SessionToggleLiveSync`, **solo la rama de armado** |
| P6 | `handlers.py` | Escena sin UUID |
| P7 | `handlers.py` | `update_external_dependencies()` |
| P8 | `timers.py` | Timer de anotaciones |
| P11 | `handlers.py` | Bloque `porcelain.rm` de `sanitize_deps_graph` |

**Control de alcance verificado el 25 nov 2026** — `git diff --stat r1-base..HEAD -- "*.py"`:

```text
handlers.py             |  14 ++-
operators.py            |  37 +++++-
tests/test_live_sync.py | 298 ++++++++++++++++++++++
timers.py               |   2 +-
4 files changed, 343 insertions(+), 8 deletions(-)
```

Cuatro archivos, los cuatro previstos. **Intactos:** `live_sync.py`, `replication/`, `ui.py`. Sin cambios de UI: `poll() → True` en los cuatro operadores.

**El commit de documentación (`d62755a`) no toca ningún `.py`**: solo `docs/logs/fase1/PRUEBA-FASE-1-DOS-PEERS.md`, `blender.crash.txt`, `fase1-harness.txt` y `fase1-harness-head.txt`. El código bajo prueba es idéntico al del HEAD anterior.

**Git:** `r1-base` = `f00d655` · `fase-01-inicio` = `5e05db9` · código de cierre = `0a0e511` · **HEAD de cierre = `d62755a`** (tres commits de código + uno de documentación y evidencia en `docs/logs/fase1/`). Tag de cierre: **`r1-fase-01` → `d62755a`**, creado y publicado en `origin` (verificado por `git rev-parse --short r1-fase-01`).

---

## 2. Evidencia

### Arnés — Blender 5.2.0 LTS, `--factory-startup`

| Ejecución | Commit | Resultado | Fallos |
| --- | --- | --- | --- |
| Línea base | `f00d655` | `129/131` · FAIL | 2 del overlay |
| Fase 1 | `0a0e511` | `164/166` · FAIL | los mismos 2 |

Comparación literal de etiquetas `ok -`: **ninguna check de la base desaparece**; las **35 nuevas son todas `AC-F1-…`**. **Sin regresión automática.**

Primera medida real del denominador: el «52/52» heredado nunca fue verificado.

### Dos peers — `.blend` real, personaje animado

| Bloque | Criterios | Resultado |
| --- | --- | --- |
| A · el Cliente no publica | AC-F1-7…11 | **PASS** |
| B · regresión | RG-01…06 | **PASS** |
| C · undo/redo en Cliente | P11-a/b/c | **PASS** |
| D · control positivo del Host | H-a/b/c | **PASS** |

**El criterio decisivo se cumplió:** en Cliente, las rutas explícitas devuelven `CANCELLED`, avisan, el contador de llamadas a `porcelain` es **0** y el diálogo de 🔓 **no se abre**.

---

## 3. Documentación actualizada

| Documento | Estado |
| --- | --- |
| `TDD-PLAYBLAST-001.md` | v4.7, sin cambios en el cierre |
| `CHECKLIST-IMPLEMENTACION.md` | **v1.7** — N-05…N-12 de ❌ a ✅; recuento re-medido ✅ 74 / ❌ 73 |
| `ORDEN-FASE-1.md` | marcada **CERRADA**, queda como registro de lo ejecutado |
| `DIARIO-DESARROLLO.md` | entradas **004** (aplicación y arnés) y **005** (cierre + addendas del crash y del protocolo) |
| `PROTOCOLO-OBS-F1-05.md` | protocolo de aislamiento del crash, sin parches |
| `DEFECTOS-PREEXISTENTES-R1.md` | registro nuevo, OBS-F1-01…08 |
| `PRUEBA-FASE-1-DOS-PEERS-RESULTADOS.md` | hoja del mantenedor con notas y logs |

`python3 verificar_docs.py repo` → **TODO CORRECTO**.

---

## 4. Defectos abiertos — ninguno causado por la fase 1

| ID | Qué | Atribución | Gravedad |
| --- | --- | --- | --- |
| OBS-F1-01 | Pose no siempre llega en `.blend` pesado; con `A` sí | Preexistente | Alta |
| OBS-F1-02 | Overlay se limpia tarde, al insertar keyframe | Preexistente | Media |
| OBS-F1-03 | Lag del Host solo en `.blend` pesado y solo hosteando | Preexistente | Alta |
| OBS-F1-04 | Log engañoso `owner is 'COMMON' ... and not common` | Preexistente, verificado en código | Baja |
| **OBS-F1-05** | **Crash al mover el keyframe temporal** | **Preexistente — reproducido en `r1-base` y con OpenGL** | **Crítica** |
| OBS-F1-06 | 2 checks del overlay al confirmar | Preexistente, **medido** | Media |
| OBS-F1-07 | Placeholder `{e}` sin formatear | Preexistente | Baja |
| OBS-F1-08 | El vídeo `.mp4` no se transmite | Preexistente; **el mantenedor lo clasifica pequeño** | Baja |

### OBS-F1-05, el único que tira Blender

**Atribución cerrada.** Reproducido sin parches y con OpenGL. La hipótesis inicial de «Vulkan + driver AMD» quedó **falsada** y se conserva como reversión registrada.

El stack con OpenGL apunta a **use-after-free / doble liberación de FCurve**:

```
MEM_lockfree_freeN → BKE_fcurve_free → StripKeyframeData::~StripKeyframeData
→ action_free_data → deg_free_eval_copy_datablock → hilo TBB del depsgraph
```

**Hipótesis pendiente de medir:** los dos borrados de curvas del addon —`bl_types/bl_action.py:483` y `live_sync.py:1379`— frente al puntero vivo del Dope Sheet y la evaluación del depsgraph en paralelo.

**Familia:** X-01, D-02/D-03/D-04 (fase 8) y la fase del overlay. No es un defecto de permisos.

---

## 5. Estado del trabajo

**Detenido aquí por decisión del mantenedor (25 nov 2026).**

- Fase 1: **cerrada y verificada**.
- Fases 2–13: **sin aprobar**.
- OBS-F1-05: atribuido, **sin fase asignada**.
- `P-01`: sigue en fase 9, reordenación **sin aprobar**.
- `H-04`: **sin tocar** hasta medir VP-10.
- `D-51`: **diferida, sin fase**.
- P9: **excluido**.

Nada queda a medias: no hay parches sin aplicar ni criterios sin contrastar.

---

## 6. Para retomar

1. Leer `DIARIO-DESARROLLO.md` entradas 004 y 005.
2. Leer `DEFECTOS-PREEXISTENTES-R1.md` para elegir el siguiente frente.
3. Decidir la siguiente fase; ninguna está autorizada de antemano.
4. Mantener el método: **criterio de aceptación antes del parche → diff exacto → ejecuta el mantenedor → contraste**.

**Entrega:** `cierre-fase1.zip` incluye los documentos, la hoja de resultados y los dos `.crash.txt` como evidencia.