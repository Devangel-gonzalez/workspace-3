# Enmienda de cierre previo · Fase 1

**Estado:** CONSOLIDADA. Esta enmienda quedó absorbida por TDD v4.7, CHECKLIST v1.6, `ORDEN-FASE-1.md` y `DIARIO-DESARROLLO.md` entrada 003. Se conserva como registro histórico de la decisión.

**Alcance:** fase 1 únicamente. No modifica el resto del plan.  
**Fuente de verdad documental:** workspace del asistente.  
**Código de partida:** `f00d655`, tag `r1-base`.

## Decisiones cerradas

| Punto | Decisión | Efecto |
|---|---|---|
| P11 | Aprobado | Entra en fase 1. La guarda va dentro de `sanitize_deps_graph`, solo sobre el bloque que ejecuta `porcelain.rm`, no sobre la función completa. |
| P9 | Excluido | No se toca el check defensivo `node is None` en fase 1. Queda como candidato futuro con criterio propio. |
| D-49b | Reconciliado a favor del TDD | El botón 🔓 se guarda en `invoke`, antes de abrir el diálogo, usando `can_publish(...)`. El Cliente recibe aviso y el diálogo no se abre. |

## Reconciliación D-49b

Manda el comportamiento observable del TDD §17.L.8:

- `SessionPropertyRightOperator` 🔓: guarda en `invoke`, antes de `invoke_props_dialog`, y en `execute` como blindaje ante invocación directa.
- `SessionPropertyRemoveOperator` ✖: guarda en `execute`, antes de `porcelain.rm`.
- `SessionCommit`: guarda en `execute`, antes de `commit + push`.
- `SessionToggleLiveSync`: guarda solo en la rama de armado; el desarmado local sigue permitido.
- El predicado de publicación explícita debe ser `can_publish(...)` o un ayudante que lo envuelva, no una regla nueva basada únicamente en `is_host()`.
- La UI no cambia: mismos botones, mismo dibujado, sin `poll` gating ni atenuado.

## Consecuencia técnica menor

`ORDEN-FASE-1.md` decía que ningún parche añadía imports. Con D-49b reconciliado al TDD, `operators.py` necesita acceso a `can_publish` desde `handlers.py`.

Opciones válidas:

```python
from .handlers import can_publish, on_scene_update
```

o:

```python
from . import handlers
```

Esta excepción quedó registrada en la orden de trabajo. No añade lógica de permisos nueva; solo hace visible el predicado ya existente.

## Alcance final de fase 1

Entra:

```text
P1–P8 + P11
DD-02 · D-11 · D-49 · D-49b
```

No entra:

```text
P9
D-51 / BREAKDOWN
D-12 / ContinuousActionPushTimer
H-04 / filtro por tipo durante stream
P-01 / timeout del socket
D-28a / gate de publicación
cambios de UI
fantasmas / poda / overlay
```

## Criterio observable añadido para 🔓

En Cliente:

1. Pulsar 🔓.
2. Debe aparecer aviso.
3. No debe abrirse el diálogo de cambio de propietario.
4. No debe enviarse `lock`, `unlock` ni ningún mensaje de publicación.

En Host:

1. Pulsar 🔓.
2. El diálogo se abre como antes.
3. La operación conserva el comportamiento heredado.

## Nota de consolidación

El TDD del repo de ingeniería y el del workspace eran semánticamente el mismo TDD v4.6. La diferencia detectada era de formato. El workspace es la fuente de verdad documental porque contiene además el SRS v2.1.1; el repo de ingeniería conserva SRS v2.1.

Para implementar fase 1 se usa:

```text
Documentos: workspace
Código: repositorio de ingeniería, r1-base
Ejecución Blender: mantenedor
```
