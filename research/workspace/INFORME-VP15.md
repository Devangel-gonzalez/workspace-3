# INFORME VP-15 · Coste de asignar el tipo de keyframe en el overlay

| Campo | Valor |
| --- | --- |
| Verificación | **VP-15** (TDD §15.4) · puerta de **D-51** (TDD §9.1) |
| Archivo de datos | `vp15_cliente_20261122-222724.txt` (contenido JSONL) · 4642 líneas |
| Fecha de la corrida | 22 nov 2026, 22:27:24 |
| Rol del equipo medido | **Cliente**. Scrub ejecutado en el **Host** — procedimiento **correcto** |
| Duración registrada | **53,7 s** |
| Registros de llamada | **4641 en el archivo** · **4730 en memoria** (89 perdidos, ver §9) |
| Versiones del arnés | corrida con `medicion_vp15.py` de 375 L; corregido a 412 L tras la corrida |
| Estado | **Ejecutada y decidida.** D-51 aprobada en variante B, pero **diferida sin fase asignada** (22 nov 2026) |

---

## 1. Veredicto

**Asignar `kf.type = 'BREAKDOWN'` cuesta +2,90 µs por inserción.** El efecto es real, está por encima del suelo de ruido y se sostiene al estratificar y al mirar la distribución completa.

**Y es irrelevante en términos absolutos: 17,6 µs por tick de apply, sobre un presupuesto de 121,7 ms.** Eso es **0,014 %**.

| Comparación | Valor |
| --- | --- |
| Sobrecoste por tick de apply (6,05 inserciones × 2,90 µs) | **17,6 µs** |
| Presupuesto por tick a 8,22 ticks/s | **121,7 ms** |
| Fracción del presupuesto | **0,0144 %** |
| Frente a `_write_pose` completo (VP-13: 230 µs/tick) | **+7,6 %** |
| Frente al retardo de **P-01** (100 ms de `settimeout`) | **0,018 %** |
| Sobrecoste total acumulado en 24,3 s de exposición al modo B | **4,03 ms** = 0,0166 % del tiempo de pared |

El cuello de botella del overlay sigue siendo **P-01**, por un factor de unos **5700×**. D-51 no compite con nada.

---

## 2. El régimen real: P-01 vuelve a aparecer, y tumba una premisa mía

| Métrica | Medido |
| --- | --- |
| Ticks de apply | **442** en 53,7 s → **8,22 ticks/s** |
| Canales por tick | **10** en 418 de las 442 agrupaciones |
| Llamadas por segundo | 87,0 / 90,0 / 89,0 / 80,0 / 85,0 en ventanas sucesivas de 10 s |
| Inserciones por segundo | **55,5** |

**La tasa es plana.** No hay régimen lento, medio y rápido en los datos: el Cliente aplica ~8 veces por segundo **independientemente de lo rápido que se haga scrub en el Host**. Es exactamente el techo de **P-01** que VP-13 midió (máx. 10 apply/s, causa `_listener.settimeout(0.1)` en `live_sync.py:270`). Aquí se confirma por segunda vez, con otro instrumento.

> **Errata mía, retractada.** El protocolo (`MEDICION-VP15.md` §1) y la fila de VP-15 afirmaban **~430 inserciones por segundo y hueso**, multiplicando los 43 frames/s de scrub del Host por 10 canales. **Falso: son 55,5/s, una sobreestimación de 7,7×.** El error fue suponer que el Cliente inserta al ritmo del scrub del Host. **P-01 desacopla ambos ritmos**, y ya lo había medido yo mismo en VP-13. La premisa de frecuencia sobre la que construí el umbral de decisión estaba mal.

Consecuencia práctica: los tres regímenes de 60 s del protocolo **no aportaban información** en el estado actual del código. La corrida de 53,7 s es suficiente para el régimen alcanzable.

---

## 3. La estructura de los datos: los ticks son bimodales

Las 418 agrupaciones de 10 canales se reparten en **dos clases puras, nunca mezcladas**:

