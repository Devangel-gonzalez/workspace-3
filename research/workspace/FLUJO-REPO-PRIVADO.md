# Flujo de repositorio privado y acceso del asistente

**Para qué existe este documento.** El mantenedor quiere que, al salir la release, el repositorio de ingeniería (SRS, TDD, decisiones, logs) sea realmente privado **y que el asistente pueda seguir leyéndolo**. Este documento describe qué significa «privado» en GitHub, cómo accede hoy el asistente, y las tres formas de mantener ese acceso.

---

## 1 · Qué garantiza GitHub y qué no

| Afirmación | Realidad |
| --- | --- |
| «Un repo privado es secreto» | Es **no listado y no legible sin permiso explícito**. No está cifrado para el proveedor: los sistemas de GitHub y su personal de soporte pueden acceder. |
| «Ponerlo privado borra lo publicado» | **No es retroactivo.** Corta el acceso futuro. Lo que alguien haya clonado antes, lo tiene. |
| «Si borro `docs/` ya no está» | Sigue en la historia. `git log -- docs/` lo recupera. Solo desaparece no copiando nunca esos objetos. |
| «Privado cuesta dinero» | No. Repositorios privados ilimitados en el plan Free. |
| «Si vuelvo a público, solo se ve lo último» | Se ve **todo**, historia incluida. |

**Consecuencia práctica.** Lo que no debe existir en ningún servidor ajeno —rutas del cliente, nombres de usuario de Windows, el nombre del `.blend`— no debería estar en el repo *ni siquiera privado*. Los logs crudos de la rig de cliente son el candidato a vivir fuera (disco local o archivo comprimido aparte). Ver `RELEASE-CHECKLIST.md` U-3.

## 2 · Cómo accede hoy el asistente

Verificado en el entorno de trabajo:

- Lee GitHub **de forma anónima**: API REST, `raw.githubusercontent.com` y `git ls-remote` por HTTPS. Sin token, sin login, sin credenciales guardadas.
- **No puede** iniciar sesión, hacer OAuth, ni usar la sesión del navegador del mantenedor.
- Un repositorio privado le devuelve **`404 Not Found`**, exactamente igual que uno inexistente: GitHub no distingue ambos casos a propósito.

Herramientas disponibles en el entorno: `git 2.39.5`, `tar`, `python3` con `zipfile`/`tarfile`. **No** hay `ssh`, `gh`, `curl` ni `wget`. Por tanto: transporte **HTTPS**, nunca SSH; nada de deploy keys por SSH.

## 3 · Tres mecanismos de acceso

### A · Exportación manual — recomendado

1. En GitHub, con la sesión iniciada: **Code → Download ZIP** (o `git archive --format=zip HEAD -o repo.zip` en local).
2. El mantenedor adjunta el `.zip` al chat.
3. El asistente lo descomprime en el workspace con `python3 -m zipfile -e` y trabaja sobre el árbol completo.

**Coste:** una subida por sincronización. **Riesgo de credenciales: cero.** El asistente nunca ve un secreto.
**Validez:** el workspace persiste entre mensajes, así que un solo export sirve para muchas tareas.

### B · Token de acceso personal de grano fino — solo si hace falta sincronía frecuente

Configuración mínima aceptable:

- **Fine-grained token**, no classic.
- **Repository access:** un único repositorio, el de ingeniería.
- **Permissions:** `Contents: Read-only` y nada más. Sin `Administration`, sin `Workflows`, sin escritura.
- **Expiration:** 7 días como máximo. Revocar en cuanto termine la tanda de trabajo.

Mecánica: `git clone https://<TOKEN>@github.com/owner/repo` (HTTPS verificado funcionando en el entorno).

**Riesgo real, sin adornos:** el token queda escrito en la conversación. El entorno excluye `.git/config` y `.git-credentials` de las instantáneas del workspace, así que no persisten ahí, pero **el mensaje del chat sí queda**. El asistente no lo escribirá en ningún archivo del workspace. Un token de solo lectura sobre un repo limita el daño a «leer ese repo», no a la cuenta.

