from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True, slots=True)
class WholesalerProductConstants:
    """
    Reglas de dominio, límites técnicos y catálogo de errores para la entidad `WholesalerProduct`.
    """

    class Limits:
        """Límites cuantitativos y restricciones técnicas para la entidad `WholesalerProduct`."""

        NAME_MAX_LENGTH: int = 60
        DESCRIPTION_SHORT_MAX_LENGTH: int = 100
        DESCRIPTION_LONG_MAX_LENGTH: int = 1000

    class Docs:
        """
        Descripciones y metadatos de documentación OpenAPI para la entidad `WholesalerProduct`.
        """

        NAME_DESCRIPTION: str = "Nombre del producto."
        CATEGORIES_DESCRIPTION: str = "Lista de categorías a las que pertenece el producto."
        DESCRIPTION_SHORT_DESCRIPTION: str = "Descripción corta del producto."
        DESCRIPTION_LONG_DESCRIPTION: str = "Descripción larga del producto."
        STATUS_DESCRIPTION: str = "Estado del producto."
        EXCLUSIVE_DESCRIPTION: str = (
            "Determina si el producto pertenece al catálogo público de productos."
        )

    class Errors:
        """Catálogo de mensajes de error estandarizados para la entidad `WholesalerProduct`."""

        NAME_IN_USE: str = "Este nombre ya está registrado."
        CATEGORY_NOT_FOUND: str = "Esta categoría no existe."
        WHOLESALER_NOT_FOUND: str = "El cliente mayorista no existe."


WHOLESALER_PRODUCT_CONSTANTS: Final[WholesalerProductConstants] = WholesalerProductConstants()
