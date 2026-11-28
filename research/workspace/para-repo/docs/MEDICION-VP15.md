# MEDICIÓN VP-15 · Coste de asignar el tipo de keyframe en el overlay

**Objetivo:** decidir **D-51** con datos. Una sola pregunta: ¿cuánto cuesta la línea `kf.type = 'BREAKDOWN'` en la rama de inserción de `_set_keyframe`, usando `options={"FAST"}`?

**Mitad de fidelidad: ya cerrada.** El mantenedor confirmó el 22 nov 2026 que el tipo no afecta a la forma de las curvas ni a su matemática; es solo visual. El manual lo describe igual. VP-15 **solo mide coste**.

**Arnés:** `medicion_vp15.py` · **Código de referencia:** `f00d655` (tag `r1-base`) · **Sin editar el addon.**

---

## 1. Por qué el régimen importa: scrub, no drag

| Gesto | Qué rama corre | Frecuencia de la línea del tipo |
| --- | --- | --- |
| **Drag** sobre el mismo frame | Camino rápido: `_find_point` encuentra el punto, sobrescribe valor | **Cero.** No hay inserción |
| **Scrub** | Cada tick es un frame nuevo → rama de inserción | **Por cada canal y cada frame** |

> **PREMISA RETRACTADA tras ejecutar VP-15 (22 nov 2026).** Aquí se afirmaba **~430 inserciones por segundo y por hueso**, multiplicando los 43 frames/s de scrub del **Host** por 10 canales. **Medido: 55,5 inserciones/s. Sobreestimación de 7,7×.** El error fue suponer que el Cliente inserta al ritmo del scrub del Host: **P-01 desacopla ambos ritmos** y fija el Cliente en **8,22 apply/s** (techo de 10 ya medido en VP-13), haga el Host lo que haga. En los datos la tasa es **plana** en todas las ventanas, así que **los tres regímenes de 60 s no aportaban información** en el estado actual del código. Ver `INFORME-VP15.md` §2. La tabla de arriba sigue siendo correcta en cualitativo: el drag no inserta, el scrub sí.

**Presupuesto de referencia, medido en VP-13:** `_write_pose` completo cuesta **0,23 ms** por escritura, unos **23 µs por canal**. Ese es el orden de magnitud contra el que se juzga el resultado.

## 2. Qué hace el arnés

Tres variantes, **reimplementaciones fieles** de `_set_keyframe` que difieren en una sola línea:

| Modo | Cuerpo |
| --- | --- |
| **A** | `insert(FAST)` → `update()` — línea base, sin tipo |
| **B** | `insert(FAST)` → **`kf.type = TYPE`** → `update()` |
| **C** | `insert(FAST, type=TYPE)` → `update()` — solo si la sonda confirma que el kwarg existe |

Alternan **solas cada 6 s**. Se registra por llamada: modo, rama (`insert`/`fast`), microsegundos y **número de keyframes de la curva** — para ver si escala con curvas largas, que es el alcance que VP-13 no cubrió.

**Por qué reimplementar en vez de envolver y añadir:** `_find_point` (`live_sync.py:897-906`) es un **escaneo lineal**. Envolver el original y luego volver a buscar el punto para asignarle el tipo añadiría un escaneo O(n) que el parche real no necesita, y sesgaría el resultado justo en el caso que preocupa. Las tres variantes hacen el mismo trabajo salvo la línea medida.

**Guarda de fidelidad:** al instalar, el arnés lee el código fuente de `_set_keyframe` y **aborta** si no encuentra los tokens esperados. No se instrumenta a ciegas si el código ha cambiado.

## 3. Protocolo

0. **Desactiva los addons de terceros, en particular `bone_manager_102`.** No es cosmético: ese addon lanza `AttributeError: 'Bone' object has no attribute 'select'` desde un `poll` (`io_customprops.py:406`), porque Blender 5.0 eliminó `Bone.select`. Blender evalúa los `poll` en cada redibujado, así que la excepción se repite y **consume hilo principal justo donde VP-15 mide microsegundos**. Con él activo, las tres variantes se miden sobre un suelo ruido que no es del addon. La corrida `host_ajeno_bone_manager_102` de VP-13 queda bajo la misma sospecha.
1. **Cliente**, sesión activa, `Pose Live Sync` ON y `Live Sync` OFF en ambos peers. Mismo equipo que VP-13 si se quiere comparar.
2. `RUN_PROBE = False` (valor por defecto). Scripting ▸ Text ▸ Open ▸ `medicion_vp15.py` ▸ **Run Script**.
3. **Scrub en el HOST**, no en el Cliente. El overlay que se mide corre en el Cliente y lo alimenta la pose que llega del Host. ~~Tres regímenes de 60 s~~: **medido que la tasa la fija P-01, no el gesto** (§1), así que basta **un tramo continuo de ~60 s** con scrub variado. Repetir tres regímenes solo tiene sentido si antes se corrige P-01.
4. F3 ▸ **«VP15 parar»**. Restaura el método original y vuelca el resumen.
5. Enviar el `vp15_cliente_<fecha>.jsonl` de tu carpeta de usuario **y** el resumen de consola.

