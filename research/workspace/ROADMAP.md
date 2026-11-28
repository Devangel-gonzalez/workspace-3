# ROADMAP · True Level

| Campo | Valor |
| --- | --- |
| Documento | ROADMAP-TRUELEVEL-001 |
| Versión | 1.0 |
| Fecha | 16 de noviembre de 2026 |
| Mantenedor | Soilent |
| Estado | Notas de planificación. **No normativo**: nada de este documento es un requisito de la release 1.0.0 |
| Origen | Trasladado desde el apéndice no normativo del SRS v1 (DEC-18), con una corrección de procedencia (EM-01) |
| Documentos normativos | `SRS.md` v2.1.1 · `TDD-PLAYBLAST-001.md` |

> **Por qué existe este fichero.** El roadmap y las notas de naming vivían dentro del SRS, donde un lector podía confundirlos con requisitos. Se trasladan aquí para que el SRS contenga solo especificación. **No se ha eliminado nada de fondo**: el roadmap se conserva en una sola copia (antes estaba duplicado) y el rationale de naming se conserva íntegro.

---

## 1. Árbol de producto

```
True Level Roadmap
│
├── True Level: Playblast ──┬── `Phantom Keyframe Update`
│                           └── `[REDACTED] Update`
│
├── True Level: [REDACTED] ────── `[REDACTED]`
│
└── True Level: [REDACTED]
```

Los marcadores `[REDACTED]` son deliberados: nombres de producto aún no anunciados.

---

## 2. True Level: Playblast 1.0.0 — R1

**Estado: en curso.** Es la release que especifica `SRS.md` v2.1.1.

**Método de implementación acordado (20 nov 2026).** Al declararse el TDD definitivo, el SRS y el TDD quedan congelados durante la programación. Los cambios, los intentos fallidos y sus causas se registran en un **diario de desarrollo privado** que no forma parte de este repositorio, que acumula las erratas y las reconcilia en un pase al cerrar cada fase. El orden de trabajo sale del TDD §10.10 y los commits del §10.11 (D-36). El asistente no dispone de Blender: cada parche lo ejecuta y verifica el mantenedor, y nada se declara funcionando sin su evidencia.

Núcleo: Live Sync de Modo Pose. Un Host anima, un Cliente reproduce en bucle y ve la edición en el frame exacto, sin render. LAN y misma máquina. Sin cuentas, sin configurar el router, sin pasar el `.blend` por terceros.

**Explícitamente fuera de R1**: keyframes fantasma, auto-keying, internet, Tailscale. La Funcionalidad 1 (armado continuo de commit/push por datablock) queda implementada pero **fuera de soporte**, conservada intacta.

---

## 3. `Phantom Keyframe Update` — siguiente fase

La primera actualización posterior a R1. Convierte la restricción «sin fantasmas» de R1 en una **capacidad deliberada y controlada**.

### 3.1 Comportamiento previsto

| Aspecto | Host | Cliente |
| --- | --- | --- |
| Persistencia de los fantasmas | **Persisten** al cerrar y reabrir el `.blend`, y al volver a hostear | **Efímeros** |
| Reaparición | — | Solo si el toggle del Host está activo |
| Control del usuario | Botones de **borrar** y **confirmar** | — |
| Destino de la confirmación | El **Dope Sheet del Host** | — |

- La persistencia se apoya en **ID Properties**, decisión del mantenedor.
- El modo se gobierna con `Phantom Keyframe Mode`. Las cláusulas condicionales que el SRS marca como *[reservado para la PKU]* (§3.5, §6.2, §7.9) se activan aquí.

### 3.1.1 Objetivo declarado por el mantenedor

> «Lo que quiero para la PKU es que sea **una herramienta consolidada y no un bug**: tener en la UI **control total** de los keyframes fantasma, **mejor control de su generación**, y poder **activar y desactivar** el modo Phantom Keyframe.»

De ahí se derivan tres requisitos de la fase:

| Requisito | Qué significa |
| --- | --- |
| **Herramienta, no efecto colateral** | Hoy el fantasma aparece como consecuencia de una ruta de código (retención en `_on_end`). En la PKU debe aparecer **porque el usuario lo pidió**, con generación gobernada explícitamente |
| **Control total desde la UI** | Inventario visible de los fantasmas existentes, y acciones sobre ellos: borrar, confirmar al Dope Sheet del Host, y activar/desactivar el modo |
| **Generación gobernada** | Decidir cuándo se genera un fantasma, en lugar de que se genere por la combinación «stream por selección + retención al confirmar» |

**Repro exacto del comportamiento actual**, aportado por el mantenedor y coincidente con el registrado en el TDD §6.2:

```
transformar → seleccionar otro hueso → volver → ver el keyframe fantasma generado
  ↳ repetible: moverse a otro frame → transformar → cambiar de hueso → volver → repetir
```

Ese ciclo es el que la PKU debe convertir en una herramienta deliberada. En R1 se elimina (D-02/03/04).

