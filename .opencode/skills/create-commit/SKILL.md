---
name: create-commit
description: "Trigger: commit, git commit, mensaje de commit, conventional commit, squash merge, crear commit. Estandariza mensajes de commit siguiendo Conventional Commits con frase nominal y reglas del proyecto."
license: Apache-2.0
metadata:
  author: "theasintota"
  version: "1.2"
---

# Create Commit

## Contrato de Activación

Aplica este skill cuando:
- Crees, reescribas o edites un commit (intermedio o squash merge)
- El usuario pida hacer un commit o revisar un mensaje de commit
- Rebases, ammends o cherry-picks requieran reescribir mensajes

NO apliques este skill para:
- Leer historial de commits (git log)
- Crear tags o releases manualmente

## Reglas Obligatorias

1. **Frase nominal, nunca imperativo**: describe QUÉ es el cambio, no qué hacer
2. **Minúscula al inicio** (salvo siglas como `DTO`, `API` o nombres entre backticks)
3. **Sin punto final** en la descripción
4. **Máximo 72 caracteres** en la descripción (contando backticks)
5. **Backticks** obligatorios para: librerías, funciones, clases, rutas de ficheros, directorios y endpoints
6. **Scope obligatorio** en commits finales (`feat`, `fix`, `perf`); opcional en los demás
7. **`feat`, `fix`, `perf` reservados** para squash merge con cambios funcionales; si el cambio predominante es de otra naturaleza (refactorización, mantenimiento, etc.), usa el tipo apropiado incluso en squash merge
8. **Usa `add`** para todos los commits intermedios de desarrollo
9. **Scope = nombre exacto del módulo funcional** (`quote_generator`, `settings`), nunca capas técnicas (`routers`, `services`, `dto`)
10. **Analiza SOLO Staged Changes**: antes de proponer cualquier mensaje, revisa los cambios en staging area con `git diff --cached` y base el mensaje EXCLUSIVAMENTE en esos cambios, ignorando archivos no stageados
11. **Idioma español obligatorio**: todos los mensajes de commit (descripción y cuerpo) se escriben en español. Solo los identificadores de código (nombres de clases, funciones, rutas, librerías) se mantienen en su idioma original dentro de backticks
12. **Doble `-m` para subject y body**: ejecuta siempre `git commit -m '<asunto>' -m '<cuerpo>'` con dos flags separados, nunca un solo `-m` con saltos de línea embebidos. Git combina ambos automáticamente con la línea en blanco entre subject y body
13. **Cuerpo compacto**: el cuerpo es un solo párrafo breve (2-4 oraciones) o un párrafo seguido de una o más listas si mejora la legibilidad, nunca dos o más párrafos separados sin lista entre ellos. No insertes saltos de línea a mitad de una oración. Las listas y enumeraciones sí van en líneas separadas, pero el texto narrativo debe fluir sin cortes artificiales

## Pasos de Ejecución

### Paso 0: Analizar Staged Changes (OBLIGATORIO)

**ANTES** de proponer cualquier mensaje de commit, el agente DEBE:

1. **Revisar los cambios staged** ejecutando:
   ```bash
   git diff --cached
   ```
   O en su defecto:
   ```bash
   git status
   ```

   **REGLA CRÍTICA — NUNCA TRUNCAR EL DIFF:**
   - **NUNCA** uses `head`, `tail`, `wc -l`, `sed`, `awk` o cualquier otro comando que trunque, filtre o limite el output de `git diff --cached`
   - **NUNCA** uses `git diff --cached <file> | head -150` o similar
   - **SIEMPRE** revisa el diff COMPLETO sin truncar
   - Si el diff es muy grande, procésalo por archivos individualmente: `git diff --cached <file1>`, luego `git diff --cached <file2>`, etc., pero **NUNCA** trunques el output de cada archivo
   - El agente DEBE ver TODAS las líneas agregadas, modificadas y eliminadas en TODOS los archivos staged antes de proponer el mensaje

2. **Analizar SOLO los cambios en staging area**:
   - Qué archivos se están commiteando
   - Qué líneas se agregaron/modificaron/eliminaron
   - Qué funcionalidad o cambio representan esos archivos específicos
   - **Todos los DTOs afectados**: revisa cada DTO (entrada y salida) completo, no solo los primeros campos

3. **Clasificar cambios por capas internamente (OBLIGATORIO)**:
   Después de revisar el diff, clasifica cada archivo modificado en una o más de estas capas para comprender la naturaleza completa de los cambios:
   - **Modelos**: definiciones de tablas, columnas, constraints
   - **DTOs**: esquemas de entrada/salida, validaciones
   - **Servicios**: lógica de negocio, cálculos, reglas de dominio
   - **Repositorios**: consultas, ordenamiento, paginación
   - **Routers/Controladores**: endpoints, dependencias, respuestas
   - **Constantes**: límites, documentación de campos, mensajes de error
   - **Otros**: configuración, utilidades, tests, scripts

   Esta clasificación es SOLO una herramienta de análisis interno para que entiendas qué cambió y por qué antes de redactar. NO debes volcar literalmente la lista de capas en el cuerpo del commit (evita estructuras como "• **Modelos**: ..., • **DTOs**: ..., • **Servicios**: ..."). El cuerpo debe ser una descripción narrativa y coherente del cambio, como si se lo explicaras a otro desarrollador. Si una lista ayuda a la legibilidad (por ejemplo, para enumerar pasos de migración, endpoints afectados o cambios concretos), úsala, pero organízala alrededor de lo que el cambio logra, no de las capas técnicas que tocó.

