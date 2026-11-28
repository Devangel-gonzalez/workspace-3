> From: https://chat.qwen.ai/c/a08c64af-2d03-49a7-bf67-dad7563633cb

# you asked

message time: 2026-11-20 23:51:04

Cuando transformo un hueso, luego selecciono otro, el keyframe temporal en el primer hueso permanece, a veces el animador si querria que ese keyframe temporal permaneciera mientras edita el segundo hueso y el tercero para acomodar una pose, pero otro animador tal vez al seleccionar otro hueso, querria que ese keyframe temporal desapareciera para no "ensuciar". Como lo arreglarias elegantemente y que para el usuario sea intuitivo?

---

# qwen response

Leí `live_sync.py` antes de responder, porque aquí el diagnóstico importa: **lo que describes no es un accidente, es una decisión load-bearing del código** — y eso cambia cuál es el arreglo elegante.

## Qué hace hoy tu código (y por qué)

En `_update_selection`, cuando el Host deja de seleccionar el hueso A, mandas `end` con `is_cancelled = matrices_equal(bone.matrix_basis, record["original"])`. Si el transform fue confirmado, llega `is_cancelled=False`, y `_on_end` en el cliente **deliberadamente no restaura**: _"el keyframe temporal debe mantenerse hasta que el commit/push real llegue por porcelain"_. Por eso el phantom de A persiste mientras editas B y C.

Y tiene que persistir, porque hay una restricción física: **el viewer está reproduciendo**. El sistema de animación sobrescribe los canales del hueso en cada frame; el phantom key es lo único que hace que un edit sin keyframe sobreviva dentro del loop. No puedes borrar el phantom y conservar el preview — son la misma cosa. Así que el dilema real no es "persistir vs. desaparecer", sino:

> **¿Qué significa "pasar al siguiente hueso"? ¿Seguir construyendo la pose, o terminar el experimento?**

Esas son las dos personas que describes, y el arreglo elegante es darles nombre, no un checkbox genérico.

## El diseño: dos modos con semántica de ciclo de vida + un verbo nuevo

| Modo               | Qué significa moverse a otro hueso                                                                         | Para quién                            |
| ------------------ | ---------------------------------------------------------------------------------------------------------- | ------------------------------------- |
| **Hold** (default) | Los phantoms se acumulan: el loop muestra la pose-en-progreso completa hasta que la keyfeas o la sueltes   | El que acomoda hombro → codo → muñeca |
| **Audition**       | El edit sin key se revierte al salir del hueso — en el loop _y en el Host_. "Lo que no keyfeas se evapora" | El que prueba ideas sin ensuciar      |

Tres detalles de UX que hacen esto intuitivo:

1. **Los nombres describen cuándo muere el phantom**, que es la pregunta mental del usuario. "Phantom Keyframe Mode: On/Off" no dice nada; `Hold` / `Audition` sí. El toggle va en el panel Synchronize, junto a 🦴 Pose Live Sync — no enterrado en Preferences.
2. **Keep no es un verbo nuevo: es `I`.** Keyframear ya convierte el phantom en real y el porcelain push lo retira (`invalidate_overlays`). El único botón nuevo que necesitas es **Drop Phantoms** (el "delete" de tu roadmap) y, para el pose-builder, **Key Pose**: keyfear _todos_ los huesos phantom de un click. Ese botón es un regalo real — hombro+codo+muñeca keyfeados juntos es exactamente como un animador cierra una pose.
3. **Hold es el default porque la selección es una señal ruidosa** (seleccionas para inspeccionar, box-select, etc.) y porque borrar por defecto trabajo sin key contradice tu promesa de README: _"Your work is safe"_. Audition es opt-in y visible.

Y nota que Audition **debe revertir también la pose del Host**, no solo limpiar el viewer. Si solo el viewer soltara el phantom, el loop mostraría A viejo mientras tu viewport muestra A movido: el viewer estaría mintiendo sobre la pose que construyes. La coherencia es lo que hace que el modo se sienta inteligente en vez de roto.

## La implementación es casi gratis (tu arquitectura ya la soporta)