### C · Dividir por confidencialidad, no por fecha — recomendado como estructura

El código es GPL y **va a ser público en la release de todos modos**. Lo confidencial son los documentos y los logs. Separar por esa línea, en lugar de por «antes/después de la release», deja el grueso del trabajo accesible sin credenciales:

| Repositorio | Contenido | Visibilidad | Acceso del asistente |
| --- | --- | --- | --- |
| Oficial de la release | código, `LICENSE`, `README.md` + `README.es.md`, `blender_manifest.toml`, `wheels/`, `docs/media/` | público | directo, anónimo, sin fricción |
| Ingeniería | `docs/` completo, logs, registros de decisiones, checklist interno | **privado** | exportación (mecanismo A) |

**Recomendación combinada: C como estructura + A como mecanismo.** Así lo sensible nunca depende de un token, y lo que el asistente necesita leer a diario (el código) sigue siendo legible sin autenticación.

## 4 · Verificación de que un repo es realmente privado

Tres comprobaciones anónimas. Las tres deben fallar:

```
GET https://api.github.com/repos/<owner>/<repo>            → 404
GET https://raw.githubusercontent.com/<owner>/<repo>/main/README.md → 404
git ls-remote https://github.com/<owner>/<repo>            → error de autenticación
```

Si cualquiera devuelve contenido, **no está privado**. El asistente puede ejecutar las tres en cuanto el mantenedor cambie la visibilidad.

Comprobación equivalente sin herramientas: abrir la URL del repo en una **ventana de incógnito**. Debe dar 404.

## 5 · Continuidad: no se pierde nada al ponerlo privado

El workspace ya contiene:

- El clon completo del código en `f00d655` (73 archivos Python, verificados idénticos al HEAD actual `6faa4c7`).
- Los documentos tal como están en el repo, con el formateo del mantenedor, en `repo-remoto-6faa4c7/`.
- Las copias listas para subir en `para-repo/`.

Poner el repo en privado **no interrumpe el trabajo en curso**. Solo hace falta una exportación cuando el mantenedor cambie archivos que el asistente no tenga.

## 6 · Orden sugerido para el día de la release

1. Crear el repo oficial **con historia nueva** (`git init`, un commit). Nunca fork, nunca `git rm -r docs/` sobre una copia. Ver `RELEASE-CHECKLIST.md` D-a.
2. Configurar `user.name` / `user.email` del repo oficial antes del primer commit (identidad pública «Soilent»). Ver D-d.
3. Copiar solo el contenido permitido (D-b), con `LICENSE` íntegro y los dos copyrights (D-c).
4. Aplicar A-1 (`"docs/"` en `paths_exclude_pattern`) también ahí (D-f).
5. Poner `blender-sync` en privado.
6. Ejecutar las tres comprobaciones de §4.
7. Exportar un ZIP de ingeniería al workspace para seguir trabajando.

## 7 · Variante propuesta por el mantenedor: release desde otra cuenta oficial

**La idea.** Publicar la release desde una cuenta «oficial» distinta y dejar el repo original tal cual, público, para que el asistente conserve el acceso.

**Qué resuelve y qué no.** Son dos ejes independientes:

| Eje | ¿Lo resuelve la segunda cuenta? |
| --- | --- |
| Identidad pública del producto (que la portada sea el addon, no su cuenta personal) | **Sí.** Y es buena práctica: es donde van los issues, las releases y los enlaces de la extensión |
| Acceso del asistente sin credenciales | **Sí**, si el original sigue público |
| Que el SRS y el TDD no sean públicos | **No.** El repo original sigue público con `docs/` dentro. Contradice el requisito declarado por el mantenedor |
| Que no se sepa quién está detrás | **No**, si no se limpian los enlaces de identidad (§7.1) |

### 7.1 Vectores que unen las dos cuentas (auditados, con archivo y línea)