4. **Evaluar si es Breaking Change (OBLIGATORIO)**:
   Después de clasificar los cambios, **DEBES evaluar si el cambio rompe la compatibilidad con la versión anterior de la API**. Revisa el diff buscando estas señales concretas:

   **Señales en DTOs y Modelos:**
   - Eliminación de campos en DTOs de respuesta (ej: se quita `payment_data` de `ReadOrderDTO`)
   - Renombrado de campos en DTOs (ej: `subtotal` → `total_excluding_taxes`)
   - Cambio de tipo de datos en campos existentes (ej: `dict` → `str`)
   - Cambio de nullable a non-nullable en campos de respuesta
   - Eliminación de campos en DTOs de entrada (ej: se quita `discount` de `CreateWholesalerProductDTO`)

   **Señales en Endpoints y Routers:**
   - Eliminación de endpoints completos
   - Cambio de ruta de un endpoint (ej: `/orders/purchase/` → `/orders/`)
   - Cambio de método HTTP (ej: `POST` → `PUT`)
   - Cambio en parámetros requeridos (ej: un campo opcional se vuelve obligatorio)
   - Cambio en la estructura de respuesta (ej: un campo que era un objeto ahora es un string)

   **Señales en Servicios y Repositorios:**
   - Eliminación de métodos públicos que otros módulos consumen
   - Cambio en la firma de métodos públicos (parámetros o tipo de retorno)

   Si detectas **cualquiera** de estas señales, el commit ES un breaking change y DEBES:
   - Agregar `!` después del tipo/scope en el subject (ej: `add(orders)!:`)
   - Incluir el footer `BREAKING CHANGE:` con párrafo introductorio y pasos de migración específicos
   - Ser explícito sobre qué endpoints, campos y parámetros cambian

   **Ejemplo de detección:** Si en el diff ves que se elimina el campo `discount` de `CreateWholesalerProductDTO` y `UpdateWholesalerProductDTO`, y estos DTOs se usan en `POST /inventory/wholesaler-products/` y `PUT /inventory/wholesaler-products/{id}/`, entonces esos endpoints ya no aceptan el campo `discount`. Eso ES un breaking change.

5. **NO considerar cambios no stageados**:
   - Ignorar archivos modificados que no están en staging
   - El mensaje debe reflejar EXACTAMENTE lo que se va a commitear
   - Si hay cambios no stageados que también deberían commitearse, mencionarlo al usuario

6. **Basar el mensaje en el análisis**:
   - Tipo de commit según lo que realmente cambió
   - Scope según el módulo funcional afectado
   - Descripción precisa de los cambios staged
   - Cuerpo detallando el propósito si es complejo

**Ejemplo de flujo correcto:**
```bash
$ git status
On branch feature/products
Changes to be committed:
  modified:   src/api/modules/products/models.py
  modified:   src/api/modules/products/services.py

Changes not staged for commit:
  modified:   README.md
```

El agente:
1. Ejecuta `git diff --cached` para ver los cambios específicos
2. Analiza SOLO `models.py` y `services.py` (ignora `README.md`)
3. Genera el mensaje basándose en esos cambios específicos
4. Si detecta que `README.md` también debería commitearse, lo menciona al usuario

## Estructura del Commit

```txt
<tipo>(<scope>): <descripción>

<opcional cuerpo>

<opcional notas al pie>
```

| Elemento | Descripción |
|----------|-------------|
| `<tipo>` | Indica la naturaleza del cambio realizado |
| `<scope>` | (opcional) Señala el ámbito o área afectada por el cambio |
| `<descripción>` | Frase nominal que describe el cambio. Máximo 72 caracteres |
| `<cuerpo>` | Texto descriptivo con el contexto, propósito e impacto del cambio |
| `<notas de pie>` | Información especial como BREAKING CHANGE |

## Estilo de Redacción

### Frases Nominales (OBLIGATORIO)

Los mensajes de commit deben escribirse como **frases nominales descriptivas en español**, no como comandos imperativos. Esto garantiza que las release notes sean profesionales y legibles.

| ❌ Imperativo (NO usar) | ✅ Frase Nominal (usar) |
|------------------------|------------------------|
| `Agregar login con Google` | `login con Google OAuth` |
| `Corregir overflow en cards` | `corrección de overflow en tarjetas móviles` |
| `Implementar lazy loading` | `carga diferida para imágenes de productos` |
| `Crear endpoint de productos` | `endpoint de creación de productos` |
| `Actualizar dependencias` | `actualización de dependencias de seguridad` |
| `Eliminar código deprecado` | `limpieza de código deprecado` |
| `Refactorizar servicio de usuario` | `refactorización del servicio de usuario` |
| `Modularizar el módulo inventory` | `modularización de \`constants\`, \`dependencies\` y \`dto\` por subdominio` |
| `Reubicar products/wholesaler` | `reubicación de \`products/wholesaler\` a \`wholesaler_product\`` |

