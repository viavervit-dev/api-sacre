---
name: python-api-docs
description: "Trigger: documentar, docstring, documentación, comentar código, Python docs, FastAPI docs. Estandariza documentación de DTOs, modelos, servicios, routers y repositorios en APIs FastAPI."
license: Apache-2.0
metadata:
  author: "theasintota"
  version: "1.0"
---

# Python API Documentation Standard

## Activation Contract

Aplica este skill cuando:
- El usuario pida **documentar código** (agregar docstrings a componentes sin documentación)
- El usuario pida **mejorar documentación existente** (refinar docstrings actuales)
- El usuario mencione términos como: "documentar", "docstrings", "comentar código", "agregar documentación", "mejorar documentación"
- Crees o modifiques componentes del dominio y necesites documentarlos

**No importa el tipo de componente**: DTOs, modelos, servicios, dependencias, repositorios, routers, funciones helper, clases, etc. Si el objetivo es documentar (agregar o mejorar), activa este skill.

NO apliques este skill para:
- Scripts temporales o de migración
- Tests unitarios (documenta solo el qué, no el cómo)
- Configuraciones o constantes simples
- Refactorización de lógica sin changes en documentación

## Hard Rules

Reglas que aplican a **todos los tipos de componentes**, sin excepción.

1. **Idioma**: Toda la documentación en español neutro/profesional
2. **Qué, no cómo**: Describe el propósito y comportamiento observable, no la implementación interna. El código explica el cómo; el docstring explica el por qué y el para qué
3. **Concisión proporcional**: Documentación proporcional a la complejidad del componente. Ni sobre-documentar (ruido en code trivial) ni sub-documentar (falta contexto en code complejo)
4. **Evita obviedades**: No repitas lo que la firma ya comunica. Si el parámetro se llama `user_repo` y es tipo `UserRepository`, no digas "el repositorio de usuarios". Si hay algo que decir, que aporte valor. Aplica también a `Returns`: si el tipo de retorno es simple y autoexplicativo (`-> User`, `-> Category`, `-> bool`), no agregues la sección `Returns`. Solo documéntala cuando el retorno sea complejo o no obvio: tuplas (`-> tuple[str, str]`), diccionarios con estructura específica, uniones ambiguas (`-> User | None` donde importa explicar cuándo es `None`), etc.
5. **Excepciones exhaustivas**: Si documentas `Raises`, lista TODAS las excepciones que puede lanzar, no solo las más obvias
6. **Markdown para estructura**: Usa headings (`###`), listas y énfasis (`**bold**`) cuando mejore la legibilidad, especialmente en docstrings largos
7. **`__init__` sin docstring**: NUNCA agregues docstring a `__init__`. Los parámetros se documentan en el docstring de clase o se sobreentienden por la firma. Comentarios inline solo si hay lógica de inicialización no trivial (transformaciones, validaciones, configuración)
8. **Formato de docstring**: Si el docstring cabe en una sola línea, todo en una línea: `"""Descripción corta."""`. Si requiere más de una línea, el contenido inicia en la línea siguiente a las comillas de apertura, indentado al nivel del código

**Una línea** (cabe en una línea):
```python
def some_function():
    """Descripción corta y precisa del propósito."""
```

**Multi-línea** (no cabe en una línea):
```python
def some_function():
    """
    Descripción del propósito que requiere más espacio.

    Args:
        param: Descripción del parámetro.
    """
```

**Incorrecto** (multi-línea sin salto inicial):
```python
def some_function():
    """Descripción que ya no cabe en una línea pero
    pegó el texto a las comillas.

    Args:
        param: Descripción del parámetro.
    """
```

# Tipos de Componentes y sus Reglas de Documentación

Cada tipo de componente tiene reglas específicas de documentación. Identifica el tipo antes de documentar.

| Tipo | Patrón | Ejemplo |
|------|--------|---------|
| DTO/Pydantic Model | Docstring de clase + `Field(description=..., examples=...)` | Ver sección 1 |
| SQLAlchemy Model | Docstring de clase + `comment` en columnas + relaciones | Ver sección 2 |
| Servicio | Docstring de clase + métodos públicos con Args, Returns, Raises | Ver sección 3 |
| Router/Endpoint | Docstring con Requisitos, Flujo, Errores posibles | Ver sección 4 |
| Repositorio | Docstring de clase + métodos públicos con Args, Returns | Ver sección 5 |
| Dependencia FastAPI | 1-2 líneas describiendo qué provee, sin Args/Returns | Ver sección 6 |
| Función helper | Solo si es pública o compleja (>10 líneas) | Ver sección 7 |
| **Otro/No clasificado** | **Solo Hard Rules** — si no encaja en ningún tipo, las reglas globales son suficientes | — |

