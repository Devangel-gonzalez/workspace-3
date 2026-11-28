# Consolidación documental · Fase 1

**Fecha:** 25 nov 2026  
**Resultado:** TDD y derivados consolidados. Fase 1 queda lista para implementación.  
**Código:** sin tocar. Línea base `f00d655`, tag `r1-base`.

## Versiones resultantes

| Documento | Versión anterior | Versión consolidada |
|---|---:|---:|
| `TDD-PLAYBLAST-001.md` | 4.6 | **4.7** |
| `CHECKLIST-IMPLEMENTACION.md` | 1.5 | **1.6** |
| `ORDEN-FASE-1.md` | P1–P8, P11 pendiente | **P1–P8 + P11, P9 excluido, D-49b según TDD** |
| `DIARIO-DESARROLLO.md` | entradas 000–002 | **entrada 003 añadida** |
| `SRS.md` | 2.1.1 | **2.1.1, sin cambios** |

## Decisiones absorbidas

1. **P11 aprobado.**  
   La guarda de `sanitize_deps_graph` entra en fase 1. Se coloca solo sobre el bloque que ejecuta `porcelain.rm`, no sobre la función completa ni sobre la re-resolución de punteros del Cliente.

2. **P9 excluido.**  
   El check defensivo `node is None` no se toca en fase 1. Queda como candidato futuro con criterio propio.

3. **D-49b reconciliada a favor del TDD.**  
   El botón 🔓 se guarda en `invoke`, antes de `invoke_props_dialog`, usando `can_publish(...)`. El Cliente recibe aviso y el diálogo no se abre. También se guarda `execute` como blindaje ante invocación programática directa.

4. **D-51 coherente.**  
   La tabla normativa del TDD ya no dice `R1` para D-51. Queda como **DIFERIDA · sin fase**, coherente con el texto, la orden y el diario.

## Cambios principales por documento

### TDD v4.7

- Encabezado, historial y footer actualizados a v4.7.
- Estado de fase 1: autorizada y lista para implementación.
- §10.5 consolidada: DD-02, D-11, D-49, D-49b; D-12 sigue en fase 9.
- P11 aprobado y colocado dentro de `sanitize_deps_graph`, solo en el bloque `rm`.
- D-49/D-49b usan `can_publish(...)`; 🔓 en `invoke`.
- Ayudante `_host_may_publish(operator, node_uuid)` consolidado con aviso.
- Se registra la excepción de import necesaria en `operators.py`.
- D-51 pasa a estado `DIFERIDA · sin fase` en la tabla normativa.
- Timer de anotación: se cierra por DD-02/P8 en fase 1; declarar anotaciones como flujo soportado sigue siendo decisión aparte.

### CHECKLIST v1.6

- Cita TDD v4.7.
- N-08/N-09/N-10 actualizadas con clases reales y punto de guarda.
- N-10: 🔓 en `invoke`, el diálogo no se abre en Cliente.
- N-11: timer de anotación cerrado por DD-02/P8, sin declarar soporte de anotaciones.
- N-12: ayudante único envuelve `can_publish(...)`; excepción de import registrada.
- RB-21: P9 excluido explícitamente.
- §19: fase 1 lista para implementación con P1–P8 + P11.
- Recuentos de estado sin cambios: no se implementó código ni se añadieron filas.

### ORDEN-FASE-1

- Alcance final: **P1–P8 + P11**.
- P0: import de `can_publish` en `operators.py`.
- P1: ayudante único basado en `can_publish(...)`.
- P3: 🔓 en `invoke`, antes del diálogo.
- P11: aprobado, solo bloque `porcelain.rm`.
- P9: excluido.
- Criterios de aceptación actualizados: 🔓 cancela en `invoke` y no abre diálogo.
- Protocolo: ya no queda aprobación previa pendiente.
- Riesgo de P11: el Cliente deja de podar nodos huérfanos tras undo; residuo aceptado, probar Ctrl+Z.

### DIARIO

- Entrada **003** añadida: cierre previo de fase 1 y consolidación documental.
- Erratas E-006 y E-007 registradas:
  - E-006: orden P3 vs TDD D-49b.
  - E-007: estado R1 de D-51 en tabla normativa.
- Cola de trabajo actualizada: fase 1 cerrada para implementación; sigue abierto si se adelanta o no P-01.

## Verificación mecánica

Ejecutado:

```bash
python3 verificar_docs.py repo
```

Resultado:

```text
TODO CORRECTO
```

Comprobaciones relevantes:

- IDs normativos con una sola definición.
- Citas de código dentro de rango.
- Tablas Markdown alineadas.
- TDD §10.10 y CHECKLIST §19 con la misma colocación de decisiones.
- Versiones coherentes: TDD v4.7, checklist v1.6.
- 0 IDs normativos sin fila en checklist.
- Recuentos de estado del checklist correctos.

## Fuente de verdad

```text
Documentos normativos y de proceso: workspace
Código: repositorio de ingeniería, r1-base
Ejecución Blender: mantenedor
```

El repo de ingeniería conserva SRS v2.1; el workspace tiene SRS v2.1.1. Para fase 1 se usa el workspace como fuente documental.

## Archivos consolidados

En `consolidated/`:

```text
TDD-PLAYBLAST-001.md
CHECKLIST-IMPLEMENTACION.md
ORDEN-FASE-1.md
DIARIO-DESARROLLO.md
SRS.md
verificar_docs.py
```

Paquete:

```text
consolidacion-fase1.zip
```

## Siguiente paso

Implementar fase 1 en el repo de código:

```text
P1–P8 + P11
handlers.py
timers.py
operators.py
tests/test_live_sync.py
```

No toca:

```text
live_sync.py
ui.py
replication/
bl_types/
```

Después de aplicar los parches, el mantenedor ejecuta el arnés y las pruebas de dos peers. Nada se declara funcionando sin evidencia.
