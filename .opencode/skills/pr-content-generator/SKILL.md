---
name: pr-content-generator
description: "Trigger: PR content, PR description, pull request, generar contenido PR, descripción PR. Generar contenido de PR desde análisis de commits siguiendo la plantilla del proyecto."
license: Apache-2.0
metadata:
  author: "theasintota"
  version: "1.0"
---

# PR Content Generator

## Contrato de Activación

Aplica este skill cuando:
- El usuario pida generar contenido o descripción para un Pull Request
- El usuario solicite el cuerpo de un PR
- El usuario mencione términos como: "generar PR", "descripción PR", "contenido para pull request"
- Se esté preparando una PR y se necesite documentar los cambios

**No importa la cantidad de commits**: desde un solo commit hasta múltiples commits en la rama. El skill analiza los mensajes completos para sintetizar el contenido.

NO apliques este skill para:
- Revisar o aprobar el contenido de una PR existente
- Crear la PR en GitHub/GitLab (solo genera el contenido)
- Analizar código o diffs de archivos
- Generar mensajes de commit (usa `create-commit` para eso)

## Reglas Obligatorias

1. **Basado ÚNICAMENTE en mensajes de commit**: no leas código, diffs ni archivos. Todo el contenido se infiere de los mensajes completos (subject + body) de los commits de la rama actual
2. **Idioma y tono**: todo el contenido generado debe estar en español neutro/profesional, sin jerga regional ni coloquialismos
3. **Estructura obligatoria**: sigue exactamente la plantilla de `.github/pull_request_template.md`, sin agregar ni quitar secciones
4. **Minimalismo**: describe solo lo que cambió, sin contexto innecesario ni explicaciones extensas
5. **Detección automática**: identifica desde palabras clave en los mensajes: migraciones, dependencias, variables de entorno, breaking changes
6. **Sin placeholders**: no dejes comentarios HTML (`<!-- -->`) ni texto por completar. Todo debe estar listo para copiar-pegar
7. **Síntesis, no lista**: no listes commits individualmente. Sintetiza los mensajes en una descripción coherente y profesional
8. **Salida en texto plano**: el contenido de la PR siempre se entrega dentro de un bloque de código fenced (` ```markdown ... ``` `), nunca como markdown renderizado en el chat. Esto preserva el formato al copiar-pegar en GitHub, especialmente las checkboxes (`- [ ]` y `- [x]`)

## Puertas de Decisión

| Patrón en Mensajes de Commit | Clasificación de Tipo |
|-------------------------------|----------------------|
| Prefijo `feat:` o menciona nuevos endpoints/funcionalidades | `feat`: Nueva funcionalidad |
| Prefijo `fix:` o menciona correcciones de errores/bugs | `fix`: Corrección de error |
| Prefijo `perf:` o menciona optimización/rendimiento | `perf`: Mejora de rendimiento |
| Prefijo `refactor:`/`chore:` o menciona reorganización/mantenimiento | `refactor` / `chore` |
| Prefijo `docs:` o menciona cambios en documentación | `docs` |
| Menciona "breaking", "incompatible", "deprecado" o cambios en contratos de API | Marcar **BREAKING CHANGE** |

| Palabras Clave en Mensajes | Acción Requerida |
|----------------------------|------------------|
| "migración", "alembic", "schema", "tabla" | Marcar: requiere migración de base de datos |
| "dependencia", "poetry", "pip install", "requirements", "pyproject" | Marcar: requiere actualizar paquetes |
| "variable de entorno", "env", "configuración", "settings" | Marcar: requiere variables de entorno (especificar cuáles) |
| Sin palabras clave detectadas | Marcar: ninguna acción adicional requerida |

## Pasos de Ejecución

### Paso 1: Obtener información de la rama

Ejecuta estos comandos para obtener el contexto:

```bash
# Nombre de la rama actual
git branch --show-current

# Lista de commits de esta rama (excluyendo commits de otras ramas mergeadas)
git log main..HEAD --first-parent --pretty=format:"%h|%s|%b"
# Si 'main' no existe, usa la rama por defecto (master, develop, etc.)
```

**Nota sobre `--first-parent`**: este flag asegura que solo se lean los commits propios de la rama actual, excluyendo commits que vinieron de otras ramas via merge. Esto evita incluir implementaciones de otras iteraciones que no son parte del trabajo actual.

### Paso 2: Analizar mensajes de commit

Procesa los mensajes completos (subject + body) para:

1. **Clasificar tipo de cambio**: identifica el prefijo predominante o la naturaleza de los cambios
2. **Detectar acciones requeridas**: busca palabras clave (migraciones, dependencias, env vars, breaking changes)
3. **Sintetizar descripción**: convierte los mensajes en una descripción coherente en español profesional
4. **Extraer información de prueba**: identifica endpoints, parámetros o pasos mencionados en los commits

