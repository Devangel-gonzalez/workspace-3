# INFORME VP-13 · Medición del retardo del keyframe temporal

**Estado:** medición ejecutada · evidencia registrada
**Fecha de las tomas:** 2026-11-20, 22:24–22:57, según el reloj del equipo del mantenedor (ver §9)
**Arnés:** `medicion_livesync.py` (solo observación; sin cambios en el addon, sin temporizadores nuevos)
**Datos:** 15 informes `.jsonl` en `docs/logs/medicionestemp/` · 7 pares Host/Cliente alineados por reloj de pared
**Blender:** 5.2.0 LTS · módulo `bl_ext.user_default.multi_user.live_sync`
**Código medido:** `f00d655` (73/73 `.py` sin cambios desde entonces)

---

## 0. Veredicto en una línea

**P-01 queda confirmado y es la causa dominante.** El canal entrega como máximo **10 actualizaciones por segundo**, y ese techo no se mueve aunque el Host produzca tres veces más. **P-05 queda confirmado como causa secundaria**, en el Host. **P-04 no es el cuello de botella**: el Cliente está prácticamente ocioso.

---

## 1. La prueba decisiva

258 segundos de datos del Cliente, sumando las siete fases:

| Magnitud | Resultado |
| --- | --- |
| Máximo absoluto de `apply` por segundo | **10** |
| Segundos con más de 10 `apply` | **0 de 258** |
| Mínimo del hueco máximo entre llegadas | **107,9 ms** |
| Mediana del hueco máximo entre llegadas | **109,7 ms** |
| Segundos con ese hueco por debajo de 90 ms | **0 de 258** |

El hueco entre ráfagas nunca baja de ~108 ms. Ni una vez. Eso no es variabilidad de carga: es un **temporizador**. Y el valor coincide con `settimeout(0.1)` más el coste del propio bucle.

`live_sync.py:270` (Host):

```python
self._listener.settimeout(0.1)   # "Paces the service loop"
```

`_service_loop` (`:284-309`) hace `accept()` → espera hasta 100 ms → **y solo entonces** vacía `_outbound`. La cola de salida se vacía **10 veces por segundo**, independientemente de cuánto se haya producido.

El Cliente no tiene ningún límite propio: su `_read_loop` usa `sock.settimeout(None)` (`:374`, bloqueo puro) y `_drain_inbox` corre en cada tick, 38–48 veces por segundo, con `MAX_DRAIN_PER_TICK = 256`. **El Cliente está esperando; el Host no le manda.**

### La firma inequívoca

Si el techo estuviera en el Cliente, subir la producción del Host no cambiaría el tamaño de las ráfagas. Si está en el vaciado del Host, subir la producción **llena más cada ráfaga** sin aumentar el número de ráfagas. Esto es lo medido:

| Fase | Host produce/s | `outbound_max` | Cliente recibe/s | Ráfaga máx | **Cliente aplica/s** | Hueco entre ráfagas |
| --- | --- | --- | --- | --- | --- | --- |
| reposo | 8,4 | 1 | 8,8 | 1 | **8,6** | 138 ms |
| drag de hueso | 25,6 | 4–5 | 26,1 | 3–4 | **9,1** | 110 ms |
| scrub lento | 10,5 | 1,8 | 10,4 | 1,1 | **8,4** | 162 ms |
| scrub medio | 13,0 | 1,9 | 12,5 | 1,2 | **8,5** | 146 ms |
| scrub rápido | 17,9 | 2,4 | 17,2 | 1,6 | **8,7** | 140 ms |
| scrub rápido en bucle | 17,7 | 2,4 | 16,6 | 1,6 | **8,6** | 130 ms |

La producción sube **3 veces** (8,4 → 25,6). La cola se hace **5 veces** más profunda (1 → 5). Las ráfagas se hacen **4 veces** más grandes (1 → 4). Y `apply` se queda clavado en **8,4–9,1**.

Cada ráfaga trae varios mensajes del mismo hueso; `_drain_inbox` los coalesce y aplica solo el más nuevo (`:1558-1571`). Ráfagas de 3 → 1 apply. **10 ráfagas/s → 10 applies/s como techo absoluto.**

---

## 2. Por qué se congela justo cuando más rápido vas

Esta es la tabla que responde a tu descripción de los tres regímenes. `frame_changes` cuenta las veces que el Host cambia de frame; `apply` cuenta los keyframes temporales que el Cliente llega a escribir:

| Fase | Frames que recorres/s | Keyframes que ves/s | Cobertura | Lo que percibes |
| --- | --- | --- | --- | --- |
| scrub lento | 5,7 | 8,4 | **100 %** (sobra capacidad) | sigue correctamente |
| scrub medio | 11,0 | 8,5 | **77 %** | retardo perceptible |
| scrub rápido | 21,3 | 8,7 | **41 %** | va muy por detrás |
| scrub rápido (pico) | **43** | 10 | **23 %** | parece congelado |