> **Fallback**: Si el componente no encaja en ninguno de los tipos anteriores (validadores, middlewares, excepciones, decoradores, utilidades, etc.), documenta aplicando únicamente las **Hard Rules**. No inventes patrones ni secciones; un docstring conciso que describa el propósito (qué, no cómo) es suficiente.

## Execution Steps

### 1. DTOs y Modelos Pydantic

```python
class CreateCategoryDTO(BaseModel):
    """
    Esquema de entrada para validar los datos de una nueva categoría.
    """
    
    name: str = Field(
        max_length=50,
        description="Nombre único de la categoría. Debe ser distintivo y conciso.",
        examples=["Rosarios", "Medallas"],
    )
    description: str = Field(
        max_length=500,
        description="Descripción detallada de la categoría y sus productos.",
        examples=["Colección de rosarios artesanales..."],
    )
```

**Reglas específicas**:
- **Docstring de clase**: enfócate en el PROPÓSITO del DTO, NO menciones validaciones específicas (ya aparecen en OpenAPI)
- **Patrón para entrada**: `"""Esquema de entrada para validar [qué valida]."""`
- **Patrón para salida**: `"""Esquema de salida con [qué contiene]."""`
- **Campos críticos para OpenAPI**: documenta cada campo con `Field(description=...)` claro y conciso. Incluye `examples` para documentación interactiva
- Las restricciones (`max_length`, `gt`, `le`, etc.) y `json_schema_extra` documentan validaciones automáticamente

### 2. Modelos SQLAlchemy

```python
class Category(Base):
    """
    Modelo de dominio para categorías de productos.
    
    Representa una agrupación lógica de productos con estado activo/inactivo.
    Mantiene integridad referencial con productos asociados.
    """
    
    __tablename__ = "categories"
    
    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
        comment="Identificador único (UUID v4)",
    )
    name: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        comment="Nombre único de la categoría",
    )
    
    # Relaciones
    products: Mapped[list["Product"]] = relationship(
        back_populates="category",
        lazy="selectin",
        doc="Productos asociados a esta categoría",
    )
    
    def __repr__(self) -> str:
        """
        Representación string del objeto para debugging.
        """
        return f"<Category(id={self.id}, name={self.name})>"
```

**Reglas específicas**:
- Docstring de clase: propósito del modelo en el dominio
- Cada columna: `comment` para documentación de BD
- Relaciones: documenta `lazy`, `back_populates`, cascadas
- Métodos mágicos: documenta solo `__repr__`, `__str__` si son complejos

### 3. Servicios

```python
class CategoryService:
    """
    Servicio de dominio para operaciones con categorías.
    
    Encapsula lógica de negocio, validaciones y persistencia.
    Coordina con repositorios para acceso a datos.
    """
    
    def __init__(self, repository: CategoryRepository):
        self.repository = repository
    
    async def create(self, data: CreateCategoryDTO) -> Category:
        """
        Crea una nueva categoría validando unicidad de nombre.
        
        Args:
            data: DTO con datos validados de la categoría.
            
        Returns:
            Category: Instancia persistida con ID asignado.
            
        Raises:
            ConflictError: Si ya existe una categoría con el mismo nombre.
            DatabaseError: Si falla la persistencia.
        """
        # Validación de negocio
        if await self.repository.exists_by_name(data.name):
            raise ConflictError("Ya existe una categoría con ese nombre")
        
        return await self.repository.create(data)
```