### Paso 3: Generar contenido de PR

Completa cada sección de `.github/pull_request_template.md`:

**Propósito y Contexto:**
- Explica QUÉ hace y POR QUÉ con el detalle necesario
- Basado en la síntesis de los mensajes de commit
- Tono neutral y profesional
- Usa las líneas que sean necesarias para cubrir la información relevante, sin ser excesivamente extenso pero sin omitir contexto útil

**Tipo de Cambio:**
- Marca las cajas apropiadas según el análisis del Paso 2
- Puede haber múltiples tipos si la PR incluye diferentes cambios

**Cómo probarlo (Opcional):**
- Extrae endpoints, parámetros o pasos mencionados en los commits
- Si no hay información suficiente, omite esta sección (no dejes placeholders)

**Acciones Requeridas para el Equipo:**
- Marca según palabras clave detectadas
- Especifica nombres exactos de variables de entorno si aplica
- Si no hay acciones, marca "Ninguna"

**Checklist de Verificación:**
- Incluye todos los items de la plantilla
- El equipo los marcará manualmente al revisar

### Paso 4: Generar comando de commit para squash merge

Basado en el análisis de los commits de la rama, genera el comando de commit que fusionará los cambios de la PR.

**Delega completamente las reglas de redacción al skill `create-commit`**: lee el skill antes de generar el mensaje y aplica todas sus reglas (frase nominal, minúscula, sin punto final, máximo 72 caracteres, backticks, scope, párrafos continuos, idioma español, doble `-m`, etc.).

**Nota sobre tipos permitidos**: en el contexto de squash merge de una PR, el tipo de commit se elige según la naturaleza predominante del cambio. Si el cambio es funcional (nueva capacidad, corrección de bug, mejora de rendimiento), usa `feat`, `fix` o `perf`. Si el cambio predominante es de otra naturaleza (refactorización, mantenimiento, documentación, etc.), usa el tipo apropiado (`refactor`, `chore`, `docs`, etc.). Si el cambio incluye breaking changes (cambios en endpoints, eliminación de campos, renombres de parámetros), usa el marcador `!` y el footer `BREAKING CHANGE:` según las reglas del skill `create-commit`.

**Ejemplo de flujo:**
1. Lee el skill `create-commit`
2. Determina el tipo según la naturaleza predominante del cambio (`feat`, `fix`, `perf`, `refactor`, `chore`, etc.)
3. Identifica el scope (módulo funcional dominante)
4. Redacta descripción y cuerpo siguiendo todas las reglas
5. Construye el comando con doble `-m` y comillas simples

### Paso 5: Devolver resultado

Entrega en este orden:
1. **Contenido de la PR**: markdown completo dentro de un **bloque de código fenced** (` ```markdown ... ``` `) para que sea texto plano copiable. No lo renderices como markdown en el chat; debe ir dentro del bloque de código para que al copiar-pegar en GitHub las checkboxes y el formato se preserven correctamente
2. **Comando de commit**: el comando `git commit` para squash merge, en un bloque de código separado

No agregues explicaciones adicionales fuera de estos dos elementos.

## Contrato de Salida

Al aplicar este skill:
1. Devuelve el contenido de la PR **dentro de un bloque de código fenced** (` ```markdown ... ``` `), nunca como markdown renderizado en el chat. Esto garantiza que al copiar-pegar en GitHub el texto plano se preserve correctamente, incluyendo las checkboxes
2. Todas las secciones completadas (sin comentarios placeholder)
3. Cajas marcadas apropiadamente como texto plano: `- [x]` (marcada) o `- [ ]` (desmarcada) — formato exacto con guión, espacio, corchete, contenido, corchete
4. Descripciones claras y concisas en español neutro/profesional
5. Basado ÚNICAMENTE en información de mensajes de commit
6. Listo para copiar-pegar directamente en la PR desde el bloque de código
7. **Incluye el comando de commit para squash merge** al final, en su propio bloque de código. **Delega todas las reglas al skill `create-commit`**: léelo y aplica todas sus reglas de redacción (frase nominal, minúscula, sin punto final, máximo 72 caracteres, backticks, scope del módulo funcional dominante, párrafos continuos, doble `-m`, comillas simples, idioma español). El tipo de commit se elige según la naturaleza predominante del cambio: `feat`/`fix`/`perf` para cambios funcionales, o el tipo apropiado (`refactor`, `chore`, `docs`, etc.) para otros cambios. Si hay breaking changes, aplica el marcador `!` y el footer `BREAKING CHANGE:` según las reglas del skill
