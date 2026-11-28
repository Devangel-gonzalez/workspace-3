# Release checklist — True Level: Playblast 1.0.0

**Estado: la release NO está declarada.** El mantenedor avisará explícitamente cuándo está listo y solo queden detalles mínimos por repasar. Hasta entonces este archivo es un recordatorio, no una orden de ejecución.

**Estrategia de repositorios (decidida por el mantenedor tras el commit `6faa4c7`).** `Devangel-gonzalez/blender-sync` es el **repositorio de ingeniería, confidencial**: contiene el SRS, el TDD, los registros de decisiones y los volcados de escena de la rig de cliente. **El SRS y el TDD no deben ser públicos nunca.** La release se publicará en un **repositorio oficial nuevo**, sin `docs/`. Ver sección D.

---

## U · Visibilidad y confidencialidad — APLAZADO, Y AHORA OPCIONAL

**Decisión del mantenedor (20 nov).** Todo el trabajo de repositorios e identidad se hace **el día de la release**, no ahora. No ha tocado el código desde que empezó el TDD (corroborado: 73/73 `.py` idénticos al clon `f00d655`). Los procedimientos quedan escritos y listos para ejecutar: **`FLUJO-REPO-PRIVADO.md`** (rationale y auditorías) y **`GUION-REPOS.md`** (pasos copy-paste).

**Actualización (20 nov, posterior).** El mantenedor declaró que **le da igual que el repositorio de ingeniería sea público**: nada de lo que diga en público como owner de True Level: Playblast apuntará a él, solo al oficial, y que alguien lo encuentre por su cuenta no es grave. Los puntos U-1 y U-2 pasan de ser pasos obligatorios a **opcionales, a su criterio**. U-3 y U-4 se conservan como registro de lo que ya es público hoy, no como acción pendiente. U-5 sigue hecho. **Lo que no cambia**: el repo oficial no enlaza al de ingeniería, y el `LICENSE`/README de `para-repo/` no se suben al de ingeniería.

**Nota honesta sobre el aplazamiento.** Estas acciones no dependen de R1: son independientes del estado del addon. Mientras se aplacen, el nombre real y el correo institucional siguen públicos en los 44 commits de `blender-sync`. El riesgo práctico es bajo —0 forks, 0 watchers, 0 estrellas y nadie sabe que el proyecto existe—, así que aplazar es una decisión de prioridad razonable, no un bloqueo técnico.

**Aviso sobre `para-repo/`.** Ese contenido está preparado para el **repo oficial**: el `LICENSE` y los dos README ya apuntan a `github.com/SoilentDot`. **No subirlos al repo de ingeniería mientras siga público**: crearía el enlace ingeniería → cuenta pública, justo lo que se quiere evitar. Hasta la release, lo único que faltaba ahí era `README.es.md` (enlace «Español» roto en la línea 3); puede esperar, o resolverse quitando la línea del selector de idioma.