**Reglas específicas**:
- Docstring de clase: responsabilidad del servicio (aquí se documentan los parámetros de `__init__` si es necesario)
- `__init__`: sin docstring (ver Hard Rule #6)
- Métodos públicos: Args, Returns, Raises (estilo Google)
- Métodos privados: documenta solo si son complejos
- Excepciones: lista TODAS las que puede lanzar

### 4. Routers/Endpoints

```python
@router.post("/category/")
async def create_category(
    user: Annotated[User, Depends(require_admin)],
    data: CreateCategoryDTO,
    service: CreateServiceDep,
) -> Response[ReadCategoryPrivateDTO]:
    """
    Crea una nueva categoría de productos.
    
    Ejecuta validaciones sintácticas y comprobaciones de unicidad para prevenir duplicados.
    
    ### Requisitos de Acceso
    - **Rol requerido:** Administrador (`admin`)
    - **Permiso requerido:** `categories.create`
    - **Autenticación:** Cookies obligatorias `access_token` y `refresh_token`
    
    ### Flujo de Ejecución
    1. **Autenticación y Autorización:** Valida tokens JWT y permisos
    2. **Validación Sintáctica:** Pydantic valida el DTO de entrada
    3. **Validación de Reglas de Negocio:** Verifica unicidad de nombre en BD
    4. **Persistencia:** Guarda el registro con status=False por defecto
    
    ### Posibles Errores
    - 400: DTO inválido o nombre duplicado
    - 401: Tokens faltantes o expirados
    - 403: Usuario sin permisos suficientes
    - 503: Base de datos no disponible
    """
    category = await service.create(data=data)
    return Response(success=True, data=category)
```

**Reglas específicas**:
- Sigue el patrón existente en el proyecto (ya muy bueno)
- Secciones: Requisitos, Flujo, Errores
- Markdown para estructura visual
- Sé específico sobre códigos HTTP y condiciones

### 5. Repositorios

```python
class CategoryRepository:
    """
    Repositorio para operaciones de persistencia de categorías.
    
    Abstrae el acceso a la base de datos usando SQLAlchemy async.
    """
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, data: CreateCategoryDTO) -> Category:
        """
        Persiste una nueva categoría en la base de datos.
        
        Args:
            data: DTO con datos de la categoría.
            
        Returns:
            Category: Instancia persistida con ID generado.
        """
        category = Category(**data.model_dump())
        self.session.add(category)
        await self.session.commit()
        await self.session.refresh(category)
        return category
```

**Reglas específicas**:
- Docstring de clase: tecnología de persistencia usada (aquí se documentan los parámetros de `__init__` si es necesario)
- `__init__`: sin docstring (ver Hard Rule #6)
- Métodos: Args, Returns (no Raises, deja que el servicio maneje errores)
- Sé conciso, el repositorio es una capa delgada

### 6. Dependencias FastAPI

```python
def customer_repository(db: DBSessionDep) -> CustomerRepository:
    """Dependencia que provee el repositorio para gestionar clientes."""

    return CustomerRepository(db=db)


CustomerRepositoryDep = Annotated[CustomerRepository, Depends(customer_repository)]


def create_service(
    user_repo: UserRepositoryDep,
    customer_repo: CustomerRepositoryDep,
) -> CreateService:
    """Dependencia que provee el servicio encargado de registrar nuevos clientes."""

    return CreateService(user_repo=user_repo, customer_repo=customer_repo)


CreateServiceDep = Annotated[CreateService, Depends(create_service)]
```

**Reglas específicas**:
- **1-2 líneas máximo**: las dependencias son factories triviales
- **Patrón**: `"Dependencia que provee [qué provee]."` o `"Dependencia que [qué hace]."`
- **NO incluyas**: Args, Returns, Raises, Note, Example
- **Razón**: el tipo de retorno y parámetros ya están en la firma; la lógica es trivial (`return Service(repo=repo)`)
- **Type aliases**: comentario opcional de 1 línea explicando su propósito
- **Consistencia**: sigue el patrón establecido en el proyecto (ver `users/dependencies/customers.py`)

**Ejemplos correctos**:
```python
# ✓ Correcto: corto y preciso
def authenticate_admin_service(user_repo: UserRepositoryDep) -> AuthenticateAdminService:
    """Dependencia que provee el servicio encargado de autenticar administradores."""

# ✓ Correcto: describe el comportamiento clave
async def get_user(tokens: TokensDep, user_repo: UserRepositoryDep) -> User:
    """Dependencia que resuelve el usuario autenticado a partir del token JWT,
    validando existencia en base de datos y versión de sesión activa."""

# ✗ Incorrecto: sobre-documentación para una factory trivial
def logout_service(user_repo: UserRepositoryDep) -> LogoutService:
    """
    Provee una instancia del servicio de cierre de sesión.
    
    Este servicio encapsula la lógica de invalidación de sesión: incrementa la versión
    de sesión del usuario en la base de datos...
    
    Args:
        user_repo: Repositorio de usuarios inyectado automáticamente por FastAPI.
    
    Returns:
        LogoutService: Instancia del servicio lista para ejecutar...
    """
```

### 7. Funciones Helper

```python
def format_currency(amount: Decimal, currency: str = "USD") -> str:
    """
    Formatea un monto monetario con símbolo de moneda y separadores de miles.
    
    Args:
        amount: Monto a formatear.
        currency: Código ISO de moneda (default: USD).
        
    Returns:
        str: Monto formateado (ej: "$1,234.56").
    """
    # Implementación...
```

**Reglas específicas**:
- Documenta solo si es **pública** (usada por otros módulos) o **compleja** (>10 líneas)
- Funciones internas simples: no requieren docstring
- Si documentas: Args, Returns, Raises (estilo Google)

## Output Contract

Al aplicar este skill:
1. Agrega docstrings completos a clases y métodos públicos
2. Usa Markdown para estructura cuando ayude la legibilidad
3. Documenta en español neutro/profesional
4. Incluye Args, Returns, Raises donde aplique
5. Para DTOs: prioriza `description` y `examples` en campos

## References

- FastAPI docs: https://fastapi.tiangolo.com/
- Pydantic docs: https://docs.pydantic.dev/
- Google Python Style Guide: https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings
