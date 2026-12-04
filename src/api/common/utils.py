from collections.abc import Iterable
from decimal import ROUND_HALF_UP, Decimal
from functools import reduce
from operator import sub

from src.api.common.constants import TAX_PERCENTAGE, TWO_DECIMAL_PLACES


class FinancialCalculationsMixin:
    """Clase que provee métodos auxiliares y cálculos matemáticos financieros."""

    @staticmethod
    def subtraction(values: Iterable[Decimal]) -> Decimal:
        """
        Resta una secuencia o iterable de objetos Decimal y redondea el resultado a dos decimales.
        """

        total = reduce(sub, values)

        return total.quantize(
            exp=TWO_DECIMAL_PLACES,
            rounding=ROUND_HALF_UP,
        )

    @staticmethod
    def sum(values: Iterable[Decimal]) -> Decimal:
        """
        Suma una secuencia o iterable de objetos Decimal y redondea el resultado a dos decimales.
        """

        total = sum(values, start=Decimal(value="0.00"))

        return total.quantize(
            exp=TWO_DECIMAL_PLACES,
            rounding=ROUND_HALF_UP,
        )

    @staticmethod
    def calculate_tax_amount(amount: Decimal) -> Decimal:
        """Calcula el monto del impuesto sobre un valor base y lo redondea a dos decimales."""

        tax_amount = amount * TAX_PERCENTAGE

        return tax_amount.quantize(
            exp=TWO_DECIMAL_PLACES,
            rounding=ROUND_HALF_UP,
        )

    @staticmethod
    def add_percentage(base_value: Decimal, percentage: Decimal) -> Decimal:
        """Aplica un porcentaje adicional a un valor base y lo redondea a dos decimales."""

        total = base_value * (Decimal(value="1") + percentage)

        return total.quantize(
            exp=TWO_DECIMAL_PLACES,
            rounding=ROUND_HALF_UP,
        )

    @staticmethod
    def calculate_price_neto(price_sale: Decimal) -> Decimal:
        """
        Calcula el precio neto de un producto a partir del precio de venta que ya contiene
        el IVA, y lo redondea a dos decimales.
        """

        raw_price_neto = price_sale / (Decimal(value="1") + TAX_PERCENTAGE)

        return raw_price_neto.quantize(
            exp=TWO_DECIMAL_PLACES,
            rounding=ROUND_HALF_UP,
        )

    @staticmethod
    def multiply(value: Decimal, multiplier: int) -> Decimal:
        """
        Multiplica un valor Decimal por un número entero y redondea el resultado a dos decimales.
        """

        total = value * multiplier

        return total.quantize(
            exp=TWO_DECIMAL_PLACES,
            rounding=ROUND_HALF_UP,
        )