**Ejemplos reales del proyecto:**
```txt
refactor(inventory): reubicación de `products/wholesaler` a `wholesaler_product`
refactor(users): alias de dependencias con `Annotated` y `Depends`
refactor(auth): renombrado de servicios JWT y alias `Annotated` en dependencias
refactor(settings): renombrado de `DBSession` a `DBSessionDep` y `get_session_factory()`
refactor: modularización de `orders`, `common/email` y repositorios de `users`
docs: actualización de guía de commits en `workflow/create_commit.md`
```

### Redacción del Cuerpo

Cuando el cambio requiera contexto adicional, incluye un cuerpo explicativo usando un segundo `-m` separado.

**Reglas del cuerpo:**
- Escribe un **texto narrativo y coherente** que explique el propósito, impacto y alcance del cambio, como si se lo explicaras a otro desarrollador
- El cuerpo puede ser **un solo párrafo breve** (2-4 oraciones) o **un párrafo seguido de una o más listas** si eso mejora la legibilidad. NUNCA dos o más párrafos separados sin lista entre ellos
- **La clasificación por capas es solo para tu análisis interno**, NO para estructurar el cuerpo. Evita listas del tipo "• **Modelos**: ..., • **DTOs**: ..., • **Servicios**: ..." que simplemente enumeran capas técnicas
- Si usas una lista, organízala alrededor de **lo que el cambio logra** (endpoints afectados, pasos de migración, cambios funcionales concretos), no de las capas técnicas que tocó
- **Cada párrafo es una línea continua**: no insertes saltos de línea a mitad de oración. Solo salta de línea al final de una oración completa (después de un punto final). Las listas y enumeraciones sí van en líneas separadas, pero el texto narrativo debe fluir sin cortes artificiales
- NO inicies directamente con listas sin contexto introductorio
- NO menciones nombres de clases internas, métodos privados o tecnicismos de bajo nivel
- SÍ menciona capacidades funcionales o de dominio
- Envuelve conceptos de código entre backticks: `` `CustomerService` ``, `` `POST /products` ``

| ❌ A evitar en el cuerpo | ✅ Recomendado en el cuerpo |
|--------------------------|----------------------------|
| Lista de capas: "• **Modelos**: ..., • **DTOs**: ..." | Narrativa coherente: "Se reemplaza `date_joined` por `created_at` en todos los modelos, añadiendo `updated_at` con trigger automático..." |
| Dos o más párrafos separados sin lista | Un solo párrafo breve, o un párrafo seguido de una o más listas |
| Solo listas de viñetas sin párrafo introductorio | Párrafo narrativo inicial, seguido opcionalmente de lista organizada por funcionalidad |
| Nombres de clases internas (`UploadFileService`, `process_file()`) | Capacidades funcionales ("servicio de procesamiento") |
| Explicaciones hiper-técnicas de bajo nivel | Explicaciones claras sobre valor aportado, robustez, rendimiento |
| "se ajusta el cálculo de precios" (omiso) | "se ajusta la lógica de cálculo de precios en los servicios de creación y actualización" |

### Reglas de Redacción

| Regla | Descripción |
|-------|-------------|
| **Idioma español** | Descripción y cuerpo siempre en español. Solo identificadores de código entre backticks mantienen su idioma original |
| **Inicio en minúscula** | La descripción debe iniciar siempre en minúscula, salvo que empiece con una sigla (`DTO`, `API`, `JWT`) o nombre propio entre backticks (`` `CustomerRepository` ``) |
| **Backticks para código** | Envuelve entre backticks: librerías, funciones, clases, rutas de ficheros, directorios o endpoints (`` `CustomerService` ``, `` `src/api/settings/` ``, `` `POST /products` ``) |
| **Sin verbos al inicio** | No empieces con "Agregar", "Corregir", "Crear", etc. Prefiere sustantivos de acción: "adición de", "corrección de", "creación de", "renombrado de", "modularización de" |
| **Usa sustantivos** | Describe QUÉ es el cambio, no qué hacer |
| **Máximo 72 caracteres** | Mantén la descripción concisa (considerando los caracteres de los backticks) |
| **Sin punto final** | No termines con punto |

> **Nota:** Al ejecutar `git commit` en terminal, usa **dos flags `-m` separados** y **comillas simples** (`'...'`) para cada uno: `git commit -m '<asunto>' -m '<cuerpo>'`. Esto evita que la shell interprete backticks como ejecución de comandos y mantiene el mensaje legible sin saltos de línea embebidos.

## Prefijos Reservados

Este proyecto usa **squash merge** para integrar Pull Requests hacia `development`. Los commits de una rama se combinan en un único commit al fusionar.

**`feat`, `fix` y `perf` están reservados** para el squash merge final, ya que impactan directamente el versionado semántico. Sin embargo, si el cambio predominante es una refactorización, corrección de estilo, mantenimiento u otro tipo que no encaje en esas tres categorías, usa el tipo apropiado (`refactor`, `style`, `chore`, etc.) incluso en el squash merge. Los breaking changes se indican con el marcador `!` y el footer `BREAKING CHANGE` independientemente del tipo de commit.

