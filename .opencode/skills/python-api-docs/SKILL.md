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
- Crees o modifiques DTOs, modelos, servicios, routers o repositorios
- El usuario pida documentar código o agregar docstrings
- Revises código y encuentres clases/funciones sin documentación
- Trabajes en módulos del dominio (inventory, auth, etc.)

NO apliques este skill para:
- Scripts temporales o de migración
- Tests unitarios (documenta solo el qué, no el cómo)
- Configuraciones o constantes simples

## Hard Rules

1. **Idioma**: Toda la documentación en español neutro/profesional
2. **Formato**: Usa Markdown dentro de docstrings para estructura
3. **Longitud**: Sé conciso pero completo; evita obviedades
4. **DTOs/Pydantic**: Crítico para OpenAPI — documenta cada campo y su propósito
5. **Consistencia**: Sigue los patrones existentes en el proyecto

## Decision Gates

| Tipo | Acción |
|------|--------|
| DTO/Pydantic Model | Documenta clase + cada campo con tipo, descripción y ejemplos |
| SQLAlchemy Model | Documenta clase + columnas + relaciones + métodos personalizados |
| Service | Documenta clase + cada método público con Args, Returns, Raises |
| Router/Endpoint | Documenta función con Requisitos, Flujo, Errores posibles |
| Repository | Documenta clase + métodos públicos con Args, Returns |
| Función helper | Documenta solo si es pública o compleja (>10 líneas) |

## Execution Steps

### 1. DTOs y Modelos Pydantic

```python
class CreateCategoryDTO(BaseModel):
    """Esquema de entrada para validar los datos de una nueva categoría."""
    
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
- Cada campo: descripción clara en `Field(description=...)`
- Incluye `examples` para OpenAPI
- Las restricciones (`max_length`, `gt`, `le`, etc.) y `json_schema_extra` documentan validaciones automáticamente

### 2. Modelos SQLAlchemy

```python
class Category(Base):
    """Modelo de dominio para categorías de productos.
    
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
        """Representación string del objeto para debugging."""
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
    """Servicio de dominio para operaciones con categorías.
    
    Encapsula lógica de negocio, validaciones y persistencia.
    Coordina con repositorios para acceso a datos.
    """
    
    def __init__(self, repository: CategoryRepository):
        """Inicializa el servicio con su repositorio dependiente.
        
        Args:
            repository: Repositorio para operaciones CRUD de categorías.
        """
        self.repository = repository
    
    async def create(self, data: CreateCategoryDTO) -> Category:
        """Crea una nueva categoría validando unicidad de nombre.
        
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
- Docstring de clase: responsabilidad del servicio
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
    """Crea una nueva categoría de productos.
    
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
    """Repositorio para operaciones de persistencia de categorías.
    
    Abstrae el acceso a la base de datos usando SQLAlchemy async.
    """
    
    def __init__(self, session: AsyncSession):
        """Inicializa el repositorio con sesión de base de datos.
        
        Args:
            session: Sesión asíncrona de SQLAlchemy.
        """
        self.session = session
    
    async def create(self, data: CreateCategoryDTO) -> Category:
        """Persiste una nueva categoría en la base de datos.
        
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
- Docstring de clase: tecnología de persistencia usada
- Métodos: Args, Returns (no Raises, deja que el servicio maneje errores)
- Sé conciso, el repositorio es una capa delgada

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
