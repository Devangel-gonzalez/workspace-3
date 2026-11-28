# Media assets

Drop the README images and GIFs here, using these exact filenames. Each slot in
[`README.md`](../../README.md) and [`README.es.md`](../../README.es.md) is a blockquote
with a commented `<img>` line right below it — delete the blockquote, uncomment the line.

**Lead with the solo case.** The biggest audience is a single animator with a second
window, not a studio. The hero and the first GIF should show that, not a team.

| File | Slot | Capture | Length |
| --- | --- | --- | --- |
| `00-banner.png` | optional title banner | Wide title card above the badges | — |
| `01-hero.gif` | hero, under the title | Two monitors: editing on one, the loop running on the other | 8–12 s |
| `02-solo-loop.gif` | Solo section | A bone adjusted in the working window, the change landing in the running loop. **Nobody presses stop.** | 5–8 s |
| `03-live-review.gif` | With others section | Two machines: animator working, reviewer orbiting and scrubbing independently | 6–10 s |
| `04-pose-live.gif` | What it feels like | Close-up of one bone dragged on the Host, following live on the viewer | 4–6 s |
| `05-options.png` | Options | Still: Replication toggles + the Synchronize icon row | — |

## Guidelines

- **Under ~5 MB per GIF.** GitHub serves them as-is; a heavy hero GIF makes the whole page feel slow.
- **900 px wide** is plenty. Crop to the viewport so the rig is legible.
- **Loop cleanly.** Start and end on a similar pose so the loop does not jump.
- **The money shot is 02.** One continuous take, no cuts: hand adjusts a bone, the looping window updates mid-play. That single GIF sells the add-on better than any paragraph.
- **Too heavy?** Upload an `.mp4` instead. GitHub renders it as a native player and it is far smaller. Same slot, same filename with `.mp4`, adjust the tag.
- **Do not show private work.** Use a rig you are happy to publish.

## ⚠️ One manifest change needed — before the release

The extension build currently excludes `*.md`, `*.MD` and `*.txt`, but **not `docs/`**.
Anything you put in this folder would be packaged inside the distributed extension `.zip`.

Add `"docs/"` to `paths_exclude_pattern` in `blender_manifest.toml`:

```toml
[build]
paths_exclude_pattern = [
  "__pycache__/",
  ".*",
  "*.zip",
  "cache/",
  "venv/",
  "tests/",
  "docs/",          # ← add this line
  "replication/",
  "deepdiff/",
  "orderly_set/",
  "*.md",
  "*.MD",
  "*.txt",
]
```

Tracked as **A-1** in [`RELEASE-CHECKLIST.md`](../../RELEASE-CHECKLIST.md).

---

# Recursos gráficos

Deja aquí las imágenes y GIFs del README con estos nombres exactos. Cada hueco de
[`README.md`](../../README.md) y [`README.es.md`](../../README.es.md) es una cita con una
línea `<img>` comentada justo debajo: borra la cita y descomenta la línea.

**Abre con el caso solo.** El público mayoritario es un animador con una segunda
ventana, no un estudio. El hero y el primer GIF tienen que mostrar eso, no un equipo.

| Archivo | Hueco | Qué grabar | Duración |
| --- | --- | --- | --- |
| `00-banner.png` | banner de título, opcional | Tarjeta ancha encima de las badges | — |
| `01-hero.gif` | principal, bajo el título | Dos monitores: editando en uno, el bucle corriendo en el otro | 8–12 s |
| `02-solo-loop.gif` | sección Solo | Un hueso ajustado en la ventana de trabajo, el cambio cayendo en el bucle en marcha. **Nadie pulsa stop.** | 5–8 s |
| `03-live-review.gif` | sección Con otros | Dos máquinas: el animador trabajando, el revisor orbitando y moviendo su timeline | 6–10 s |
| `04-pose-live.gif` | Cómo se siente | Primer plano de un hueso arrastrado en el Host, siguiéndose en vivo en el visor | 4–6 s |
| `05-options.png` | Opciones | Fija: casillas de Replication + fila de iconos de Synchronize | — |

## Recomendaciones

- **Menos de ~5 MB por GIF.** GitHub los sirve tal cual; un GIF principal pesado hace que toda la página vaya lenta.
- **900 px de ancho** es de sobra. Recorta al viewport para que la armadura se vea bien.
- **Que el bucle cierre limpio.** Empieza y acaba en una pose parecida para que no salte.
- **El plano que vende es el 02.** Una toma continua, sin cortes: la mano ajusta un hueso y la ventana en bucle se actualiza a mitad de reproducción. Ese GIF vende el addon mejor que cualquier párrafo.
- **¿Pesa demasiado?** Sube un `.mp4`. GitHub lo reproduce con el reproductor nativo y ocupa muchísimo menos. Mismo hueco, mismo nombre con `.mp4`, ajustando la etiqueta.
- **No muestres trabajo privado.** Usa un rig que quieras publicar.

## ⚠️ Hace falta un cambio en el manifiesto — antes de la release

La build de la extensión excluye `*.md`, `*.MD` y `*.txt`, pero **no `docs/`**.
Cualquier archivo de esta carpeta acabaría empaquetado dentro del `.zip` que distribuyes.

Añade `"docs/"` a `paths_exclude_pattern` en `blender_manifest.toml`, como en el ejemplo de arriba.

Registrado como **A-1** en [`RELEASE-CHECKLIST.md`](../../RELEASE-CHECKLIST.md).