**Ejemplo de flujo:**
```txt
# Durante el desarrollo (en tu feature branch)
add(products): modelo `Product` con campos base
add(products): `ProductRepository` con métodos CRUD
add(products): `CreateProductService` de creación de productos
add(products): endpoint POST en `ProductController`
add(products): middleware de validación de entrada
test(products): tests unitarios y de integración

# Al hacer squash merge (mensaje final del PR)
# Usa feat/fix/perf si el cambio es funcional
feat(products): endpoint de creación de productos (`POST /products`)

# Usa el tipo apropiado si el cambio predominante es de otra naturaleza
refactor(orders)!: generalización de `orders` y nuevo modelo de precios
```

## Tipos de Commit

### `feat` - Nueva Funcionalidad ⚡ (RESERVADO para squash merge)

**Qué es:** Funcionalidad completa visible para el usuario/cliente, lista para producción.

**✅ Cuándo usarlo:** Como mensaje final del squash merge cuando la PR agrega una nueva capacidad.

**❌ Cuándo NO usarlo:** En commits intermedios durante el desarrollo (usa `add`).

**Ejemplos:**
```txt
feat(usuarios): endpoint de creación de clientes (`POST /customers`)
feat(facturación): generación automática de facturas electrónicas
feat(productos): componente de búsqueda con filtros avanzados
```

### `fix` - Corrección de Bug ⚡ (RESERVADO para squash merge)

**Qué es:** Corrección completa de un bug, incluyendo todos los cambios necesarios.

**✅ Cuándo usarlo:** Como mensaje final del squash merge cuando la PR corrige un bug.

**❌ Cuándo NO usarlo:** En commits intermedios durante el desarrollo (usa `add`).

**Ejemplos:**
```txt
fix(facturación): corrección de cálculo de IVA en productos exentos
fix(formularios): validación de campos requeridos en registro
fix(api): respuesta 500 al enviar payload vacío
```

### `perf` - Mejora de Rendimiento ⚡ (RESERVADO para squash merge)

**Qué es:** Optimización completa con impacto medible en rendimiento.

**✅ Cuándo usarlo:** Como mensaje final del squash merge cuando la PR mejora rendimiento.

**❌ Cuándo NO usarlo:** En commits intermedios durante el desarrollo (usa `add`).

**Ejemplos:**
```txt
perf(reportes): optimización de consulta de ventas (60% más rápido)
perf(imágenes): carga diferida (lazy loading) en galería
perf(db): índices para búsquedas por fecha y cliente
```

### `add` - Bloque de Construcción 🔨

**Qué es:** Commit intermedio que forma parte de una funcionalidad, corrección u optimización más grande.

**✅ Cuándo usarlo:** Agregas un modelo, servicio, repositorio o componente que será parte de una feature.

**❌ Cuándo NO usarlo:** Para el commit final de squash merge (usa `feat`, `fix` o `perf`).

**Ejemplos:**
```txt
add(clientes): modelo `Customer` con validaciones
add(api): middleware de validación de permisos
add(formularios): componente `InputField` reutilizable
```

### `wip` - Trabajo en Progreso 🔨

**Qué es:** Checkpoint temporal para guardar trabajo incompleto.

**✅ Cuándo usarlo:** Necesitas cambiar de rama urgentemente, checkpoint antes de cambio arriesgado, al final del día.

**❌ Cuándo NO usarlo:** No debe llegar a la rama principal. Debe reescribirse antes del PR final.

**Ejemplos:**
```txt
wip: avance en formulario de registro
wip(autenticación): implementación parcial de OAuth2
```

### `docs` - Documentación

**Qué es:** Cambios en documentación escrita, guías, README, comentarios de código.

**✅ Cuándo usarlo:** Actualizar README, añadir guía de contribución, mejorar comentarios.

**❌ Cuándo NO usarlo:** Cambios que modifiquen código o comportamiento.

**Ejemplos:**
```txt
docs: actualización de `README.md` con instrucciones de instalación
docs(api): especificación OpenAPI para endpoints de productos
```

### `style` - Formato de Código

**Qué es:** Cambios que afectan la apariencia del código sin cambiar la lógica: indentación, espacios, linter autofix.

**✅ Cuándo usarlo:** Aplicar prettier/eslint autofix, cambios en formato.

**❌ Cuándo NO usarlo:** Si el cambio en formato implicó ajustar código para funcionar diferente.

**Ejemplos:**
```txt
style: aplicación de reglas de `ESLint` en todo el proyecto
style(api): reordenamiento de imports según convención
```

### `refactor` - Refactorización

**Qué es:** Cambios en el código que no alteran la funcionalidad observable pero mejoran estructura o legibilidad.

**✅ Cuándo usarlo:** Renombrar variables, extraer funciones, mover módulos, simplificar lógica.

**❌ Cuándo NO usarlo:** Si introduces nueva funcionalidad o mejoras rendimiento notablemente.

**Ejemplos:**
```txt
refactor(inventory): modularización de `constants`, `dependencies` y `dto` por subdominio
refactor(inventory): alias de dependencias con `Annotated` y `Depends`
refactor(auth): renombrado de servicios JWT y alias `Annotated` en dependencias
refactor(settings): renombrado de `DBSession` a `DBSessionDep` y `get_session_factory()`
```

### `test` - Pruebas

**Qué es:** Añadir, modificar o arreglar pruebas automatizadas.

