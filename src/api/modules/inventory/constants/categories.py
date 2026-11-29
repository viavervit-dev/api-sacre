from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True, slots=True)
class CategoryConstants:
    """Reglas de dominio, límites técnicos y catálogo de errores para la entidad `Category`."""

    class Limits:
        """Límites cuantitativos y restricciones técnicas para la entidad `Category`."""

        NAME_MAX_LENGTH: int = 50
        DESCRIPTION_MAX_LENGTH: int = 1000

    class Docs:
        """Descripciones y metadatos de documentación OpenAPI para la entidad `Category`."""

        NAME_DESCRIPTION: str = "Nombre de la categoria."
        DESCRIPTION_DESCRIPTION: str = "Descripción de la categoria."
        STATUS_DESCRIPTION: str = "Estado de la categoria."

    class Errors:
        """Catálogo de mensajes de error estandarizados para la entidad `Category`."""

        NAME_IN_USE: str = "Este nombre ya está registrado."
        CATEGORY_HAS_DEPENDENCIES: str = (
            "No se puede eliminar la categoría porque tiene productos asociados."
        )


CATEGORY_CONSTANTS: Final[CategoryConstants] = CategoryConstants()
