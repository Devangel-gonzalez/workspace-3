# Guion de repositorios — ejecución mecánica

**Qué hace este guion.** Deja dos repositorios separados de verdad: el de ingeniería privado y sin nombre real, y el oficial público bajo «Soilent». Está escrito para ejecutarse una vez, en orden. Los pasos 1 y 2 son destructivos: no los saltes ni los reordenes.

**Estado de partida verificado (20 nov).** `SoilentDot`: 0 repos públicos, perfil limpio. `Devangel-gonzalez/blender-sync`: **todavía público**, 44 commits con el nombre real y el correo institucional.

---

## Paso 0 · Respaldo antes de tocar nada

1. En GitHub, con la sesión de `Devangel-gonzalez` iniciada: **Code → Download ZIP** de `blender-sync`. Guárdalo fuera del repo.
2. Comprueba que el ZIP contiene `docs/`, `docs/logs/` y `docs/legacy/` completos.
3. El workspace del asistente ya tiene el clon en `f00d655` y los documentos de `6faa4c7`, pero **el ZIP es tu respaldo, no el workspace**.

Sin este paso, el paso 1 es irreversible.

## Paso 1 · Recrear el repo de ingeniería, privado y sin nombre real

En la web de GitHub, cuenta `Devangel-gonzalez`:

1. `blender-sync` → **Settings → General → Danger Zone → Delete this repository**.
2. **New repository** con el mismo nombre `blender-sync`, **Private**, sin README, sin `.gitignore`, sin licencia. Vacío.
3. Settings → Emails de esa cuenta: activar **Keep my email addresses private** y **Block command line pushes that expose my email**.

En local, con Git Bash o PowerShell, en una **carpeta nueva** (nunca sobre la carpeta del clon viejo):

```
mkdir blender-sync-nuevo
cd blender-sync-nuevo
git init
git config user.name  "Devangel-gonzalez"
git config user.email "178333817+Devangel-gonzalez@users.noreply.github.com"
```

4. Copia dentro el contenido del ZIP **sin la carpeta `.git`**. Ese es el punto entero: la historia vieja no debe entrar.
5. Comprueba la identidad antes de confirmar:

```
git config user.name
git config user.email
```

6. Primer commit y subida:

```
git add -A
git commit -m "Repositorio de ingenieria: SRS, TDD y registros"
git branch -M main
git remote add origin https://github.com/Devangel-gonzalez/blender-sync.git
git push -u origin main
```

**Por qué esta identidad y no «Soilent».** Si aquí se usara el noreply de `SoilentDot`, GitHub atribuiría estos commits a la cuenta pública y volvería a unir las dos cuentas. Cada repo lleva la identidad de su propia cuenta.

## Paso 2 · Crear el repo oficial, público, con historia nueva

En la web, cuenta `SoilentDot`:

1. **New repository** → nombre sugerido `true-level-playblast` (coincide con `id = "true_level_playblast"` del manifest), **Public**, vacío.
2. Settings → Emails: activar **Keep my email addresses private** y **Block command line pushes that expose my email**.
3. Settings → Profile: sin nombre real, sin universidad, sin enlace a la otra cuenta.

En local, **otra carpeta nueva**:

```
mkdir true-level-playblast
cd true-level-playblast
git init
git config user.name  "Soilent"
git config user.email "116817915+SoilentDot@users.noreply.github.com"
```

4. Copia **el árbol de código tal como está**, y nada más:

| Entra | No entra |
| --- | --- |
| Los `.py` de la raíz (`__init__`, `live_sync`, `handlers`, `operators`, `preferences`, `presence`, `timers`, `ui`, `utils`, `environment`, `shared_data`) | `docs/` completo |
| `bl_types/` (30 `.py`) | cualquier `.txt` de reportes |
| `icons/` — el `.py` **y los 7 PNG**, que se cargan en runtime | registros de decisiones, checklists internos |
| `replication/`, `deepdiff/`, `orderly_set/`, `tests/` — las copias vendorizadas, **sin podar** | la carpeta `.git` del repo viejo |
| `wheels/` — los 3 `.whl` | |
| `LICENSE`, `README.md`, `README.es.md` y `blender_manifest.toml` de `para-repo/` | |
| `.gitignore` | |
| `docs/media/` solo cuando existan los GIFs/PNG | |

**No podes las carpetas vendorizadas aunque estén excluidas del build.** El manifest ya se encarga de que no viajen en el `.zip`; quitarlas del repo sería un cambio de empaquetado que nadie ha medido. Se copian igual que están.

5. Aplica **A-1**: `"docs/"` en `paths_exclude_pattern`. El manifest de `para-repo/` ya lo lleva.
6. Antes de confirmar, comprueba que no queda rastro:

```
git config user.email
grep -ri "devangel\|a222213581\|unison\|israel12" . --exclude-dir=.git
```

La segunda orden no debe devolver nada.

7. Primer commit y subida:

```
git add -A
git commit -m "True Level: Playblast 1.0.0"
git branch -M main
git remote add origin https://github.com/SoilentDot/true-level-playblast.git
git push -u origin main
```

**Nunca** `git clone` del repo de ingeniería para hacer esto, y **nunca** fork: heredaría los objetos y GitHub escribiría «forked from».

## Paso 3 · Verificación

Comprobaciones anónimas. El asistente puede ejecutarlas en cuanto termines:

| Comprobación | Resultado esperado |
| --- | --- |
| `GET /repos/Devangel-gonzalez/blender-sync` | `404` (privado) |
| `GET /repos/SoilentDot/true-level-playblast` | `200`, `visibility: public` |
| `GET /repos/SoilentDot/true-level-playblast/commits` | `commit.author.name == "Soilent"`, email acabado en `@users.noreply.github.com`, `author.login == "SoilentDot"` |
| `GET /users/SoilentDot` | `name: Soilent`, sin `email` ni `blog` |
| Buscar `devangel`, `unison`, `israel12` en el repo oficial | 0 coincidencias |

Si el paso de los commits devuelve el correo institucional o el Gmail, **el commit ya es público con el nombre real**: hay que borrar el repo oficial y repetirlo, no reescribir encima.

## Paso 4 · Volver al trabajo

Adjunta al chat un ZIP del repo de ingeniería nuevo cuando edites documentos que el asistente no tenga. El código del repo oficial es público, así que ese se lee sin fricción.

---

## Nota sobre lo ya borrado

Los 7 repos de `SoilentDot` se borraron, no se privatizaron. Si querías conservar alguno, el soporte de GitHub a veces restaura repos eliminados, pero no es garantizado. Para el objetivo de identidad, borrar y privatizar sirven igual.

**Lo que no se puede deshacer:** lo que estuvo público estuvo público. El nombre real, el correo institucional y el Gmail deben considerarse conocidos. La separación a partir de ahora es real; el pasado no se recupera.

---

_Guion de procedimiento. Las decisiones de diseño del addon viven en el SRS y el TDD; el rationale de este flujo, en `FLUJO-REPO-PRIVADO.md`._