**✅ Cuándo usarlo:** Añadir tests, arreglar tests rotos, mejorar cobertura.

**❌ Cuándo NO usarlo:** No uses para añadir mocks que también cambien lógica de producción.

**Ejemplos:**
```txt
test(servicios): tests para `CustomerService`
test(api): tests de integración para endpoint `/orders`
```

### `chore` - Mantenimiento

**Qué es:** Tareas de mantenimiento que no afectan código de producción ni pruebas directamente.

**✅ Cuándo usarlo:** Actualizar dependencias de desarrollo, scripts build auxiliares, tareas administrativas.

**❌ Cuándo NO usarlo:** Actualizar dependencias que cambian comportamiento de producción.

**Ejemplos:**
```txt
chore: actualización de `ESLint` a versión 9
chore: configuración de `Husky` para pre-commit hooks
```

### `ci` - Integración Continua

**Qué es:** Cambios en la configuración de CI/CD pipelines.

**✅ Cuándo usarlo:** Modificar GitHub Actions, pipelines de despliegue, jobs de build/test.

**❌ Cuándo NO usarlo:** Si el cambio modifica build tools o dependencias del proyecto.

**Ejemplos:**
```txt
ci: workflow para tests en paralelo
ci: automatización de releases con semantic-release
```

### `build` - Sistema de Build

**Qué es:** Cambios que afectan el sistema de compilación, empaquetado o dependencias que influyen en el artefacto final.

**✅ Cuándo usarlo:** Actualizar dependencias de producción, modificar Dockerfile, configuración de build.

**❌ Cuándo NO usarlo:** Exclusivamente sobre pipelines/CI sin modificar el artefacto.

**Ejemplos:**
```txt
build: actualización de `React` a versión 19
build(docker): `Dockerfile` multistage para imagen más ligera
```

### `revert` - Revertir Cambios

**Qué es:** Revertir un commit previo.

**✅ Cuándo usarlo:** Revertir un cambio que introdujo un bug.

**❌ Cuándo NO usarlo:** No usar para deshacer trabajo en progreso (reescribe localmente).

**Ejemplo:**
```txt
revert: reversión de "feat(auth): login con Google"

This reverts commit <hash>.
```

## Scope

El `scope` indica qué parte del sistema se ve afectada. En este proyecto, el scope es **obligatorio** en commits finales (`feat`, `fix`, `perf`) y se usa para ordenar alfabéticamente los commits en las release notes.

### Reglas de Formato del Scope

| Regla | Descripción | Ejemplo |
|-------|-------------|---------|
| **Nombre exacto del módulo** | Debe coincidir exactamente con el nombre del módulo funcional o dominio principal | `quote_generator`, `settings`, `common` |
| **Granularidad de dominio** | Nunca uses carpetas internas o capas técnicas (`routers`, `services`, `dto`, `models`) | ✅ `quote_generator` ❌ `routers`, `services` |
| **Formato idéntico al código** | Mantén el identificador exacto tal como está definido en la arquitectura | `quote_generator` (no `cotizaciones` ni `cotizador`) |
| **Sin artículos ni prefijos** | No uses "el", "la", ni palabras adicionales | `quote_generator` (no `el-quote_generator`) |

### Granularidad y Múltiples Módulos

**¿Qué ocurre si solo se modifica una subcapa interna?**
Si el cambio se realizó exclusivamente en `src/api/modules/quote_generator/routers/`, el scope **debe seguir siendo `quote_generator`**, nunca `routers`.

**¿Qué ocurre cuando se modifican varios módulos?**

1. **Commits atómicos (Recomendado):** Si los cambios son independientes, sepáralos en commits diferentes:
   ```bash
   git add src/api/modules/quote_generator/
   git commit -m 'add(quote_generator): endpoint de subida de archivos'

   git add src/api/settings/
   git commit -m 'refactor(settings): inmutabilidad en parámetros de configuración'
   ```

2. **Módulo principal dominante:** Si un cambio en otro módulo fue realizado exclusivamente para soportar la funcionalidad del módulo principal, usa el scope del módulo dominante:
   ```txt
   add(quote_generator): integración con parámetros de límites de subida
   ```

3. **Cambios transversales a nivel de plataforma:** Si el cambio impacta de forma global:
   - `api`: Routing general, middlewares globales, configuración del servidor
   - `common`: Excepciones base, utilidades transversales o tipos comunes
   - `settings`: Configuración y parámetros globales

4. **Omitir el scope en commits de desarrollo:** En commits intermedios (`add`, `refactor`, `chore`, `wip`), el scope es opcional. Si un commit intermedio abarca varios módulos y ninguno es dominante, se puede omitir.

## Breaking Change

Cuando un cambio rompe la compatibilidad con contratos previos de la API, usa la nota **BREAKING CHANGE**. Esto implica incrementos de **versión mayor** en versionado semántico y es crítico para que los consumidores de la API sepan exactamente qué ajustes deben realizar.

### Regla Decisiva

Añade `BREAKING CHANGE` si y solo si el cambio exige alguna de estas tres cosas:

