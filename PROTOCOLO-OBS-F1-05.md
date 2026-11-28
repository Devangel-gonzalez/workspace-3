# PROTOCOLO DE AISLAMIENTO · OBS-F1-05 — crash al mover el keyframe temporal

**Documento de medición, no normativo. NO contiene parches.**
**Autorización:** el mantenedor pidió continuar tras el cierre de fase 1. Esto es **diagnóstico sin cambio de código**: no abre ninguna fase y no toca ningún `.py`.
**Defecto:** preexistente, reproducido en `r1-base` (`f00d655`) y con OpenGL. Fase 1 descartada como causa.

---

## 0. Qué se sabe y qué no

**Probado:**

- Crash en la línea base, sin parches → **preexistente**.
- Crash con Vulkan **y** con OpenGL → **no es el backend gráfico**.
- `# Python backtrace` vacío en ambos → el fallo no está ejecutando Python.
- Stack OpenGL: `MEM_lockfree_freeN` → `BKE_fcurve_free` → `StripKeyframeData::~StripKeyframeData` → `action_free_data` → `deg_free_eval_copy_datablock` → hilo TBB del depsgraph.
- Dirección leída: `0xFFFFFFFFFFFFFFFF`. Acción: **read**.

**Lectura:** Blender libera un **FCurve** al destruir la copia evaluada de un Action y encuentra memoria ya liberada. Firma de **use-after-free / doble liberación**.

**No probado:** cuál de las operaciones del addon deja el puntero colgando.

---

## 1. Los cuatro candidatos, leídos en el código

Todos ocurren durante un **apply** entrante en el Cliente:

| # | Sitio | Operación | Por qué es candidato |
| --- | --- | --- | --- |
| **C1** | `bl_types/bl_action.py:483` | `channelbag.fcurves.remove(stale_curve)` | Poda las curvas que no vienen en el dump. Si el Dope Sheet está arrastrando una de ellas, su puntero muere |
| **C2** | `bl_types/bl_action.py:510` | `datablock.slots.remove(stale)` | Retira slots completos. Al morir el slot mueren sus channelbags y curvas |
| **C3** | `bl_types/bl_action.py:171` | `keyframe_points.remove(...)` dentro de `load_fcurve` | Vacía los puntos de una curva que sí viene en el dump. El editor puede estar arrastrando justo ese punto |
| **C4** | `live_sync.py:1379` | `fcurves.remove(fcurve)` | Retira las curvas que el overlay había creado, al restaurar |

**Pista fuerte del propio código.** El docstring de `invalidate_overlays` (`live_sync.py:1395`) dice literalmente:

> *«BlAction.load removes all of an Action's slots and rebuilds them, so the moment an apply lands, every fcurve wrapper and backed-up value an overlay holds is dead.»*

El addon **ya sabe** que las curvas mueren en cada apply, y por eso suelta su contabilidad sin restaurar. Lo que no contempla es que **el editor de Blender** también tenga un puntero vivo sobre esa curva porque el usuario la está arrastrando.

**Nota importante:** C1 y C2 son código de `bl_types/`, **fuera del alcance congelado de fase 1** y también fuera de los tres archivos de la fase. Cualquier corrección futura necesitará su propia autorización de alcance.

---

## 2. Regla del experimento

**Una variable por ejecución.** Tres repeticiones mínimo por combinación. `.blend` **desechable** siempre.

Anotar en cada intento: si crashea, en qué gesto exacto, y guardar el `.crash.txt` con nombre distinto.

**No cambiar código entre experimentos.** Si se cambia algo, el experimento deja de aislar.

---

## 3. Experimentos

### E1 · ¿Es el editor con el puntero vivo?

**Variable:** dónde está el foco del usuario en el momento del apply.

| Paso | Acción |
| --- | --- |
| 1 | Host animando un hueso en bucle; Cliente recibiendo |
| 2 | En el Cliente, **abrir el Dope Sheet** con el keyframe temporal visible |
| 3 | Arrastrar ese keyframe mientras siguen llegando applies |
| 4 | Repetir ×3 |
| 5 | Ahora **cerrar el Dope Sheet** y dejar solo el visor 3D, con el Host animando |
| 6 | Esperar el mismo tiempo, ×3 |

**Discrimina:** si solo crashea con el Dope Sheet abierto y arrastrando, el editor con puntero vivo es parte necesaria del escenario. Si crashea igual sin editor, el problema es interno al apply y al depsgraph.

