from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from typing import Final


class OrderStatus(StrEnum):
    """Estados posibles de una orden de compra."""

    CREATED = "Creada"
    PENDING_PAYMENT = "Pendiente de pago"
    PAID = "Pago confirmado"
    CANCELLED = "Cancelado"

    @classmethod
    def values(cls) -> list[str]:
        """Devuelve una lista de los valores de la enumeración."""

        return [item.value for item in cls]


class OrderType(StrEnum):
    """Tipos de órdenes/transacciones disponibles."""

    PURCHASE_ORDER = "Orden de compra"
    DONATION = "Donación"
    PAYMENT_LINK = "Link de pago"
    PAYMENT_GATEWAY = "Pasarela de pago"

    @classmethod
    def values(cls) -> list[str]:
        """Devuelve una lista de los valores de la enumeración."""

        return [item.value for item in cls]


@dataclass(frozen=True)
class OrderConstants:
    """Reglas de dominio, límites técnicos y catálogo de errores para la entidad `Order`."""

    class Limits:
        """Límites cuantitativos y restricciones técnicas para la entidad `Order`."""

        ITEMS_MIN_LENGTH: int = 1
        ITEMS_MAX_LENGTH: int = 999
        TOTAL_EXCLUDING_TAXES_MAX_DIGITS: int = 7
        TOTAL_EXCLUDING_TAXES_DECIMAL_PLACES: int = 2
        TOTAL_EXCLUDING_TAXES_MAX_VALUE: Decimal = Decimal(value="99999.99")
        TOTAL_EXCLUDING_TAXES_MIN_VALUE: Decimal = Decimal(value="0.0")
        TOTAL_TAXES_MAX_DIGITS: int = 7
        TOTAL_TAXES_DECIMAL_PLACES: int = 2
        TOTAL_TAXES_MAX_VALUE: Decimal = Decimal(value="99999.99")
        TOTAL_TAXES_MIN_VALUE: Decimal = Decimal(value="0.0")
        TOTAL_MAX_DIGITS: int = 8
        TOTAL_DECIMAL_PLACES: int = 2
        TOTAL_MAX_VALUE: Decimal = Decimal(value="999999.99")
        TOTAL_MIN_VALUE: Decimal = Decimal(value="0.0")

        UNITS_PRODUCT_MAX_VALUE: int = 9999
        UNITS_PRODUCT_MIN_VALUE: int = 0
        DESCRIPTION_PRODUCT_MAX_LENGTH: int = 60
        PRICE_NETO_PRODUCT_MAX_DIGITS: int = 7
        PRICE_NETO_PRODUCT_DECIMAL_PLACES: int = 2
        PRICE_NETO_PRODUCT_MAX_VALUE: Decimal = Decimal(value="99999.99")
        PRICE_NETO_PRODUCT_MIN_VALUE: Decimal = Decimal(value="0.0")
        TOTAL_PRODUCT_MAX_DIGITS: int = 7
        TOTAL_PRODUCT_DECIMAL_PLACES: int = 2
        TOTAL_PRODUCT_MAX_VALUE: Decimal = Decimal(value="99999.99")
        TOTAL_PRODUCT_MIN_VALUE: Decimal = Decimal(value="0.0")
        TAX_AMOUNT_PRODUCT_MAX_DIGITS: int = 7
        TAX_AMOUNT_PRODUCT_DECIMAL_PLACES: int = 2
        TAX_AMOUNT_PRODUCT_MAX_VALUE: Decimal = Decimal(value="99999.99")
        TAX_AMOUNT_PRODUCT_MIN_VALUE: Decimal = Decimal(value="0.0")

    class Docs:
        """Descripciones y metadatos de documentación OpenAPI para la entidad `Order`."""

        CUSTOMER_DATA: str = "Datos del cliente de la orden/transacción."
        CUSTOMER: str = "Nombre del cliente que realiza la orden/transacción."
        ITEMS: str = "Lista de ítems (productos) que hacen parte de la orden/transacción."
        TYPE: str = "Tipo de la orden/transacción."
        IDEMPOTENCY_KEY: str = "Clave de idempotencia creada por el cliente (navegador)."
        ORDER_NUMBER: str = "Número de referencia de la orden/transacción."
        TOTAL_EXCLUDING_TAXES: str = "Valor total sin IVA de la orden/transacción."
        TOTAL_TAXES: str = "Monto total de impuestos aplicados a la orden/transacción."
        TOTAL: str = "Valor total a pagar de la orden/transacción."
        STATUS: str = "Estado actual de la orden/transacción."
        STATUS_HISTORY: str = "Registro cronológico de cambios de estado de la orden/transacción."

        UNITS_PRODUCT: str = "Cantidad de unidades del producto."
        DESCRIPTION_PRODUCT: str = "Nombre del producto."
        PRICE_NETO_PRODUCT: str = "Precio neto del producto (sin IVA)."
        TOTAL_PRODUCT: str = "Valor total de un ítem de la orden/transacción (sin IVA)."
        TAX_AMOUNT_PRODUCT: str = "Total de impuestos aplicados a un ítem de la orden/transacción."

    class Errors:
        """Catálogo de mensajes de error estandarizados para la entidad `Order`."""

        IDEMPOTENCY_KEY_EXISTS: str = "Esta clave de idempotencia ya está registrado."
        PRODUCT_NOT_FOUND: str = "El producto no existe."
        DESCRIPTION_MISMATCH: str = (
            "El nombre del producto no coincide con el registro en la base de datos."
        )
        PRICE_NETO_MISMATCH: str = (
            "El precio neto no coincide con el registro en la base de datos."
        )
        SUBTOTAL_INVALID: str = (
            "El subtotal no coincide con la suma del subtotal de los productos."
        )
        UNITS_INVALID: str = (
            "Las unidades no coinciden con la suma de las unidades de los productos."
        )
        TOTAL_INVALID: str = (
            "El total de la orden no coincide con la suma del total de los productos."
        )
        TOTAL_PRODUCT_INVALID: str = (
            "El total del producto no coincide con el cálculo: unidades × precio neto."
        )
        TAX_AMOUNT_INVALID: str = (
            "El monto de impuestos no coincide con la suma de los impuestos de los productos."
        )
        TAX_AMOUNT_PRODUCT_INVALID: str = (
            "El impuesto del producto no coincide con el cálculo aplicado a su subtotal."
        )


ORDER_CONSTANTS: Final[OrderConstants] = OrderConstants()
