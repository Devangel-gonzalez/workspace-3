<div align="right">

[English](README.md) · **Español**

</div>

<div align="center">

# True Level: Playblast

**Playblast en vivo, sin renderizar. Anima mientras se reproduce.**

[![License](https://img.shields.io/badge/licencia-GPL--3.0--or--later-blue)](LICENSE)
[![Blender](https://img.shields.io/badge/Blender-4.5%2B-orange)](https://www.blender.org/)
[![Version](https://img.shields.io/badge/versión-1.0.0-brightgreen)](blender_manifest.toml)
[![Platforms](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)](blender_manifest.toml)

<!-- MEDIA 01 · sustituye la cita por la línea <img> de abajo cuando tengas el archivo -->
> 🎬 **`docs/media/01-hero.gif`** — Dos monitores. Izquierda: manos posando un personaje. Derecha: el mismo personaje reproduciéndose en bucle, sin parar, con las ediciones cayendo dentro de la animación en marcha.

<!-- <img src="docs/media/01-hero.gif" alt="Editando en un monitor mientras la animación sigue reproduciéndose en el segundo" width="900"> -->

</div>

---

## Deja de pulsar Play

Posas un frame. Le das a play. Paras. Vuelves al frame. Ajustas. Play otra vez.

Cientos de veces al día. **Cada vez que quieres comprobar tu trabajo, tienes que dejar de hacerlo.**

Playblast mantiene tu animación reproduciéndose mientras la editas. Un segundo viewport reproduce tu escena en bucle y no se detiene nunca: tus cambios aparecen dentro de ese bucle al instante, en contexto, en movimiento.

Segundo monitor, segunda instancia de Blender, la misma máquina. **Sin render. Sin exportar. Sin parar.**

Y cuando alguien más necesite verlo, se conecta desde su máquina y ve el mismo bucle en vivo.

<div align="center">

| | |
| :---: | :---: |
| 🧍 **Solo** | 👥 **Con otros** |
| Un monitor de revisión en vivo que no se detiene | Sesiones de revisión en vivo desde cualquier máquina |
| Una máquina · sin red | Misma red local |

</div>

---

## 🧍 Solo — tu propio monitor de revisión en vivo

**Este es el que te cambia el día.** No necesitas otra persona, ni un estudio, ni red, ni granja de render. Necesitas una segunda ventana de Blender.

```
   TU MÁQUINA
   ┌──────────────────────────┐        ┌──────────────────────────┐
   │  Blender #1   ·   HOST   │  pose  │  Blender #2   ·  VISOR   │
   │                          │ ─────► │                          │
   │  aquí posas y keyeas     │  vivo  │  reproduce en bucle,     │
   │                          │        │  no se detiene nunca     │
   └──────────────────────────┘        └──────────────────────────┘
         monitor 1                           monitor 2
```

Se configura una vez:

1. **Blender #1** — abre tu archivo de animación. Barra lateral (`N`) ▸ **Multiuser** ▸ **Hosting** ▸ pulsa **Host** y luego **Init**.
2. **Blender #2** — abre una escena nueva vacía. La misma pestaña ▸ selecciona el preset **`localhost`** que viene con el addon ▸ pulsa **Connect**.
3. Lleva Blender #2 a tu segundo monitor, ajusta el rango de frames que quieras ver y pulsa **Play**.

Ahora vuelve a Blender #1 y anima. El bucle sigue corriendo. Cada pose que tocas aparece en él mientras se reproduce.

> Usa el preset **`localhost`** que ya viene incluido en lugar de crear uno propio: ya está configurado para sesiones en la misma máquina.

<!-- MEDIA 02 -->
> 🎬 **`docs/media/02-solo-loop.gif`** — La idea entera en un plano: se ajusta un hueso en la ventana de trabajo y el cambio aparece en la ventana que reproduce en bucle, sin que nadie pulse stop.

<!-- <p align="center"><img src="docs/media/02-solo-loop.gif" alt="Una edición de pose apareciendo al instante dentro de un bucle de reproducción en marcha" width="900"></p> -->

**¿Sin segundo monitor?** Pon las dos ventanas lado a lado, o usa un segundo workspace. Lo importante es el bucle, no el hardware.

---

## 👥 Con otros — revisión en vivo, sin renders

El mismo addon, en otras máquinas. Un director, un rigger, un compañero de clase, un cliente: cualquiera puede ver la animación mientras se está haciendo, con la calidad completa del viewport, desde su propio Blender.

```
   HOST  ──►  CLIENTE 1  ·  CLIENTE 2  ·  CLIENTE N
   anima      cada uno en su máquina, cada uno con su cámara y su timeline
```

1. **Host** — igual que arriba: **Host** y luego **Init**. Comparte tu IP local (`192.168.x.x`) y el puerto `5555`.
2. **Cliente** — barra lateral ▸ **Multiuser** ▸ **`+`** ▸ escribe un nombre, la IP del Host y el puerto ▸ selecciónalo ▸ **Connect**.

Sin cuentas. Sin configurar el router. Sin mandar el `.blend` por Discord o Drive.

> ### ⚠️ Clientes: abrid un archivo vacío o desechable
> **En la versión actual, conectarse por red borra la escena local del Cliente.** Nunca te conectes con la única copia de un trabajo en curso. Está en camino un diálogo de conexión con *Combinar / Reemplazar / Nueva escena*.
> Esto **no** afecta a la configuración solo con `localhost` de arriba.

> Si tienes Blender en español, el botón aparece como **«Conectar»**. El resto de etiquetas del addon se quedan en inglés: Blender traduce automáticamente las que ya existen en su catálogo, y «Host» o «Hosting» no están en él.

<!-- MEDIA 03 -->
> 🎬 **`docs/media/03-live-review.gif`** — Dos máquinas lado a lado. El animador trabaja; el revisor orbita alrededor del personaje y mueve su propio timeline, mientras la animación sigue llegando.

<!-- <p align="center"><img src="docs/media/03-live-review.gif" alt="Un revisor en otra máquina orbitando y moviendo su timeline mientras el animador trabaja" width="900"></p> -->

---

## Cómo se siente

- 🎬 **El bucle no se detiene.** La reproducción del visor es completamente independiente. Comprobar tu trabajo no te cuesta nada.
- 🦴 **Los arrastres se ven como arrastres.** La pose viaja como canales de animación crudos, hasta **60 actualizaciones por segundo**. No es una presentación de diapositivas.
- 🎥 **Tu cámara, tu encuadre.** Orbita, encuadra y haz zoom con libertad. Nadie te mueve la vista.
- ⏱ **Tu timeline.** Ve a cualquier frame, repite cualquier rango. Mira el frame 12 en bucle mientras el animador trabaja en el 40.
- 🖱 **Pincha lo que quieras.** Selecciona la armadura, elige huesos, inspecciona curvas. El visor es una sesión de Blender real, no un feed de vídeo.
- 🔒 **Tu trabajo está a salvo.** Solo el Host envía datos. Un revisor puede mirarlo todo y no romper nada.
- 📦 **Nada que instalar.** Va todo incluido. Sin pip, sin dependencias, sin configuración.

<!-- MEDIA 04 -->
> 🎬 **`docs/media/04-pose-live.gif`** — Primer plano: un hombro rotado en el Host, siguiéndose en tiempo real en el visor, con el timeline corriendo en ambos.

<!-- <p align="center"><img src="docs/media/04-pose-live.gif" alt="Un arrastre de hueso reproducido en vivo en el visor" width="900"></p> -->

### Seguir a alguien a propósito

En **Online users**, elige a una persona y usa 📷 para igualar su vista o 🕐 para seguir su playhead. Los dos son voluntarios y reversibles: `Esc` o clic derecho te saca. Ninguno se activa solo.

### Overlay de presencia

`Overlays ▸ Multi-user` en la cabecera del viewport muestra las cámaras, el modo y la selección de los demás. Útil para saber quién está mirando qué.

---

## Instalación

1. Descarga el `.zip` desde [Releases](../../releases).
2. Blender ▸ `Editar ▸ Preferencias ▸ Obtener extensiones ▸ ▾ ▸ Instalar desde disco` ▸ elige el `.zip`.
3. Activa **True Level: Playblast**.
4. Enciende `Preferencias ▸ Sistema ▸ Permitir acceso a Internet`. El addon te lo recuerda en el primer arranque si está apagado.

El panel está en la barra lateral del Viewport 3D (`N`), en la pestaña **Multiuser**.

| | |
| --- | --- |
| **Blender** | 4.5 o superior · probado en 5.2.0 LTS y 5.2.2 |
| **Plataformas** | Windows x64 · macOS x64 y ARM · Linux x64 |
| **Sesiones** | Misma máquina, o misma red local |

---

## Opciones

**General Settings ▸ Replication**, reflejadas como tres iconos en el panel **Synchronize** durante una sesión.

<!-- CHECK DE PUBLICACIÓN · esta tabla describe la R1 según la especificación.
     Dos valores dependen de cambios aprobados que TODAVÍA no están en el código:
       · Synchronize active camera = Desactivado → necesita D-39 (el default sigue en True)
       · Apply delay = 0                         → necesita D-48 (el default sigue en 1)
     Si publicas antes de que aterricen, cambia esas dos filas a los defaults
     actuales. El aviso de borrado de escena por red SÍ es exacto para la versión
     actual; retíralo cuando se implementen D-40a / D-42. Ver RELEASE-CHECKLIST.md. -->

| Opción | Por defecto | Qué hace |
| --- | --- | --- |
| **Pose Live Sync** 🦴 | **Activado** | El canal de pose en vivo. El corazón del addon. |
| Synchronize active camera | Desactivado | Comparte cuál es la cámara activa. **No fuerza la vista de tu viewport.** |
| Synchronize render settings | Desactivado | Sincroniza ajustes de Eevee y Cycles. |
| Edit mode updates | Desactivado | Envía ediciones de malla en Modo Edición. Costoso en mallas pesadas. |
| Apply delay | `0` | Cada cuánto se aplican los datos que llegan. Déjalo en `0`. |

<!-- MEDIA 05 -->
> 📷 **`docs/media/05-options.png`** — Captura fija: las casillas de Replication y la fila de iconos de Synchronize.

<!-- <p align="center"><img src="docs/media/05-options.png" alt="Las opciones de replicación y la fila de iconos de synchronize" width="420"></p> -->

**Rango de frames:** el visor hereda el rango del Host al conectarse, y después es suyo para cambiarlo con Blender vanilla. Solo se reinicia si el Host cambia el suyo más adelante.

---

## Roadmap

<pre>
True Level Roadmap
│
├── True Level: Playblast ──┬── <code>Phantom Keyframe Update</code>
│                           └── <code>Datalink TWS Update</code>
</pre>

**`Phantom Keyframe Update`** — control total sobre las llaves temporales que el canal en vivo crea mientras se arrastra una pose. Un **Phantom Keyframe Mode** que puedes activar y desactivar, botones para conservarlas o borrarlas desde el Dope Sheet del Host, fantasmas del Host que sobreviven a guardar el `.blend`, y el auto-key como capacidad con soporte. En la 1.0 el objetivo es simplemente *que no haya fantasmas*; esta actualización los convierte en una herramienta.

**`Datalink TWS Update`** — sesiones **a través de internet**, sin cuentas, sin configurar el router, entrando con un código de sesión. El nombre es un guiño a los datalinks y al track-while-scan de los simuladores de combate aéreo: compartir la imagen, mantener a todos sincronizados, y que nadie tenga que dejar de volar.

---

## Conviene saber

Respuestas directas en lugar de letra pequeña:

- **Dos instancias son dos copias de la escena en memoria.** Con un rig pesado, cuenta con la RAM. Aun así, la configuración solo sale muchísimo más barata que renderizar un playblast.
- **Conectarse por red borra la escena del Cliente** en esta versión. La configuración solo con `localhost` no se ve afectada. El diálogo adecuado está en camino.
- **Los interruptores de visibilidad y restricción del Host todavía no se conservan en el visor.** En arreglo.
- **Se transmite una armadura a la vez.** La selección simultánea de varias armaduras está en curso.
- **El toggle `Live Sync` por datablock es heredado y no tiene soporte en la 1.0.** Se deja en su sitio para que nada cambie para quien ya lo usa, pero no se mantiene. No lo necesitas: los keyframes llegan por la ruta normal con él apagado.
- **Parpadeo breve** posible al confirmar un transform, keyearlo y deseleccionar en sucesión muy rápida. Conocido y aceptado para la 1.0.
- **Las físicas de huesos de terceros** se componen con la pose en vivo en lugar de sustituirla. El parpadeo en el hueso exacto que se arrastra cuando tiene físicas activas también ocurre sin este addon.
- **El auto-key no tiene soporte en la 1.0.**
- **Las sesiones por internet** no forman parte de la 1.0. Los apaños con VPN pueden funcionar, pero no tienen soporte.

---

<details>
<summary><b>📋 Lista de medios — qué grabar para los huecos de arriba</b></summary>

Deja los archivos en `docs/media/`. Cada hueco es una cita con una línea `<img>` comentada justo debajo: borra la cita y descomenta la línea. Elimina esta sección cuando esté todo rellenado.

| Hueco | Archivo | Qué grabar | Duración |
| --- | --- | --- | --- |
| 01 | `01-hero.gif` | Dos monitores: editando en uno, el bucle corriendo en el otro. **Abre con el caso solo.** | 8–12 s |
| 02 | `02-solo-loop.gif` | Un hueso ajustado en la ventana de trabajo, el cambio cayendo en el bucle en marcha. Nadie pulsa stop. | 5–8 s |
| 03 | `03-live-review.gif` | Dos máquinas: el animador trabajando, el revisor orbitando y moviendo su timeline. | 6–10 s |
| 04 | `04-pose-live.gif` | Primer plano de un hueso arrastrado en el Host, siguiéndose en vivo en el visor. | 4–6 s |
| 05 | `05-options.png` | Fija: casillas de Replication + fila de iconos de Synchronize. | — |

Opcional: `00-banner.png`, un banner ancho de título encima de las badges.

Mantén los GIFs por debajo de ~5 MB, 900 px de ancho, recortados al viewport y con el bucle cerrando limpio. Si uno pesa demasiado, un `.mp4` subido a GitHub se reproduce con el reproductor nativo y ocupa mucho menos: mismo hueco.

</details>

---

## Créditos y licencia

**True Level: Playblast** lo mantiene **Soilent** ([@Devangel-gonzalez](https://github.com/Devangel-gonzalez)).

Construido sobre **[Multi-User](https://gitlab.com/slumber/multi-user)** para Blender, de **Swann Martinez (Slumber)**, Copyright © 2019–2026 ([ficha de la extensión](https://extensions.blender.org/add-ons/multi-user/) · [documentación](https://slumber.gitlab.io/multi-user/index.html)). La capa de replicación, el modelo de sesión y el overlay de presencia vienen de ese trabajo, y este proyecto no existiría sin él. Gracias.

**GPL-3.0-or-later** — mira [LICENSE](LICENSE) para el texto completo y ambos avisos de copyright.

```
Copyright (C) 2026 Soilent (github.com/Devangel-gonzalez)
Based on "Multi-User" for Blender — Copyright (C) 2019-2026 Swann Martinez (Slumber)
```

## Errores y sugerencias

Reportes de fallos e ideas bienvenidos en [Issues](../../issues). Incluye tu versión de Blender, si eras Host o Visor, y qué hiciste justo antes de que pasara. Una grabación de los dos viewports vale más que mil líneas de log.