| Criterio | Ejemplo |
|----------|---------|
| Consumidores necesitan cambiar su código/config | Cambio en parámetros requeridos |
| La forma, nombre o semántica de una API/contrato cambió | Renombrar campos de respuesta |
| Se eliminó o reemplazó un comportamiento/endpoint | Eliminar endpoint deprecado |

### Cómo Documentarlo (OBLIGATORIO)

El footer `BREAKING CHANGE` debe ser **claro, preciso y accionable** para los consumidores de la API. No es solo una nota técnica, es una guía de migración.

**Estructura del footer:**

1. **Párrafo introductorio**: texto narrativo continuo que describe qué cambió, qué se eliminó o reemplazó, y qué se agregó. Este párrafo complementa los pasos de migración dando contexto general del breaking change. No uses etiquetas rígidas como "Antes:", "Después:", "Impacto:". Escribe como texto fluido.
2. **Pasos de migración**: lista numerada con acciones concretas que el consumidor debe realizar. Cada paso debe ser preciso: especifica el endpoint exacto (método HTTP + ruta), el campo o parámetro afectado, y la acción requerida.

**Reglas de precisión para los pasos de migración:**
- Nombra el endpoint exacto con método HTTP y ruta: `GET /orders/`, `GET /orders/{order_id}/`, `POST /inventory/wholesaler-products/`
- Nombra el campo o parámetro exacto entre backticks
- Describe la acción concreta: renombrar, eliminar, reemplazar, actualizar
- Si un cambio afecta múltiples endpoints, especifica cada uno

**Formato:**
```txt
BREAKING CHANGE: <texto narrativo continuo describiendo qué cambió, qué se eliminó, qué se agregó, y el impacto general en consumidores>.
Pasos de migración:
1. <acción concreta en endpoint específico>
2. <acción concreta en endpoint específico>
```

### Ejemplo Completo

```txt
feat(orders)!: generalización de `orders` y nuevo modelo de precios de `inventory`

Generalización del módulo de órdenes que eleva la estructura de compra al nivel superior del módulo, moviendo endpoints de `/orders/purchase/` a `/orders/`, unificando la terminología de "orden de compra" a "orden", y simplificando los DTOs de listado. Refactorización del modelo de precios del inventario que invierte el flujo para que el usuario ingrese el precio de venta con IVA y el sistema calcule el precio neto, eliminando `profit_margin` y `exclusive`, y agregando `price_neto`, `price_sale`, `tax_amount`, `discount` y `discount_amount` en productos de mayorista.

BREAKING CHANGE: los endpoints de órdenes se reubican de `/orders/purchase/` a `/orders/`, el parámetro de ruta cambia de `purchase_order_id` a `order_id`, el campo `customer` en el listado pasa de ser un objeto con datos fiscales a un string con solo el nombre, el campo `payment_data` se elimina del listado de órdenes, y en productos de mayorista se eliminan los campos `profit_margin` y `exclusive` reemplazados por `price_neto`, `price_sale`, `tax_amount`, `discount` y `discount_amount`.
Pasos de migración:
1. Reemplazar todas las llamadas de `/orders/purchase/` a `/orders/` en los métodos `GET`, `POST`, `PUT`, `PATCH` y `DELETE`.
2. Renombrar el parámetro de ruta `purchase_order_id` a `order_id` en `GET /orders/{order_id}/`.
3. Ajustar la lectura del campo `customer` en la respuesta de `GET /orders/`: ahora retorna un string con el nombre del cliente en lugar de un objeto con datos fiscales.
4. Eliminar la dependencia del campo `payment_data` en la respuesta de `GET /orders/`.
5. En la integración con productos de mayorista (`GET /inventory/wholesaler-products/`, `POST /inventory/wholesaler-products/`): eliminar uso de `profit_margin` y `exclusive`, y usar los nuevos campos de precio (`price_neto`, `price_sale`, `tax_amount`) y descuentos (`discount`, `discount_amount`).
```

### Reglas Adicionales

- **Marca el asunto con `!`**: después del tipo/scope, añade `!` para señalar visualmente el breaking change (ej: `feat(api)!:`)
- **Sé específico**: evita descripciones vagas como "cambios en la API" o "estructura modificada". Nombra endpoints, campos y parámetros exactos
- **Incluye todos los cambios relevantes**: si hay múltiples breaking changes en el mismo commit, lista todos en el footer
- **Prioriza la claridad**: el consumidor debe poder leer el footer y saber exactamente qué ajustar sin necesidad de leer el código o el diff

### Análisis de Breaking Changes en Squash Merge (OBLIGATORIO)

Cuando haces squash merge de una rama con **múltiples commits que contienen breaking changes**, NO basta con consolidar o copiar literalmente los breaking changes de cada commit individual. Debes **analizar el estado FINAL de la API** después de todos los commits, porque los breaking changes intermedios pueden invalidarse, transformarse o contradecirse entre sí.

**El proceso correcto:**

1. **Analiza el diff FINAL**: compara el estado de la API antes de la rama (el commit base desde donde se creó la rama) vs. el estado final después de todos los commits de la rama. Esto es equivalente a hacer `git diff <base-commit> HEAD`.

2. **Identifica transformaciones completas**: si un campo se eliminó en un commit y luego se reemplazó por otro en un commit posterior, eso es UN reemplazo, no dos breaking changes separados (eliminación + creación).

3. **Ignora cambios intermedios**: solo importa el estado final de la API. Los cambios que ocurrieron durante la iteración pero que fueron modificados o revertidos en commits posteriores no son breaking changes finales.

4. **Documenta el estado final**: describe qué existe ahora, qué no existe, qué cambió de nombre o tipo, comparando el estado inicial (antes de la rama) con el estado final (después de todos los commits).

**Ejemplo 1: Eliminación + Reemplazo = Reemplazo**

```txt
Commit 1: Elimina `payment_data` del modelo Order
Commit 2: Agrega `payment_link` como campo separado en la respuesta
```

❌ **Incorrecto** (consolidar ciegamente):
```txt
BREAKING CHANGE: se elimina `payment_data` y se agrega `payment_link`.
Pasos de migración:
1. Eliminar el uso de `payment_data`.
2. Agregar el uso de `payment_link`.
```

✅ **Correcto** (analizar el estado final):
```txt
BREAKING CHANGE: el campo `payment_data` se reemplaza por `payment_link` en la respuesta de órdenes.
Pasos de migración:
1. En `GET /orders/` y `GET /orders/{order_id}/`: reemplazar la lectura de `payment_data.link` por `payment_link`.
```

**Ejemplo 2: Renombrado encadenado = Un solo renombrado**

```txt
Commit 1: Renombra `subtotal` → `base_amount`
Commit 2: Renombra `base_amount` → `total_excluding_taxes`
```

❌ **Incorrecto** (sumar los dos renombrados):
```txt
BREAKING CHANGE: `subtotal` se renombra a `base_amount` y luego `base_amount` se renombra a `total_excluding_taxes`.
Pasos de migración:
1. Renombrar `subtotal` a `base_amount`.
2. Renombrar `base_amount` a `total_excluding_taxes`.
```

✅ **Correcto** (analizar el estado final):
```txt
BREAKING CHANGE: el campo `subtotal` se renombra a `total_excluding_taxes` en la respuesta de órdenes.
Pasos de migración:
1. En `GET /orders/` y `GET /orders/{order_id}/`: renombrar `subtotal` a `total_excluding_taxes`.
```

**Ejemplo 3: Cambio contradictorio = Estado final**

```txt
Commit 1: Cambia `customer_data` de `nullable=True` a `nullable=False`
Commit 2: Agrega validación que requiere `customer_data.email`
```

❌ **Incorrecto** (tratar como dos cambios separados):
```txt
BREAKING CHANGE: `customer_data` pasa de nullable a non-nullable, y ahora requiere `email`.
Pasos de migración:
1. Asegurar que `customer_data` no sea null.
2. Asegurar que `customer_data.email` esté presente.
```

✅ **Correcto** (analizar el estado final):
```txt
BREAKING CHANGE: el campo `customer_data` en órdenes pasa de ser opcional a obligatorio y requiere el campo `email`.
Pasos de migración:
1. En `POST /orders/`: asegurar que el payload incluya `customer_data` con al menos el campo `email`.
2. En `GET /orders/` y `GET /orders/{order_id}/`: eliminar validaciones de nullidad para `customer_data`.
```

**Regla decisiva para squash merge:**

Al preparar el commit de squash merge, NO revises los mensajes de commit individuales de la rama. En su lugar:

1. Ejecuta `git diff <base-commit> HEAD` para ver el cambio total acumulado
2. Analiza ese diff final buscando las señales de breaking change (eliminación de campos, renombrado, cambio de tipo, etc.)
3. Documenta los breaking changes basándote EXCLUSIVAMENTE en ese diff final
4. Los pasos de migración deben reflejar el cambio total, no los cambios intermedios

Esto garantiza que los consumidores de la API reciban una guía de migración precisa y completa basada en el estado real antes y después de la rama, no en los cambios intermedios que pueden ser confusos o contradictorios.

## Errores Comunes

### Errores de Redacción

| ❌ Incorrecto | ✅ Correcto | Razón |
|--------------|-------------|-------|
| `refactor(inventory): split monolithic modules` | `refactor(inventory): modularización de módulos monolíticos` | Idioma español obligatorio |
| `chore: add codegraph config` | `` chore: adición de configuración de `codegraph` `` | Idioma español obligatorio y backticks |
| `Agregar login con Google` | `login con Google OAuth` | Usa frase nominal y minúscula, no imperativo |
| `Corregir el bug de overflow` | `corrección de bug de overflow` | Evita artículos y verbos al inicio |
| `Implementar lazy loading` | `implementación de carga diferida` | Describe QUÉ es, no QUÉ hacer |
| `Actualizar dependencias.` | `actualización de dependencias` | Sin punto final y en minúscula |
| `feat(api): Creación de endpoint` | `feat(api): endpoint de creación` | Inicia en minúscula salvo clases o siglas |
| `add: DTO de usuario` | `` add: `UserDTO` de usuario `` | Envuelve clases/funciones en backticks |
| `chore: actualización de .gitignore` | `` chore: actualización de `.gitignore` `` | Envuelve rutas o ficheros en backticks |

### Errores de Tipo de Commit

| ❌ Incorrecto | ✅ Correcto | Razón |
|--------------|-------------|-------|
| `feat: creación de modelo Product` | `` add: modelo `Product` `` | Es un paso intermedio, no la feature completa |
| `fix: cambio de color de botón` | `style: ajuste de color de botón` | Cambio estético, no es un bug |
| `feat: actualización de dependencias` | `build: actualización de dependencias` | No es funcionalidad nueva |
| `chore: corrección de test roto` | `test: corrección de test unitario` | Es específico de testing |
| `fix: refactorización de función` | `refactor: reorganización de función` | No había bug que corregir |
| `feat: mejora de rendimiento` | `perf: optimización de consultas` | No es funcionalidad, es optimización |

### Otros Errores a Evitar

- ❌ **Escribir en inglés:** `refactor: split modules` → ✅ `refactor: modularización de módulos`
- ❌ **Descripciones vagas:** `fix: Corrección de bug`, `feat: Cosas nuevas`
- ❌ **Commits muy grandes:** Un commit debe hacer una sola cosa
- ❌ **Mezclar tipos:** No combines `feat` + `fix` en el mismo commit
- ❌ **Usar verbos imperativos:** Usa `Adición de` en lugar de `Agregar`
- ❌ **Omitir backticks en código:** Envuelve librerías, funciones, clases, rutas entre backticks
- ❌ **Exceder 72 caracteres:** Mantén la descripción concisa
- ❌ **Terminar con punto:** No uses puntuación final
- ❌ **Estructurar el cuerpo como lista de capas:** Evita cosas como "• **Modelos**: ..., • **DTOs**: ..., • **Servicios**: ...". La clasificación por capas es solo para tu análisis interno. El cuerpo debe ser una narrativa coherente que explique qué se hizo y por qué, organizada alrededor de lo que el cambio logra (funcionalidad, endpoints afectados, migración), no de las capas técnicas que tocó
- ❌ **Omitir cambios significativos:** Si en tu análisis interno detectaste cambios importantes en servicios, repositorios u otras capas, no los omitas en el cuerpo con referencias vagas como "se ajustan los cálculos". Menciónalos explícitamente dentro de la narrativa
- ❌ **Ejecutar sin confirmación:** Nunca ejecutes `git commit` sin mostrar el mensaje y esperar aprobación del usuario
- ❌ **Truncar el diff staged:** NUNCA uses `git diff --cached <file> | head -150` o similar. Esto te hace perder información crítica. SIEMPRE revisa el diff completo sin truncar. Si el archivo es grande, procésalo completo o divídelo en secciones lógicas (por ejemplo, por clase o función), pero NUNCA trunques con `head`, `tail`, o límites de líneas arbitrarios

## Contrato de Salida

### Confirmación Obligatoria (HARD STOP — MANDATORIO)

**ANTES** de ejecutar CUALQUIER comando `git commit`, el agente DEBE:

1. **Mostrar el mensaje completo del commit** al usuario en un bloque de código:
   ```
   Mensaje del commit propuesto:
   
   <tipo>(<scope>): <descripción>
   
   <cuerpo si aplica>
   
   <notas al pie si aplican>
   ```

2. **Preguntar explícitamente** y DETENERSE:
   - "¿Ejecuto este commit? (sí/no)"
   - **HARD STOP**: el agente NO debe continuar, NO debe ejecutar el commit, NO debe asumir confirmación. Debe esperar la respuesta explícita del usuario.

3. **NO ejecutar el comando** hasta recibir confirmación explícita del usuario

4. **Si el usuario pide cambios**, modifica el mensaje y vuelve a mostrarlo antes de ejecutar

**Ejemplo de flujo correcto:**
```
Agente: Mensaje del commit propuesto:

add(products): modelo `Product` con validaciones base

¿Ejecuto este commit?

[ESPERA RESPUESTA DEL USUARIO]

Usuario: sí

Agente: git commit -m 'add(products): modelo `Product` con validaciones base'
```

**Ejemplo de flujo INCORRECTO (NUNCA hacer esto):**
```
Agente: Mensaje del commit propuesto:

add(products): modelo `Product` con validaciones base

[ejecuta git commit directamente sin esperar confirmación] ❌
```

**Consecuencia de fallar esta regla**: el agente pierde control de calidad del commit y el usuario no puede revisar ni aprobar el mensaje antes de que quede en el historial.

### Reglas de Formato

Al generar un mensaje de commit:
1. Usa **dos flags `-m` separados**: `git commit -m '<asunto>' -m '<cuerpo>'`, nunca un solo `-m` con saltos de línea embebidos
2. Siempre usa **comillas simples** en terminal para cada `-m`
3. La descripción nunca supera 72 caracteres
4. La descripción inicia en minúscula (salvo excepciones permitidas)
5. La descripción NO termina con punto
6. Los conceptos de código van entre backticks
7. El scope es el nombre exacto del módulo funcional
8. `feat`/`fix`/`perf` para squash merge funcional; otros tipos según la naturaleza del cambio
9. El cuerpo (si existe) es **un solo párrafo** o **un párrafo seguido de listas**, nunca dos o más párrafos separados sin lista entre ellos
10. **Párrafos continuos**: no insertes saltos de línea a mitad de oración dentro del cuerpo; solo salta al final de una oración completa
11. **Idioma español obligatorio** en descripción y cuerpo (identificadores de código en backticks mantienen su idioma original)