| # | Vector | Dónde está hoy |
| --- | --- | --- |
| 1 | Créditos del README en inglés | `README.md:241` — «maintained by **Soilent** ([@Devangel-gonzalez](https://github.com/Devangel-gonzalez))» |
| 2 | Aviso de copyright del README en inglés | `README.md:248` — `Copyright (C) 2026 Soilent (github.com/Devangel-gonzalez)` |
| 3 | Créditos y copyright del README en español | `README.es.md:237` y `:244` — idénticos |
| 4 | **`LICENSE`, línea 2** | `Copyright (C) 2026 Soilent (github.com/Devangel-gonzalez)` — el repo oficial señalaría al personal desde su propia licencia |
| 5 | Autoría de los commits | `Angel Gonzalez <a222213581@unison.mx>` en todos los commits; si se repite en el repo oficial, une las cuentas de forma definitiva |
| 6 | Historia compartida | Si se copia la historia, los **SHA de commit son idénticos** en ambos repos: prueba inequívoca de mismo origen. Fork también lo delata («forked from») |

El `blender_manifest.toml` no tiene clave `website`, así que por ahí no hay fuga. Si se añade, debe apuntar al repo oficial.

**Nota sobre `LICENSE`:** el titular del copyright puede seguir siendo «Soilent»; lo que se cambia es la URL de contacto. **El aviso de Swann Martinez (Slumber) no se toca**: es obligación de la licencia del trabajo derivado.

### 7.2 Combinación recomendada

Cuenta oficial **sí**, y además el original en privado. La razón por la que el coste es mucho menor de lo que parece:

> **Los documentos fluyen del workspace al repo, no al revés.** El asistente escribe el SRS y el TDD aquí y el mantenedor los sube. Las copias canónicas ya están en el workspace. Perder la lectura anónima de `docs/` apenas cuesta nada; lo que el asistente necesita releer constantemente es **el código**, y el código será público en la cuenta oficial.

| Repositorio | Contenido | Visibilidad | Acceso del asistente |
| --- | --- | --- | --- |
| Cuenta oficial | código, `LICENSE`, READMEs, manifest, `wheels/`, `docs/media/` | público | anónimo, directo, permanente |
| Original (ingeniería) | `docs/`, logs, decisiones, checklist | privado | workspace (canónico) + ZIP solo si el mantenedor los edita |

### 7.3 Si se quiere conservar el original público

Entonces hay que aceptar una de estas dos:

- **Aceptar que el SRS y el TDD sean públicos.** Es coherente, pero es lo contrario de lo declarado.
- **Purgar `docs/` del original con historia nueva:** borrar y recrear el repo con el mismo nombre, un solo commit, solo código. No hay forks ni estrellas que perder. `git rm -r docs/` **no sirve**: deja los objetos en la historia. Los documentos se mudan a un repo privado aparte.

## 8 · Identidad pública de R1: «Soilent», sin rastro de la cuenta de ingeniería

**Decisión del mantenedor.** `a222213581@unison.mx` es su cuenta institucional universitaria y **no quiere que su nombre real se haga público**. La release se publica desde la cuenta principal bajo la identidad **Soilent**, y **R1 no debe contener nada que apunte a la cuenta de GitHub de ingeniería**.

### 8.1 Auditoría del conjunto que viaja a la release

Barrido de `devangel`, `a222213581`, `unison` y `angel gonzalez` (sin distinguir mayúsculas) sobre todos los `.py`, el `.toml`, el `LICENSE` y los dos README:

| Superficie | Resultado |
| --- | --- |
| **Código (73 `.py`) y `blender_manifest.toml`** | **Limpio de origen.** No hay `bl_info` (es extensión, solo manifest), ni `author`, ni `doc_url`, ni `tracker_url`. `maintainer = "Soilent"` ya es seudónimo. Las únicas URLs de GitHub en el código son de terceros (`gist.github.com/greenstick`, `github.com/luxigner`) |
| `LICENSE:2` | Tenía `Copyright (C) 2026 Soilent (github.com/Devangel-gonzalez)` → **corregido** a `Copyright (C) 2026 Soilent` |
| `README.md:241` y `:248` | Créditos con enlace a la cuenta personal y copyright con URL → **corregidos** |
| `README.es.md:237` y `:244` | Idénticos → **corregidos** |
| Atribución upstream | `LICENSE:5` `Copyright (C) 2019-2026 Swann Martinez (Slumber)` **intacta**. Es obligación de la licencia, no se toca |

Copias parcheadas en `para-repo/`. Auditoría final: **0 coincidencias** en todo el conjunto de release.

### 8.2 Cuenta oficial confirmada: `SoilentDot`

El handle `Soilent` está ocupado por un usuario de 2011. El mantenedor ya tiene cuenta pública: **`github.com/SoilentDot`**, verificada por API:

| Campo | Valor |
| --- | --- |
| `login` / `id` | `SoilentDot` / `116817915` |
| `name` visible | `Soilent` |
| `email`, `blog`, `company`, `location`, `bio` | **todos vacíos**: el perfil no expone datos personales |
| Alta | 2022-10-27 |
| Repos públicos | 7 (ninguno relacionado con Blender ni con la cuenta de ingeniería) |

**Dirección noreply exacta** para la configuración de git:

```
116817915+SoilentDot@users.noreply.github.com
```

El seudónimo del autor sigue siendo «Soilent» en `maintainer`, créditos y copyright. Los créditos y el `LICENSE` de `para-repo/` ya apuntan a `github.com/SoilentDot`. Auditoría final del conjunto de release: **0 coincidencias** de `devangel`, `a222213581`, `unison`, `angel gonzalez` o `israel12`.

### 8.3 Configuración obligatoria antes del primer commit público

```
git init                                   # historia nueva, nunca fork ni copia
git config user.name  "Soilent"
git config user.email "<ID>+<handle>@users.noreply.github.com"
```

La dirección `noreply` exacta la da GitHub en la cuenta nueva: **Settings → Emails → Keep my email addresses private**. Ahí se muestra literal. Tiene que ser la de la cuenta **nueva**, no la personal.

Ajustes de la cuenta oficial:

| Ajuste | Dónde | Para qué |
| --- | --- | --- |
| Keep my email addresses private | Settings → Emails | Que GitHub no muestre el correo real en la web |
| **Block command line pushes that expose my email** | Settings → Emails | **Red de seguridad**: rechaza el push si algún commit lleva el correo institucional. Convierte un descuido en un error visible en lugar de una fuga |
| Perfil sin nombre real, sin universidad, sin enlace a la cuenta personal | Settings → Profile | El perfil es la otra mitad de la identidad |
| No hacer fork del repo de ingeniería | — | GitHub escribiría «forked from» y heredaría los objetos |
| No enlazar ni estrellas cruzadas entre cuentas | — | La actividad pública de la cuenta personal delata la relación |

### 8.4 Verificación tras el primer push

Comprobación anónima, la puede ejecutar el asistente:

```
GET https://api.github.com/repos/<handle>/<repo>/commits
```

Debe cumplirse: `commit.author.name == "Soilent"`, `commit.author.email` terminado en `@users.noreply.github.com`, y `author.login` igual al handle oficial. Si aparece el correo institucional, el commit ya es público con el nombre real y hay que rehacer la historia.

### 8.5 El nombre real ya está en la historia del repo de ingeniería

Aviso honesto: **todos los commits de `blender-sync` llevan `Angel Gonzalez <a222213581@unison.mx>` y el repo es público desde el 3 nov**. Ponerlo en privado no retira lo ya publicado, y un force-push tampoco garantiza el borrado: GitHub puede seguir sirviendo commits antiguos por SHA hasta que soporte los purgue.

Recuento verificado: **44 commits alcanzables**, 41 como `Angel Gonzalez` y **3 con el nombre completo, incluidos los dos apellidos**, todos con el correo institucional. Ese nombre completo es además el que conecta con el usuario de Windows `israe` que aparece en las rutas de los logs del cliente.

Como el repo no tiene forks ni estrellas y su valor son los archivos, no la historia, la salida limpia es **borrarlo y recrearlo en privado con historia nueva**. Una sola acción resuelve las tres cosas: privacidad, retirada del nombre real y ausencia de enlace cruzado. El contenido no se pierde: el workspace ya tiene el clon completo y los documentos.

**Identidad correcta en cada repo, para no volver a unirlos.** Usar el noreply de `SoilentDot` en el repo de ingeniería atribuiría esos commits a la cuenta pública y recrearía el enlace. Cada repo lleva la identidad de su propia cuenta:

| Repo | `user.name` | `user.email` |
| --- | --- | --- |
| Ingeniería (`Devangel-gonzalez`, privado) | `Devangel-gonzalez` | `178333817+Devangel-gonzalez@users.noreply.github.com` |
| Oficial (`SoilentDot`, público) | `Soilent` | `116817915+SoilentDot@users.noreply.github.com` |

Configuración **por repositorio** (`git config`, sin `--global`) para que no se contamine una con la otra. El seudónimo «Soilent» aparece solo donde debe: en la cara pública.

### 8.6 Fuga de nombre real en la propia cuenta pública

**Hallazgo, no hipótesis.** Se revisaron los commits de los 7 repos públicos de `SoilentDot`:

| Repo | Commits | Identidad de autoría |
| --- | --- | --- |
| `AfterTheJourney`, `PostgreSQL-CRUD`, `rjm`, `sql`, `UsersXDatabases` | 21 en total | `SoilentDot <116817915+SoilentDot@users.noreply.github.com>` ✅ |
| **`calculadora-estadistica`** | **5** | **`Angel Gonzalez <israel12.aigt@gmail.com>`** ⛔ |
| `boilerplate-express` | 23 | autores upstream de freeCodeCamp (fork legítimo, no es fuga del mantenedor) |

Es decir: **la cuenta que va a dar la cara pública ya expone el nombre real y un correo personal**, en un ejercicio de clase de 5 commits. La identidad no se rompe por el addon, se rompe por ese repo.

También se revisó el contenido (README, `package.json`, HTML) de los 6 repos no fork: **ningún enlace a `Devangel-gonzalez` ni a `blender-sync`**. Las cuentas no están unidas por contenido, solo por el nombre real.

**Verificación tras el borrado (20 nov, API anónima).** El mantenedor borró los 7 repos. `GET /users/SoilentDot` → `public_repos: 0`; los 7 endpoints de repo → `404`; eventos públicos → `0`; el perfil sigue sin `email`, `blog`, `company`, `location` ni `bio`. **El lado público está limpio.** No se pudo verificar si los objetos de commit antiguos siguen alcanzables por SHA (no se registraron los SHA antes del borrado) ni el estado de cachés externas a GitHub. El correo `israel12.aigt@gmail.com` debe considerarse conocido.

**Remedio, por orden de preferencia:**

1. **Borrar `calculadora-estadistica`**, o ponerlo en privado. Es lo más limpio: cinco commits de un ejercicio, sin forks ni estrellas.
2. Reescribir la historia con la identidad noreply y force-push. Funciona a medias: GitHub puede seguir sirviendo los commits antiguos por SHA hasta que soporte los purgue.
3. Asumir que el correo `israel12.aigt@gmail.com` ya está asociado al nombre real y no usarlo para nada relacionado con el proyecto.

**Consecuencia para el conjunto.** El nombre real es la clave que une las dos cuentas: aparece como `Angel Gonzalez <a222213581@unison.mx>` en la ingeniería y como `Angel Gonzalez <israel12.aigt@gmail.com>` en la pública. Limpiar solo un lado no separa nada. Hay que limpiar **ambos**: este repo (§8.6) y la historia del de ingeniería (§8.5).

### 8.7 Nombre sugerido para el repo de la release

`true-level-playblast`, para que coincida con `id = "true_level_playblast"` del manifest. Los enlaces del README son relativos (`LICENSE`, `blender_manifest.toml`, `../../issues`), así que funcionan con cualquier nombre. Si se añade la clave `website` al manifest, debe apuntar a este repo, nunca al de ingeniería.

---

_Documento de procedimiento. No contiene decisiones de diseño del addon; esas viven en el SRS y el TDD._