| Clase | Ticks | Rama | `nkeys` | Lectura |
| --- | --- | --- | --- | --- |
| **Tick de frame nuevo** | **253** | 10 inserciones, 0 camino rápido | 12 | El frame cambió: ningún canal tiene punto en ese frame |
| **Tick de frame repetido** | **165** | 0 inserciones, 10 camino rápido | 13 (130 ticks) · 12 (35 ticks) | El frame no cambió: el punto ya existe y se sobrescribe |

**Cero ticks con mezcla de ramas.** Esto valida el modelo del overlay: la rama la decide el frame, no el canal. Y explica la aparente anomalía de `nkeys` 12 vs 13: **no es un efecto de longitud de curva**, son dos poblaciones distintas. Doce claves frente a trece no pueden costar 10 µs de escaneo lineal.

`nkeys` se mantiene en 12–13 durante toda la corrida: **la curva no acumula claves**, `_restore` poda el temporal. No hay deriva ni confusor por crecimiento.

---

## 4. El control negativo que salió bien sin haberlo planeado

En el arnés, la rama `fast` **es código idéntico en los modos A y B**: no asigna tipo en ninguno de los dos. Solo la rama `insert` difiere. Por tanto la rama `fast` funciona como **control negativo**: cualquier delta que aparezca ahí es ruido de medición, no efecto del parche.

| Rama | Delta bruto del resumen | Delta estratificado por `nkeys` |
| --- | --- | --- |
| `fast` (control negativo) | **+2,7 µs (+9,0 %)** ← espurio | **+0,21 µs** |
| `insert` (la medición) | +2,9 µs (+10,6 %) | **+2,90 µs** |

**El titular del resumen para la rama `fast` era una paradoja de Simpson.** El modo A tuvo el 34 % de sus llamadas `fast` en el estrato barato (`nkeys`=12, mediana 22,6 µs) y el modo B solo el 4,3 %. Al comparar poblaciones distintas, la mediana global se desplazó sin que el código difiriera en nada:

| `nkeys` | A | B | Delta |
| --- | --- | --- | --- |
| 12 | n=330 · 22,6 µs | n=30 · 20,8 µs | **−1,80 µs** |
| 13 | n=641 · 32,5 µs | n=660 · 32,8 µs | **+0,30 µs** |

**Utilidad del accidente:** el control negativo sitúa el **suelo de ruido en ~0,2 µs**. El delta de la rama `insert` es **14 veces** ese suelo. La medición tiene resolución de sobra para el efecto que busca.

---

## 5. El delta real, estratificado y estable

Rama `insert`, único estrato presente (`nkeys`=12 en ambos modos):

| Modo | n | Mediana |
| --- | --- | --- |
| A · `insert(FAST)` + `update()` | 1590 | **27,4 µs** |
| B · `insert(FAST)` → `.type` → `update()` | 1390 | **30,3 µs** |
| **B − A** | | **+2,90 µs (+10,6 %)** |

Por ventana temporal, para descartar que sea un artefacto de un tramo:

| Ventana | A mediana | B mediana | Delta |
| --- | --- | --- | --- |
| 0–10 s | 27,4 (n=170) | 31,8 (n=330) | **+4,30** |
| 10–20 s | 28,5 (n=450) | 29,9 (n=200) | **+1,45** |
| 30–40 s | 28,2 (n=270) | 29,9 (n=460) | **+1,75** |
| 40–50 s | 26,4 (n=340) | 30,3 (n=400) | **+3,90** |

**Positivo en las cuatro ventanas**, magnitud 1,5–4,3 µs. Las ventanas 20–30 y 50–60 no tienen ambos modos con n≥20.

La exposición estuvo equilibrada: A 29,3 s a 87,3 calls/s, B 24,3 s a 85,5 calls/s. **Ningún tick mezcla modos**, así que no hay contaminación en la frontera de los bloques de 6 s.

---