---

### E2 · ¿Hace falta que el Action entrante pode curvas?

**Variable:** si el dump entrante trae o no las curvas del overlay.

| Paso | Acción |
| --- | --- |
| 1 | Escenario A: hueso del Host **con** curvas de location, rotation y scale ya existentes |
| 2 | Escenario B: hueso del Host **solo** con curvas de rotation; el overlay del Cliente tiene que **inventar** location y scale |
| 3 | Arrastrar el temporal en el Cliente en ambos, ×3 cada uno |

**Discrimina:** en el escenario B, las curvas inventadas por el overlay **no vienen en el dump** y son exactamente las que poda **C1**. Si B crashea y A no, **C1 queda señalado**.

---

### E3 · ¿Hace falta que el overlay haya creado curvas?

**Variable:** si el overlay creó curvas propias o reutilizó las existentes.

| Paso | Acción |
| --- | --- |
| 1 | Cliente con un hueso que **ya tiene todas** las curvas → el overlay no crea nada |
| 2 | Cliente con un hueso **sin ninguna curva** → el overlay las crea todas |
| 3 | Arrastrar el temporal en ambos, ×3 |

**Discrimina:** si solo crashea cuando el overlay creó curvas, **C4** entra en juego. Si crashea en ambos, C4 queda descartado como condición necesaria.

---

### E4 · ¿Depende del número de slots?

**Variable:** cuántos slots tiene el Action del Cliente.

| Paso | Acción |
| --- | --- |
| 1 | `.blend` con un Action de **un solo slot** |
| 2 | `.blend` con un Action de **varios slots** |
| 3 | Arrastrar el temporal en ambos, ×3 |

**Discrimina:** si solo crashea con varios slots, **C2** gana peso.

---

## 4. Instrumentación sin parche

Se puede obtener más información **sin tocar el addon**:

```
blender.exe --debug-depsgraph
```

Muestra qué ID se está evaluando. Si el último ID antes del crash es el Action que se está recargando, la cadena apply → depsgraph → free queda confirmada en el log, no solo en el stack.

También útil, en el Cliente, con la consola de sistema abierta: buscar si el crash coincide con

```
Live Sync: dropping N overlay(s) without restoring them: ...
```

Esa línea la emite `invalidate_overlays` justo cuando el apply mata las curvas. **Si el crash siempre va precedido de esa línea, la ventana temporal queda identificada.**

---

## 5. Hoja de resultados

| Experimento | Escenario | Intentos | Crashes | `.crash.txt` | Notas |
| --- | --- | --- | --- | --- | --- |
| E1 | Dope Sheet abierto, arrastrando | 3 | | | |
| E1 | Sin Dope Sheet | 3 | | | |
| E2 | A · todas las curvas existen | 3 | | | |
| E2 | B · solo rotation, overlay inventa | 3 | | | |
| E3 | overlay no crea curvas | 3 | | | |
| E3 | overlay crea todas | 3 | | | |
| E4 | un slot | 3 | | | |
| E4 | varios slots | 3 | | | |

**Qué devolver:** esta hoja, los `.crash.txt` que salgan, y si aparece la línea `dropping N overlay(s)` antes del fallo.

---

## 6. Qué se hace con el resultado

| Resultado | Conclusión | Siguiente paso |
| --- | --- | --- |
| Solo crashea arrastrando en el editor | El puntero del editor es condición necesaria | Diseñar la corrección alrededor de la ventana de apply, no del overlay |
| Solo crashea en E2-B | **C1** señalado | Criterio de aceptación para la poda de `bl_action.py:483` |
| Solo crashea con varios slots | **C2** señalado | Criterio para `slots.remove` |
| Solo crashea cuando el overlay creó curvas | **C4** entra | Criterio para `live_sync.py:1379` |
| Crashea en todos | La causa es anterior a la poda | Ampliar el diagnóstico antes de proponer parche |

**En ningún caso se escribe el parche antes del criterio de aceptación.** Y como C1/C2/C3 viven en `bl_types/`, tocarlos requiere **autorización explícita de alcance** del mantenedor: no están en los tres archivos de fase 1 ni en ninguna fase aprobada.

---

## 7. Lo que este protocolo NO hace

- No modifica ningún archivo del addon.
- No abre ninguna fase.
- No propone parches.
- No afirma una causa: los cuatro candidatos siguen siendo candidatos hasta que los experimentos discriminen.