**El numerador está fijo; el denominador lo pones tú.** Cuanto más rápido arrastras, menor fracción de tu recorrido llega a representarse. No es que se detenga: es que se queda en 9 por segundo mientras tú pasas por 43.

Y hay un dato que descarta el "congelado" literal: **no hubo ni un solo segundo sin llegadas ni sin apply** en ninguna de las cuatro fases de scrub. El canal nunca se paró. Lo que se para es tu percepción de seguimiento, porque el keyframe salta entre frames muy separados mientras el playhead corre.

---

## 3. P-05 · Confirmado, secundario, y está en el Host

El coste de `HostPoseStreamer._update` se dispara durante el scrub:

| Fase | ms por llamada | Llamadas/s | ms/s ocupados | % del hilo principal |
| --- | --- | --- | --- | --- |
| reposo | **0,11** | 49,4 | 15,1 | 1,5 % |
| drag de hueso | 1,04 | 41,7 | 52,8 | 5 % |
| scrub lento | 1,97 | 43,9 | 96,2 | 10 % |
| scrub medio | **11,82** | 31,9 | 382,9 | 38 % |
| scrub rápido | **9,90** | 36,9 | 370,0 | **37 %** (pico 68 %) |
| scrub rápido bucle | 9,74 | 38,5 | 379,8 | 38 % (pico 74 %) |

**90 veces más caro por llamada** que en reposo. Consecuencias medidas:

- Los ticks del Host caen de **49,4/s a 31,9–38,5/s**. El objetivo son 60.
- El peor hueco entre ticks durante scrub rápido: **174,2 ms** (t=24 s: 26 ticks, 654 ms de ese segundo dentro de `_tick`).
- El Host muestrea a ~37 Hz mientras tú recorres hasta 43 frames/s: **algunos frames no se muestrean nunca**, se pierden antes de llegar al socket.

Esto es inanición real del hilo principal, y es una **segunda pérdida independiente** de la de P-01. Agrava el mismo síntoma.

**Attribución interna pendiente.** Lo medido es el método completo. La única operación de `_update` que puede costar 10 ms es el acceso al grafo evaluado (`:727-728`, `evaluated_depsgraph_get()` + `evaluated_get()`), que durante un cambio de frame fuerza la evaluación del rig. Pero **no lo he medido por línea, así que no lo afirmo**: requiere una segunda medición más fina (VP-14).

---

## 4. P-04 · No es el cuello de botella

Coste unitario en el Cliente, medido:

| Fase | `apply` | `_write_pose` | `_restore` |
| --- | --- | --- | --- |
| scrub lento | 0,67 ms | 0,44 ms | 0,42 ms |
| scrub medio | 0,56 ms | 0,34 ms | 0,33 ms |
| scrub rápido | 0,40 ms | 0,23 ms | 0,22 ms |
| scrub rápido bucle | 0,39 ms | 0,23 ms | 0,22 ms |

Presupuesto total del hilo principal del Cliente durante scrub rápido: **8,6 ms por segundo = 1 %**. Pico: 11,5 ms/s.

El Cliente está ocioso. `fcurve.update()` incondicional (P-04) cuesta, en este rig y con estas curvas, **menos de un cuarto de milisegundo por escritura**. La hipótesis de que el apply era caro queda **descartada para el caso medido**.

**Alcance de la medición, para no exagerar:** se transmitió **un solo hueso** (la producción ≈ los cambios de frame, no el múltiplo). P-04 sigue abierto para multi-hueso (CT-03) y para curvas largas, porque `fcurve.update()` escala con el número de puntos, no con el de huesos. Lo que queda descartado es que sea la causa de este síntoma, no que exista.

---

## 5. El addon ajeno

El primer informe (`host_ajeno_bone_manager_102`, 22:24:25, 70 s) tiene **`frame_changes = 0` en los 70 segundos**: no hubo scrub en esa toma. Sirve de línea base en reposo, pero **no permite juzgar el efecto de `bone_manager_102` durante el scrub**. No lo afirmo en ningún sentido.

No hace falta: el techo de 10 Hz aparece igual en reposo, donde los `poll` de ese addon apenas se evalúan, y en las seis fases siguientes. **La causa está en nuestro código, con el addon ajeno desactivado.**

Los `IndexError` y `AttributeError` que viste son de `bone_manager_102` y son incompatibilidad de ese addon con Blender 5.2. Verificado: nuestro código no usa `.bone.select` ni indexa `constraints[...]` sin comprobar. No son nuestros y no afectan a esta conclusión.

---

## 6. Presupuesto de latencia (extremo a extremo)