## 6. La forma de la distribución confirma que es coste, no cola

| Percentil | A | B | Delta |
| --- | --- | --- | --- |
| p10 | 21,7 | 24,0 | +2,3 |
| p25 | 22,5 | 24,8 | +2,3 |
| p50 | 27,4 | 30,3 | +2,9 |
| p75 | 32,5 | 36,5 | +4,0 |
| p90 | 36,0 | 40,0 | +4,0 |
| p99 | 56,1 | 60,8 | +4,7 |

**Toda la distribución se desplaza**, no solo la cola. Es la firma de un coste constante añadido por llamada, que es exactamente lo que hace un setter de RNA. Si el efecto fuera un tag al depsgraph pagado de forma diferida, aparecería como cola pesada con p10 intacto. No es el caso.

---

## 7. Robustez: qué pasa si P-01 se corrige

El argumento no depende del techo actual. Extrapolando el coste por inserción medido:

| Escenario | Ticks/s | Sobrecoste | % del tiempo de pared |
| --- | --- | --- | --- |
| Medido hoy (P-01 presente) | 8,22 | 17,6 µs/tick | **0,014 %** |
| P-01 con `0.1 → 0.01` (estimación honesta de VP-13: ~17–18 apply/s) | 18 | 31,8 µs/tick | **0,057 %** |
| Techo teórico de 60 Hz | 60 | 105,3 µs/tick | **0,105 %** |

**Incluso en el techo teórico de 60 Hz, D-51 cuesta ~1 ms por segundo.** La conclusión es estable frente a la corrección de P-01, que es la decisión pendiente dominante.

---

## 8. Fidelidad del parche medido

El modo B implementa **exactamente** la especificación de D-51, incluida la condición de orden:

```python
kf = fcurve.keyframe_points.insert(frame, value, options={"FAST"})
kf.type = 'BREAKDOWN'      # ANTES del update() que ya existe
fcurve.update()
```

El tipo se asigna **antes** de `fcurve.update()`, como exige la nota de D-51 (P-04: ese `update()` rehace ordenamiento y handles). Lo medido es lo que se implementaría.

La mitad de fidelidad —que el tipo no altera la forma de la curva ni su matemática— quedó cerrada por confirmación del mantenedor el 22 nov 2026 y por el manual.

---

## 9. Lo que NO se midió, y los defectos del arnés

**Huecos de la corrida:**

| Hueco | Consecuencia |
| --- | --- |
| **Variante C nunca corrió** | `modes = ["A","B","C"] if allow_c else ["A","B"]`, y `allow_c` depende de la sonda. Con `RUN_PROBE=False` la sonda no se ejecutó → C excluida. **Se desconoce si `insert(..., type=...)` existe en 4.5/5.2** |
| **Sonda de handles vecinos no ejecutada** | Iba dentro de la sonda. La pregunta de los vecinos queda cubierta por la confirmación del mantenedor, no por medición |
| **Un solo hueso, un solo régimen, 53,7 s** | No hay datos de multi-hueso (CT-03) ni de curvas largas. El coste por inserción es por canal, así que escalar huesos multiplica ambos lados por igual |
| **Versión de Blender no registrada** | El arnés no la guardaba. Añadido tras la corrida |

**Tres defectos míos en el arnés, corregidos** (375 → 412 líneas, `py_compile` OK):

| Defecto | Efecto en la corrida | Corrección |
| --- | --- | --- |
| `Rec.__init__` no guardaba `self.path`, pero `summarize` lo imprimía al final | `AttributeError: 'Rec' object has no attribute 'path'` **después** de imprimir la tabla y los deltas. **Los números impresos son completos y válidos**: se calculan de `rec.rows`, en memoria | `self.path = path` |
| `rec.close()` iba después de `summarize`, sin `finally` | El buffer no se vació: **89 registros de la cola se perdieron** (4730 en memoria → 4641 en archivo). Y `_STATE` no se limpió | `try/finally`; el cierre y la limpieza ya no dependen del resumen. Además `flush()` cada 250 registros |
| El resumen comparaba medianas globales sin estratificar | Produjo el titular espurio de +2,7 µs en la rama `fast` (§4) | El resumen ahora estratifica por `nkeys`, pondera, y **declara la rama `fast` como control negativo** |