| # | Punto | Evidencia | Estado |
| --- | --- | --- | --- |
| U-1 | **Poner `blender-sync` en privado** (o borrar y recrear con historia nueva, ver `GUION-REPOS.md` paso 1) | Hoy la API anónima devuelve `private: false` y sirve el árbol y los archivos sin token. Al ponerlo privado debe pasar a `404`. | aplazado a la release |
| U-2 | **Lo ya publicado no se retira** | Ponerlo en privado corta el acceso futuro, no es retroactivo. `forks: 0`, `watchers: 0`, `stars: 0` es tranquilizador, pero un clon o un rastreador no deja señal. | informativo |
| U-3 | **Los logs identifican al cliente** (recomendación abierta) | `LA0206 - Buttfuck - 5.2.0.blend`, `C:\Users\israe\Documents\Blender\Proyectos\L\5.2.2\`, usuarios de Windows `israe` (117 menciones) y `alesp` (22), texturas `Base_Lillia`, `E:\DAZ`. Es más sensible que el SRS. Si hay NDA, conviene que los logs crudos vivan fuera de cualquier servidor ajeno, incluso privado. | ⚠️ sin decidir |
| U-4 | **Nombre real en la historia de ingeniería** | 44 commits: 41 como `Angel Gonzalez`, 3 con el nombre completo y los dos apellidos, todos con `a222213581@unison.mx`. Se resuelve en el paso 1 del guion. | aplazado a la release |
| U-5 | **Lado público ya limpio** | Los 7 repos de `SoilentDot` borrados y verificados: `404`, `public_repos: 0`, eventos `0`, perfil sin datos personales. | ✅ hecho |

## A · Antes de la release

Cosas que hay que hacer **durante el desarrollo**, no el día de publicar.

| # | Punto | Por qué | Referencia |
| --- | --- | --- | --- |
| A-1 | **Añadir `"docs/"` a `paths_exclude_pattern` en `blender_manifest.toml`** | Medido contra el árbol real: la build excluye `*.md`, `*.MD` y `*.txt`, **pero no `.json`**. Se colarían **9 archivos, 1,47 MB**: `testsP1/fidelidad_P1…P5*.json` (5 × ~245 KB) y `testsShape/malla_Lilia*.json` (4 × ~80 KB). Volcados de escena de la rig de cliente dentro del `.zip`. | Parche listo en `para-repo/blender_manifest.toml` |
| A-2 | Implementar **DD-39**: `sync_active_camera` pasa a `False` | El README documenta el valor de R1. El código aún trae `True`. Hay que cambiar **el `default` declarado y el getter**. | TDD DD-39 |
| A-3 | Implementar **D-48**: `depsgraph_update_rate` pasa a `0` | El README documenta `Apply delay = 0`. El código aún trae `1`, que aplica los datos entrantes una vez por segundo. | TDD §17.L.5 |
| A-4 | Implementar **D-40a / D-50**: diálogo de conexión y retirada de la purga | Mientras no estén, conectarse por LAN borra la escena del Cliente. El README lleva un aviso destacado por eso. | TDD §17.K.9 DD-38, §9.5 |
| A-5 | Rellenar los cinco huecos de medios del README | Están marcados como citas con la línea `<img>` comentada debajo. `docs/media/` solo irá al repo público. | `docs/media/README.md` |
| A-6 | **Subir `README.es.md`** | El enlace «Español» de la línea 3 del README apunta a un archivo que no está en el repo. Único enlace markdown roto de todo el repositorio. | Copia lista en `para-repo/README.es.md` |
| A-7 | **`DIARIO-DESARROLLO.md` no se sube al repositorio oficial** | Decisión del mantenedor (20 nov): el diario vive en el repo de ingeniería, público por su elección. Acumula rutas del equipo y nombres de `.blend`. `docs/` está excluido del `.zip` pero **no del repositorio git** | `DIARIO-DESARROLLO.md` §0.3 |
| A-8 | ~~Hacer privado el repo de ingeniería antes de subir el diario~~ **RETIRADA** | El mantenedor aceptó explícitamente (20 nov) que el repo de ingeniería sea público: nada de lo que declare como owner apuntará a él, solo al oficial. El diario puede subirse ya. La privacidad pasa a ser opcional, no un prerequisito | `DIARIO-DESARROLLO.md` §0.3 |

## B · El día de la release

| # | Punto | Por qué | Estado |
| --- | --- | --- | --- |
| B-1 | **Limpiar la raíz del repositorio** | La build los excluye, pero en GitHub se ven. | ✅ hecho en `6faa4c7`: raíz de 15 archivos legítimos; legados a `docs/legacy/`, reportes a `docs/logs/`; `README2.MD` y `test.MD` borrados |
| B-2 | **Borrar `README.MD` antes de añadir `README.md`** | En Windows y macOS el sistema de archivos no distingue mayúsculas: son el mismo nombre. DEC-17a. | ✅ hecho: solo existe `README.md` |
| B-3 | **Retirar el aviso de borrado de escena del README** | Solo es válido mientras A-4 no esté implementado. Hay un comentario HTML junto a la tabla de opciones que lo recuerda. | pendiente |
| B-4 | **Comprobar la tabla de opciones del README contra el código** | Debe coincidir con los defaults reales tras A-2 y A-3. | pendiente |
| B-5 | **Emitir el manual de usuario real** | D-45: el README es la portada del repositorio, no el manual. | pendiente |
| B-6 | Verificar identidad y licencia en el paquete construido | `id=true_level_playblast`, `name=True Level: Playblast`, `version=1.0.0`, GPL-3.0-or-later con ambos avisos de copyright. | pendiente |

## C · Verificaciones técnicas pendientes

No son decisiones; son comprobaciones contra Blender. Lista completa en TDD §15.4.

`VP-01` … `VP-12` · incluyendo `VP-10` (coste de publicar un `Object` durante el stream, que decide **H-04**) y `VP-12` (que el Cliente aplique en el mismo tick con `Apply delay = 0`).

**H-04 no se toca hasta tener la medición de VP-10.**

## D · Repositorio oficial de la release

Plan del mantenedor: repo de ingeniería privado + repo oficial público sin `docs/`. Es correcto, con cuatro condiciones.

| # | Punto | Por qué |
| --- | --- | --- |
| D-a | **El repo público nace con historia nueva** (`git init` + un commit), no como fork ni como copia con `git rm -r docs/` | Borrar `docs/` en un commit **no lo saca de la historia**: cualquiera lo recupera con `git log -- docs/`. Un fork tampoco sirve: hereda el objeto. La confidencialidad se consigue no copiando nunca esos objetos. |
| D-b | **Contenido del repo público**: los 15 archivos de la raíz actual + `bl_types/`, `replication`-relacionado, `wheels/`, `LICENSE`, `README.md`, `README.es.md`, `blender_manifest.toml` y `docs/media/` (solo los GIFs/PNG) | Es lo mínimo que hace instalable y comprensible el addon. Nada de `docs/` excepto los medios del README. |
| D-c | **`LICENSE` íntegro, con los dos copyrights** | GPL-3.0-or-later + `Copyright (C) 2026 Soilent` + `Based on "Multi-User" — Copyright (C) 2019-2026 Swann Martinez (Slumber)`. No es opcional: es la condición de la licencia del trabajo derivado. |
| D-d | **Identidad de los commits del repo público** | En `blender-sync` cada commit expone `Angel Gonzalez <a222213581@unison.mx>`. Si el mantenedor público es «Soilent», configurar `user.name` / `user.email` (o el noreply de GitHub) **antes** del primer commit del repo oficial. |
| D-e | **README del repo público sin citas internas** | Las citas a `SRS.md`, `TDD-PLAYBLAST-001.md` y al checklist interno no deben viajar. El aviso de escena y el comentario HTML de B-3 se resuelven antes. |
| D-f | **A-1 se aplica igualmente en el repo público** | Aunque no tenga `docs/`, el exclude es el cinturón de seguridad: evita que un `docs/` futuro vuelva a colarse en el `.zip`. |

**Saneado de logs, si algún día se comparten.** Nunca sobre los originales: son la evidencia de la auditoría. Copias saneadas con `C:\Users\<usuario>\...` → `<RUTA_RIG>` y `LA0206 - Buttfuck` → `RIG-A`. Pendiente de encargo.

---

_Actualizado tras el commit `ed44b6b` («SRS v2.1», 20 nov 2026 según los sellos de GitHub). Verificación de integridad: 73/73 archivos Python idénticos al clon `f00d655`; `docs/SRS.md` con contenido idéntico al entregado; `docs/TDD-PLAYBLAST-001.md` ídem salvo un `_` escapado por el formateador; `README.md` ídem salvo un `>` de blockquote._