Lo elegante: **Audition reutiliza el camino de cancelación que ya existe**. El Host tiene `record["original"]` en `_bones`; en `_update_selection`, para el hueso removido:

```python
if mode == AUDITION and confirmed and not keyed_since_snapshot:
    bone.matrix_basis = record["original"]   # suprimir depsgraph push
    is_cancelled = True                       # el cliente ya sabe restaurar
```

Cero cambios de protocolo, cero estado nuevo en el cliente. Pero hay tres prerequisitos reales en el código actual:

- **Hoy los phantoms confirmados son irreversibles.** La rama `is_cancelled=False` de `_on_end` hace `edit.backups.clear()` "para liberar memoria". Sin backups, ningún botón Drop puede restaurar nada. Primer cambio: mover el `_BoneEdit` a un registro `held` **con backups intactos** hasta que el porcelain lo resuelva. Son unos floats por canal; la memoria no es el problema.
- **El Host olvida el hueso al deseleccionarlo** (`del self._bones[bone_name]`). Para Key Pose, Drop y el contador necesitas un `self._held` en el streamer que sobreviva al cambio de selección y se retire cuando llegue el push real.
- **Guard de seguridad en Audition:** antes de revertir, verifica que no haya un key real en ese frame (si el animador ya keyfeó, revertir destruiría trabajo confirmado). Y el revert debe registrarse como paso de undo — un "se evaporó y Ctrl+Z no lo trae" sería aterrador.

Bonus: formalizar esto como maquinita de estados por hueso — `LIVE → HELD → COMMITTED / DROPPED` — ataca de paso tu flicker conocido (confirm+key+deselect rápido), que vive exactamente en esas transiciones. Y que re-seleccionar un hueso held **reuse** el overlay en vez de restore+recreate evita el pop de un frame en el viewer.

## El verdadero fix de "ensuciar" es visual, no conductual

La ansiedad del animador B no es que el phantom exista: es que **se ve idéntico a un key real** en el dope sheet. No puede distinguir comprometido de preview, y eso es lo que se siente como basura. Dos opciones, de barata a elegante:

- **Barata:** insertar el phantom con un `keyframe_point.type` distinto (p. ej. BREAKDOWN pinta azul nativamente). Distinción visual gratis en 4.5/5.x, con el caveat de que abusas de la semántica de breakdowns — documéntalo y guarda el type en el backup.
- **Elegante (4.4+, tu mínimo es 4.5):** poner los phantoms en una **layer de Action dedicada** ("Live Preview"). El dope sheet la agrupa, la colapsa y la oculta con un click de forma nativa; "Keep" es mover/re-key a la layer principal; y una layer con nombre es justo tu ítem de roadmap _"host phantoms that survive saving the .blend"_ — se autodocumenta dentro del archivo. Cuesta más (tu `_fcurve_container` ya lidia con channelbags de 5.0; las layers añaden blend semantics), pero es la versión "producto".

Y un **badge de estado** siempre visible en el panel/overlay: `● 3 phantoms · Hold`. Click = seleccionar esos huesos en el Host. El estado nunca es invisible, y "¿qué tengo sin commitear?" se responde de un vistazo.

## El cierre conceptual

Con auto-key (que ya está en tu Phantom Keyframe Update), el panorama queda completo sin conceptos nuevos: **Hold** = construir y revisar, **Audition** = experimentar, **auto-key** = commitear sobre la marcha (el phantom solo existe durante el drag y el problema de ensuciar casi desaparece solo). Un toggle, un botón Drop, un botón Key Pose, un badge — y `I` sigue siendo el verbo de confirmar, como en todo Blender.

Esto es, literalmente, el spec de tu Phantom Keyframe Update: el modo, los botones keep/delete y el auto-key que ya prometiste en el roadmap, pero con la pregunta de diseño resuelta — el phantom no es basura, es el preview; la basura era no poder distinguirlo ni matarlo. Yo lo documentaría como decisión D-xx en el TDD con la tabla de estados, porque la rama `is_cancelled=False` dejará de ser un comentario en español dentro de `_on_end` y pasará a ser una política con nombre.

---

Powered by [AI Exporter](https://saveai.net)
