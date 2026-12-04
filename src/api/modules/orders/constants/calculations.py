from dataclasses import dataclass
from decimal import Decimal
from typing import Final


@dataclass(frozen=True)
class DecimalNumberConstants:
    """
    Reglas de dominio, límites técnicos y catálogo de errores para la entidad `DecimalNumber`.
    """

    class Limits:
        """Límites cuantitativos y restricciones técnicas para la entidad `DecimalNumber`."""

        MIN_LENGTH: int = 1
        MAX_LENGTH: int = 999
        MAX_DIGITS: int = 8
        DECIMAL_PLACES: int = 2
        MAX_VALUE: Decimal = Decimal(value="999999.99")
        MIN_VALUE: Decimal = Decimal(value="-999999.99")
        AMOUNT_MAX_DIGITS: int = 8
        AMOUNT_DECIMAL_PLACES: int = 2
        AMOUNT_MAX_VALUE: Decimal = Decimal(value="999999.99")
        AMOUNT_MIN_VALUE: Decimal = Decimal(value="0.0")
        PERCENTAGE_MAX_DIGITS: int = 5
        PERCENTAGE_DECIMAL_PLACES: int = 4
        PERCENTAGE_MAX_VALUE: Decimal = Decimal(value="2.0")
        PERCENTAGE_MIN_VALUE: Decimal = Decimal(value="0.0")

    class Docs:
        """Descripciones y metadatos de documentación OpenAPI para la entidad `DecimalNumber`."""

        DESCRIPTION: str = "Valor numérico decimal."
        LIST: str = "Lista de valores numéricos decimales."
        PERCENTAGE: str = "Porcentaje adicional para aplicar a un valor base."
        AMOUNT: str = "Monto base al que se le va a agregar un porcentaje."


DECIMAL_NUMBER_CONSTANTS: Final[DecimalNumberConstants] = DecimalNumberConstants()