| Etapa | Aportación típica | Peor caso medido |
| --- | --- | --- |
| Espera del turno de `_update` en el Host | ~27 ms (37 Hz) | 174 ms de inanición |
| **Espera del vaciado de `_outbound`** | **~50 ms** | **~100 ms** |
| Transporte (loopback, misma máquina) | ~0 | ~0 |
| Espera del tick del Cliente | ~13 ms | 44 ms |
| Apply + escritura + restore | 0,4 ms | 1,4 ms |
| **Total** | **~90 ms** | **~320 ms** |

El término que domina es el que arregla una línea.

---

## 7. Qué esperar de la corrección — sin prometer de más

**D-10 / P-01: `settimeout(0.1)` → `0.01`** en `live_sync.py:270`.

Sube el techo de vaciado de 10 Hz a 100 Hz, por encima del tope de producción de 60 Hz (`UPDATE_INTERVAL = 1/60`). Con eso el cuello del socket desaparece.

**Efecto esperado, honesto:** durante scrub rápido el Cliente pasaría de ~8,7 a **~17–18 applies/s** — el Host hoy no produce más que eso. Durante un drag, de ~9 a **~26/s**. La latencia bajaría unos 45 ms de los ~90 actuales.

**No llega a 60 Hz.** Para eso hay que resolver también P-05, y eso no es una línea: `_update` a 60 Hz con el coste actual serían 594 ms/s, el 59 % del hilo principal. Ese es un trabajo aparte.

**Coste del cambio:** el hilo de servicio pasa de 10 a 100 iteraciones/s. Es un hilo de fondo, no el principal; son 100 `accept()` por segundo sobre un socket sin conexiones pendientes. El trabajo total de fan-out es el mismo, repartido en más lotes menores. Bajar de 0,01 no compra nada, porque la producción ya está limitada a 60 Hz.

**Recomendación:** la corrección de P-01 entra en el lote barato de R1, como estaba previsto. P-05 se registra y se mide fino (VP-14) antes de tocar nada, igual que H-04.

---

## 8. Qué se registra

| ID | Antes | Ahora |
| --- | --- | --- |
| **P-01** | Hipótesis con mecanismo identificado | **CONFIRMADO con medición.** Techo de 10 Hz, 0 excepciones en 258 s. Causa dominante. Corrección D-10 en R1 |
| **P-05** | Sin registrar | **NUEVO, CONFIRMADO.** Inanición del hilo principal del Host durante el scrub: `_update` 0,11 → 9,90 ms/llamada, 37 % del hilo, ticks 49 → 37/s, hueco máx 174 ms. Secundario. Atribución por línea pendiente (VP-14) |
| **P-04** | Candidato a cuello de botella | **Descartado como causa de este síntoma.** 0,23 ms por escritura; Cliente al 1 %. Sigue abierto para multi-hueso y curvas largas |
| **VP-13** | Pendiente de ejecutar | **EJECUTADA.** 7 fases, 7 pares, 258 s de datos de Cliente |
| **VP-14** | — | **NUEVA.** Medición por línea dentro de `_update` para atribuir el coste de P-05 |

**Sin cambios en el código.** Esta medición no toca el addon: el arnés envuelve métodos en runtime y los restaura al parar. Los 73 `.py` siguen intactos.

---

## 9. Condiciones y límites de validez

- **Un hueso** transmitido. Multi-hueso (CT-03) no medido.
- **Ambos peers en la misma máquina** (los dos informes salen del mismo perfil de Windows), así que el transporte es loopback y no aporta latencia. En LAN el término de red se suma, pero el techo de 10 Hz es del Host y no cambia.
- **`snap to user time` OFF**, como pediste. No se tocó.
- **Blender 5.2.0 LTS**, según `bpy.app.version_string`. El mantenedor confirmó que probó **primero en 5.2.2** y **ahora en 5.2.0 LTS**: los documentos declaraban solo la primera y ahora declaran **las dos** (SRS v2.1.1 changelog 41, TDD v4.4). Esta medición se tomó sobre 5.2.0 LTS. El mínimo declarado no cambia: 4.5.0. **Rectificación propia:** el manifiesto **no** declaraba ninguna versión probada; solo fija `blender_version_min = "4.5.0"`. Atribuirle la declaración de 5.2.2 fue un error mío en la primera redacción de este informe.
- El rig de referencia y la escena son los tuyos; los costes absolutos de P-05 dependen de ese rig. El techo de P-01 no depende del rig.
- **Reloj del equipo.** Los informes están marcados **2026-11-20**; la fecha de la que dispongo yo es **2026-11-16**. Cuatro días de diferencia. No afecta a esta medición porque los dos peers son la misma máquina y comparten reloj, pero **el alineado por reloj de pared solo es válido entre equipos con los relojes sincronizados**. Si se repite en LAN con dos máquinas, hay que comprobar el desfase antes de alinear.
