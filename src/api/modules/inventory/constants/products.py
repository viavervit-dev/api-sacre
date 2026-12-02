from dataclasses import dataclass
from decimal import Decimal
from typing import Final


@dataclass(frozen=True)
class ProductConstants:
    """Reglas de dominio, límites técnicos y catálogo de errores para la entidad `Product`."""

    class Limits:
        """Límites cuantitativos y restricciones técnicas para la entidad `Product`."""

        NAME_MAX_LENGTH: int = 60
        DESCRIPTION_SHORT_MAX_LENGTH: int = 100
        DESCRIPTION_LONG_MAX_LENGTH: int = 1000
        MAXIMUM_NUMBER_IMAGES: int = 10
        MINIMUM_NUMBER_IMAGES: int = 3
        URL_IMAGES_MAX_LENGTH: int = 2048
        PRICE_NETO_MAX_DIGITS: int = 7
        PRICE_NETO_DECIMAL_PLACES: int = 2
        PRICE_NETO_MAX_VALUE: Decimal = Decimal(value="99999.99")
        PRICE_NETO_MIN_VALUE: Decimal = Decimal(value="0.00")
        PRICE_SALE_MAX_DIGITS: int = 7
        PRICE_SALE_DECIMAL_PLACES: int = 2
        PRICE_SALE_MAX_VALUE: Decimal = Decimal(value="99999.99")
        PRICE_SALE_MIN_VALUE: Decimal = Decimal(value="0.00")
        TAX_AMOUNT_MAX_DIGITS: int = 7
        TAX_AMOUNT_DECIMAL_PLACES: int = 2
        TAX_AMOUNT_MAX_VALUE: Decimal = Decimal(value="99999.99")
        TAX_AMOUNT_MIN_VALUE: Decimal = Decimal(value="0.00")
        STOCK_MAX_VALUE: int = 10000
        STOCK_MIN_VALUE: int = 0
        STOCK_HAND_MAX_VALUE: int = 10000
        STOCK_HAND_MIN_VALUE: int = 0
        STOCK_SALE_MAX_VALUE: int = 10000
        STOCK_SALE_MIN_VALUE: int = 0

    class Docs:
        """Descripciones y metadatos de documentación OpenAPI para la entidad `Product`."""

        NAME: str = "Nombre del producto."
        CATEGORIES: str = "Lista de categorías a las que pertenece el producto."
        DESCRIPTION_SHORT: str = "Descripción corta del producto."
        DESCRIPTION_LONG: str = "Descripción larga del producto."
        IMAGES: str = "Lista de URLs de imágenes del producto."
        PRICE_NETO: str = "Precio neto del producto (sin IVA)."
        PRICE_SALE: str = "Precio de venta del producto (con IVA)."
        TAX_AMOUNT: str = "Monto total de impuestos aplicados."
        STOCK: str = "Cantidad de unidades del producto."
        STOCK_HAND: str = "Unidades reservadas temporalmente en carritos de compra activos."
        STOCK_SALE: str = "Unidades disponibles para la venta."
        STATUS: str = "Estado del producto."
        VAT_INCLUDED: str = "Indica si el precio de un producto incluye IVA."

    class Errors:
        """Catálogo de mensajes de error estandarizados para la entidad `Product`."""

        NAME_IN_USE: str = "Este nombre ya está registrado."
        URL_INVALID: str = "La URL proporcionada no es válida."
        CATEGORY_NOT_FOUND: str = "Esta categoría no existe."
        STOCK_INVALID: str = "El stock no puede ser menor al stock en reserva."
        PRODUCT_NOT_AVAILABLE: str = "El producto no se encuentra disponible."
        PRODUCT_HAS_RESERVED_STOCK: str = (
            "No se puede eliminar el producto porque actualmente tiene stock reservado."
        )


PRODUCT_CONSTANTS: Final[ProductConstants] = ProductConstants()