**El método original sí quedó restaurado**: `stop()` reasigna `cls._set_keyframe` **antes** de llamar a `summarize`, así que el fallo no dejó el overlay instrumentado. No hace falta reiniciar Blender por eso.

---

## 10. Decisión pendiente del mantenedor

**El umbral fijado antes de medir no se cumple tal como está escrito.** Decía: `B − A ≲ 1 µs` ⇒ implementar; varios µs pero `C − A ≈ 0` ⇒ usar el kwarg; ambos costosos ⇒ renunciar al azul. Salió **+2,90 µs**, que cae en la segunda casilla y **exigiría medir C**.

**Ese umbral lo escribí yo sobre una premisa falsa** (§2: 430 inserciones/s en lugar de 55,5). El umbral relativo del 5 % de 23 µs por canal parecía razonable con esa frecuencia; con la frecuencia real, el coste absoluto es 0,014 % del presupuesto.

**Recomendación:** implementar D-51 en la variante B —una línea— y revisar el umbral a términos absolutos. **Pero cambiar un criterio después de ver el número es exactamente lo que fijarlo antes quería evitar**, así que la revisión la aprueba el mantenedor, no yo. Las tres salidas están en §5 de `MEDICION-VP15.md`.

### 10.1 Decisión tomada — 22 nov 2026

**El mantenedor aprueba revisar el umbral a términos absolutos e implementar la variante B.** D-51 queda aprobada.

**Y amplió la fase 1 para incluirla… y lo revirtió el mismo día**, al dudar de que pudiera romper el camino declarado bueno. La duda se investigó en el código y **tenía una base real**: `update_external_dependencies` no pasa por `can_publish` y puede llevar el campo `type` al Host. El análisis completo, con los cuatro miedos descartados y la fuga confirmada, está en **`ORDEN-FASE-1.md` §8.2**. **D-51 queda diferida sin fase asignada.** El motivo no es riesgo alto sino **coste de diagnóstico**: toca `_set_keyframe`, el mecanismo de RG-02 y RG-03.

| Consecuencia | Registro |
| --- | --- |
| La fase **vuelve a 3 archivos** tras la reversión | `ORDEN-FASE-1.md` §0.2, §6 y control de alcance |
| El parche de D-51, dos líneas en `live_sync.py:1296`, queda **fuera de la fase** | `ORDEN-FASE-1.md` §8.5 |
| **Dos commits**, P1–P5 y P6–P8, como en la orden original | `ORDEN-FASE-1.md` §6 paso 2 |
| Criterios **AC-F1-13/14/15** conservados, más el nuevo **AC-F1-16**: el azul no debe aparecer en el Dope Sheet del Host | `ORDEN-FASE-1.md` §8.3 |
| Regresión **RG-07** conservada: forma de la curva idéntica salvo el campo `type` | `ORDEN-FASE-1.md` §8.4 |
| **Precondición dura** para retomar D-51: rutas de publicación del Cliente cerradas y verificadas antes | `ORDEN-FASE-1.md` §8.2, `DIARIO-DESARROLLO.md` entrada 002 |

**El kwarg `insert(..., type=...)` no se usa**: su disponibilidad en 4.5 no está verificada porque la sonda no se ejecutó. La variante B no depende de ninguna característica de versión, así que ese hueco **no bloquea** el parche.

**Registrado como límite de esta verificación:** VP-15 mide el coste en el régimen que P-01 permite hoy. No mide el overlay sin P-01, ni multi-hueso, ni curvas largas.

---

_Informe VP-15 · datos en `vp15_cliente_20261122-222724.txt` · arnés `medicion_vp15.py` · protocolo `MEDICION-VP15.md`._
