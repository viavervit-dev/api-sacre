from dataclasses import dataclass
from decimal import Decimal
from typing import Final


@dataclass(frozen=True)
class WholesalerProductConstants:
    """
    Reglas de dominio, límites técnicos y catálogo de errores para la entidad `WholesalerProduct`.
    """

    class Limits:
        """Límites cuantitativos y restricciones técnicas para la entidad `WholesalerProduct`."""

        NAME_MAX_LENGTH: int = 60
        DESCRIPTION_SHORT_MAX_LENGTH: int = 100
        DESCRIPTION_LONG_MAX_LENGTH: int = 1000
        PRICE_NETO_MAX_DIGITS: int = 7
        PRICE_NETO_DECIMAL_PLACES: int = 2
        PRICE_NETO_MAX_VALUE: Decimal = Decimal(value="99999.99")
        PRICE_NETO_MIN_VALUE: Decimal = Decimal(value="0.00")
        PRICE_SALE_MAX_DIGITS: int = 7
        PRICE_SALE_DECIMAL_PLACES: int = 2
        PRICE_SALE_MAX_VALUE: Decimal = Decimal(value="99999.99")
        PRICE_SALE_MIN_VALUE: Decimal = Decimal(value="0.00")
        DISCOUNT_MAX_DIGITS: int = 5
        DISCOUNT_DECIMAL_PLACES: int = 4
        DISCOUNT_MAX_VALUE: Decimal = Decimal(value="0.99")
        DISCOUNT_MIN_VALUE: Decimal = Decimal(value="0.0")
        TAX_AMOUNT_MAX_DIGITS: int = 7
        TAX_AMOUNT_DECIMAL_PLACES: int = 2
        TAX_AMOUNT_MAX_VALUE: Decimal = Decimal(value="99999.99")
        TAX_AMOUNT_MIN_VALUE: Decimal = Decimal(value="0.0")
        DISCOUNT_AMOUNT_MAX_DIGITS: int = 7
        DISCOUNT_AMOUNT_DECIMAL_PLACES: int = 2
        DISCOUNT_AMOUNT_MAX_VALUE: Decimal = Decimal(value="99999.99")
        DISCOUNT_AMOUNT_MIN_VALUE: Decimal = Decimal(value="0.0")

    class Docs:
        """
        Descripciones y metadatos de documentación OpenAPI para la entidad `WholesalerProduct`.
        """

        NAME: str = "Nombre del producto."
        CATEGORIES: str = "Lista de categorías a las que pertenece el producto."
        DESCRIPTION_SHORT: str = "Descripción corta del producto."
        DESCRIPTION_LONG: str = "Descripción larga del producto."
        STATUS: str = "Estado del producto."
        PRICE_NETO: str = "Precio neto del producto (sin IVA)."
        PRICE_SALE: str = "Precio de venta del producto (con IVA)."
        DISCOUNT: str = "Monto de descuento aplicado."
        TAX_AMOUNT: str = "Monto total de impuestos aplicados."
        DISCOUNT_AMOUNT: str = "Monto de descuento aplicado."
        VAT_INCLUDED: str = "Indica si el precio de un producto incluye IVA."

    class Errors:
        """Catálogo de mensajes de error estandarizados para la entidad `WholesalerProduct`."""

        NAME_IN_USE: str = "Este nombre ya está registrado."
        CATEGORY_NOT_FOUND: str = "Esta categoría no existe."
        WHOLESALER_NOT_FOUND: str = "El cliente mayorista no existe."


WHOLESALER_PRODUCT_CONSTANTS: Final[WholesalerProductConstants] = WholesalerProductConstants()