**Efecto visible durante la medición:** el temporal alternará entre azul y el color por defecto cada 6 s. Es esperado, no es un fallo.

## 4. La sonda, aparte y sin sesión

`RUN_PROBE = True` responde dos cosas en segundos, sobre datos desechables que se borran:

- ¿`insert()` acepta el kwarg `type=` en esta versión de Blender?
- ¿asignar `.type` altera handles o interpolación de los **vecinos**, con `auto_handle_smoothing` en los dos modos?

**Debe ejecutarse SIN sesión conectada.** La sonda crea un objeto temporal, y con la sesión activa el Cliente **todavía publica por rutas sin cerrar** (DD-02, fase 1 sin aplicar): ese objeto podría viajar al Host y contaminar su escena. El arnés lo comprueba y **omite la sonda** si detecta sesión activa.

La segunda pregunta ya está respondida por el mantenedor; la sonda solo la corrobora con datos de su máquina.

## 5. Criterio de decisión propuesto — lo aprueba el mantenedor

Con la mediana por rama `insert` de cada modo:

| Resultado | Lectura |
| --- | --- |
| **B − A** dentro del ruido (≲1 µs, es decir <5 % de los ~23 µs por canal) | La línea es irrelevante. **D-51 se implementa** en la variante que salga mejor |
| **B − A** de varios µs pero **C − A** ≈ 0 | El kwarg evita el coste. **D-51 se implementa con `type=` en el insert** |
| Ambos con coste significativo | **Se renuncia al azul.** El tipo es la única palanca de color por keyframe; no hay atajo |

El umbral es una **propuesta**, no un dato. Se fija antes de medir para no elegirlo después de ver el número.

### 5.1 Resultado medido y revisión propuesta del umbral

**Ejecutada el 22 nov 2026.** `B − A = +2,90 µs` por inserción (+10,6 %), estratificado por `nkeys`, positivo en las cuatro ventanas temporales y con desplazamiento de toda la distribución. **Cae en la segunda casilla**: exigiría medir la variante C.

**Pero el umbral relativo se construyó sobre la premisa falsa de §1.** En términos absolutos: **17,6 µs por tick de apply sobre un presupuesto de 121,7 ms = 0,014 %**. Incluso en un techo teórico de 60 Hz sería ~1 ms por segundo.

| Salida | Qué implica |
| --- | --- |
| **Revisar el umbral a términos absolutos** *(recomendada)* | **D-51 se implementa en la variante B**, una línea. Requiere aprobación explícita del mantenedor, porque cambiar un criterio después de ver el número es justo lo que fijarlo antes quería evitar |
| **Cumplir la letra del umbral original** | Ejecutar la sonda y la variante C. Procedimiento: `RUN_PROBE = True`, lanzar el script **sin sesión conectada** (la sonda crea un objeto y DD-02 sigue abierto), conectar después, hacer scrub en el Host, parar |
| **Renunciar al azul** | Cerrar D-51 como no implementada. El tipo es la única palanca de color por keyframe |

**DECIDIDO por el mantenedor el 22 nov 2026, en dos tiempos.** Primero: umbral revisado a términos absolutos, **D-51 aprobada en la variante B**, e incorporación a la fase 1. **Después: revertida.** Ante la duda de si rompería el camino declarado bueno se investigó el código y apareció una fuga real —`update_external_dependencies` no pasa por `can_publish` y puede llevar el `type` al Host—. **D-51 queda aprobada en diseño y medida, pero diferida y sin fase asignada**, por coste de diagnóstico: toca `_set_keyframe`, el mecanismo de RG-02 y RG-03. Parche, criterios y análisis íntegros en **`ORDEN-FASE-1.md` §8**. El informe de la medición, con el control negativo y los tres defectos del arnés, está en `INFORME-VP15.md`.

## 6. Límites honestos

- **No ejecutado.** Quien escribe esto no tiene Blender ni `bpy`; el arnés está compilado y revisado, no probado en ejecución.
- La alternancia por bloques **no es perfectamente equilibrada**: cada modo ve tramos distintos del scrub. De ahí los 60 s por régimen y el uso de medianas, no de medias.
- Un solo hueso, como VP-13. El alcance **multi-hueso (CT-03)** sigue abierto y necesitaría su propia pasada.
- El arnés mide la rama de inserción con `update()` incluido, porque así es el código real. **No aísla `update()`**: para eso está P-04, que sigue abierta en su propio alcance.