### 3.2 Trabajo que esta fase absorbe

| Punto | Origen |
| --- | --- |
| **Soporte y verificación de auto-keying** (D-28b) | Exclusión deliberada de R1. *El gate de publicación ya se corrigió en R1 (D-28a), lo que mejora la publicación con auto-key como efecto colateral; lo que queda aquí es declararlo capacidad soportada* |
| **Período de gracia** para retener el keyframe temporal hasta que llegue el push real | D-05, diferido desde R1. En R1 se restaura al deseleccionar y se acepta un parpadeo breve (KI-01) |
| **Posible consolidación de F1** | El mantenedor dejó abierta la puerta a recuperar el armado continuo por datablock dentro de esta fase. Hoy F1 se conserva intacta y sin soporte |
| Refactor de la poda a marcador de procedencia en la propia curva | X-01 opción (iii), diferido |

---

## 4. `Datalink TWS Update` — soporte de internet

Fase posterior a la `Phantom Keyframe Update`. **Nombre propuesto, no cerrado.**

### 4.1 Objetivo

Llevar el addon más allá de la LAN manteniendo la filosofía de producto: **plug and play**. Hostear → conectarse → editar. Sin cuentas de usuario, sin configurar el router, sin fricción.

- Un Host → **múltiples Clientes en redes distintas**.
- Relay propio, sin cuentas, si hay infraestructura. La capacidad de sostenerlo se condiciona a la popularidad del addon.
- Tailscale se descartó como solución de producto: exige configuración al usuario.

### 4.2 Rationale del nombre — analogía del mantenedor

> **Nota de procedencia.** El texto de esta subsección es **del mantenedor**, no material ajeno al proyecto. Estaba en el apéndice del SRS porque las notas provisionales no tenían otro sitio donde vivir, y en la primera revisión se clasificó erróneamente como «texto ajeno». **Es la justificación del nombre de esta fase.** Se conserva íntegro y sin editar.

Guía multiobjetivo mediante TWS + Datalink (en inglés se suele conocer como Multi-Target Engagement o Simultaneous Engagement usando TWS y DL).
El proceso funciona combinando tres elementos clave:

• **TWS (Track While Scan / Seguimiento mientras escanea)**: Es la capacidad del radar para seguir rastreando todo el espacio aéreo (creando "trazas" o soft-locks de múltiples enemigos) sin tener que fijar el haz en uno solo.

• **Canales de Datalink (DL)**: Mientras el radar sigue escaneando, envía actualizaciones de posición (velocidad y rumbo de cada objetivo) por radiofrecuencia a cada misil en el aire de forma independiente. En la interfaz de War Thunder verás que en tu radar aparecen líneas o indicadores conectando cada misil con su objetivo asignado mientras mantengas a los enemigos dentro de tu cono de escaneo.

• **Guiado Inercial + Radar Activo (IOG + ARH)**: Durante la primera fase del vuelo (fase media o mid-course), el misil vuela usando su sistema inercial (IOG) corregido constantemente por el datalink del avión. Cuando el misil llega a cierta distancia del enemigo (generalmente unos 15–16 km, momento conocido como Pitbull), enciende su propio radar interno (ARH) y deja de necesitar la ayuda de tu avión.

**Nombres candidatos que salieron de esa analogía:**

- Datalink Multi-Track (o Multi-Track Datalink)
- **Datalink TWS**
- Multi-Target Datalink
- Datalink Relay

### 4.3 Correspondencia con el producto

| Elemento de la analogía | Equivalente en el addon |
| --- | --- |
| Radar que sigue a múltiples objetivos sin fijar el haz | El Host atiende a varios Clientes a la vez sin dedicarse a uno solo |
| Datalink que actualiza a cada misil de forma independiente | Un canal de datos por Cliente, en redes distintas |
| Guiado inercial corregido por datalink | El Cliente reproduce su animación local y el Host la corrige en vivo |
| El misil se vuelve autónomo al llegar al objetivo | El Cliente conserva su `.blend` y su autonomía de reproducción |

---

## 5. Productos posteriores

`True Level: [REDACTED]` y sus actualizaciones. Sin especificación todavía. El requisito transversal que el mantenedor ya fijó es que el sistema debe admitir **rigs más complejos** —el caso de referencia es una cervitaura— mediante **ampliación declarativa**, no mediante reescritura.

---

## 6. Lo que este documento no arrastra

El apéndice del SRS v1 también contenía chat en crudo (DD-XX, D-39…D-47, «# Mensaje», «# Mensaje II»). **No se traslada aquí**: ese contenido ya está consolidado y trazado en el TDD (§9 y §17.H), y la única pieza con valor normativo pendiente —la confirmación de que el Cliente puede seleccionar armaduras y huesos— se rescató antes de borrar el apéndice y hoy es **§3.8 del SRS v2.0**.

---

_Fin del ROADMAP. Documento de planificación, no normativo. Los requisitos de la release vigente están en `SRS.md` v2.1.1._