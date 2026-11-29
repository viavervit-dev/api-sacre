from dataclasses import dataclass
from decimal import Decimal
from typing import Final


@dataclass(frozen=True, slots=True)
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
        PROFIT_MARGIN_MAX_DIGITS: int = 5
        PROFIT_MARGIN_DECIMAL_PLACES: int = 4
        PROFIT_MARGIN_MAX_VALUE: Decimal = Decimal(value="2.0000")
        PROFIT_MARGIN_MIN_VALUE: Decimal = Decimal(value="0.0000")
        TAX_AMOUNT_MAX_DIGITS: int = 7
        TAX_AMOUNT_DECIMAL_PLACES: int = 2
        TAX_AMOUNT_MAX_VALUE: Decimal = Decimal(value="99999.99")
        TAX_AMOUNT_MIN_VALUE: Decimal = Decimal(value="0.00")
        STOCK_TOTAL_MAX_VALUE: int = 10000
        STOCK_TOTAL_MIN_VALUE: int = 0
        STOCK_HAND_MAX_VALUE: int = 10000
        STOCK_HAND_MIN_VALUE: int = 0
        STOCK_SALE_MAX_VALUE: int = 10000
        STOCK_SALE_MIN_VALUE: int = 0

    class Docs:
        """Descripciones y metadatos de documentación OpenAPI para la entidad `Product`."""

        NAME_DESCRIPTION: str = "Nombre del producto."
        CATEGORIES_DESCRIPTION: str = "Lista de categorías a las que pertenece el producto."
        DESCRIPTION_SHORT_DESCRIPTION: str = "Descripción corta del producto."
        DESCRIPTION_LONG_DESCRIPTION: str = "Descripción larga del producto."
        IMAGES_DESCRIPTION: str = "Lista de URLs de imágenes del producto."
        PRICE_NETO_DESCRIPTION: str = "Precio neto del producto."
        PRICE_SALE_DESCRIPTION: str = "Precio de venta del producto."
        PROFIT_MARGIN_DESCRIPTION: str = "Margen de ganancia aplicado al producto."
        TAX_AMOUNT_DESCRIPTION: str = "Total de impuestos aplicados."
        STOCK_TOTAL_DESCRIPTION: str = "Cantidad total de unidades existentes."
        STOCK_HAND_DESCRIPTION: str = (
            "Unidades reservadas temporalmente en carritos de compra activos."
        )
        STOCK_SALE_DESCRIPTION: str = "Unidades disponibles para la venta."
        STATUS_DESCRIPTION: str = "Estado del producto."
        EXCLUSIVE_DESCRIPTION: str = (
            "Determina si el producto pertenece al catálogo público de productos.."
        )
        WHOLESALER_ID_DESCRIPTION: str = "ID del cliente mayorista al que se le vende el producto."

    class Errors:
        """Catálogo de mensajes de error estandarizados para la entidad `Product`."""

        NAME_IN_USE: str = "Este nombre ya está registrado."
        URL_INVALID: str = "La URL proporcionada no es válida."
        CATEGORY_NOT_FOUND: str = "Esta categoría no existe."
        STOCK_TOTAL_INVALID: str = "El stock total no puede ser menor al stock en reserva."
        PRODUCT_NOT_AVAILABLE: str = "El producto no se encuentra disponible."
        PRODUCT_HAS_RESERVED_STOCK: str = (
            "No se puede eliminar el producto porque actualmente tiene stock reservado."
        )


PRODUCT_CONSTANTS: Final[ProductConstants] = ProductConstants()
