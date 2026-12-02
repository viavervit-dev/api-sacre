from datetime import datetime
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field

from src.api.common.exceptions import DTOValidationErrorMessages
from src.api.modules.inventory.constants.categories import CATEGORY_CONSTANTS
from src.api.modules.inventory.constants.products import PRODUCT_CONSTANTS
from src.api.modules.inventory.constants.wholesaler_product import WHOLESALER_PRODUCT_CONSTANTS

# Constantes para validaciones
CATEGORY_NAME_MAX_LENGTH = CATEGORY_CONSTANTS.Limits.NAME_MAX_LENGTH
URL_IMAGES_MAX_LENGTH = PRODUCT_CONSTANTS.Limits.URL_IMAGES_MAX_LENGTH


class CreateWholesalerProductDTO(BaseModel):
    """Esquema de entrada para validar los datos de un nuevo producto para un cliente mayorista."""

    name: str = Field(
        max_length=WHOLESALER_PRODUCT_CONSTANTS.Limits.NAME_MAX_LENGTH,
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.NAME,
        examples=["Rosario de madera"],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
                WHOLESALER_PRODUCT_CONSTANTS.Errors.NAME_IN_USE,
            ]
        },
    )
    categories: list[Annotated[str, Field(max_length=CATEGORY_NAME_MAX_LENGTH)]] = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.CATEGORIES,
        examples=[["Rosarios", "Madera"]],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
                WHOLESALER_PRODUCT_CONSTANTS.Errors.CATEGORY_NOT_FOUND,
            ]
        },
    )
    description_short: str = Field(
        max_length=WHOLESALER_PRODUCT_CONSTANTS.Limits.DESCRIPTION_SHORT_MAX_LENGTH,
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_SHORT,
        examples=["Rosario hecho a mano con cuentas de madera."],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
            ]
        },
    )
    description_long: str = Field(
        max_length=WHOLESALER_PRODUCT_CONSTANTS.Limits.DESCRIPTION_LONG_MAX_LENGTH,
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG,
        examples=[
            "Este rosario está fabricado a mano utilizando madera de alta calidad, ideal para "
            "orar en el día a día. Cuenta con un diseño elegante y tradicional."
        ],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
            ]
        },
    )
    price_sale: Decimal = Field(
        ge=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_SALE_MIN_VALUE,
        le=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_SALE_MAX_VALUE,
        max_digits=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_SALE_MAX_DIGITS,
        decimal_places=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_SALE_DECIMAL_PLACES,
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.PRICE_SALE,
        examples=[Decimal("10.50")],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN_EQUAL,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.DECIMAL_MAX_PLACES,
                DTOValidationErrorMessages.DECIMAL_MAX_DIGITS,
            ]
        },
    )
    discount: Decimal = Field(
        ge=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_MIN_VALUE,
        le=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_MAX_VALUE,
        max_digits=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_MAX_DIGITS,
        decimal_places=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_DECIMAL_PLACES,
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DISCOUNT,
        examples=[Decimal(value="0.15")],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN_EQUAL,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.DECIMAL_MAX_PLACES,
                DTOValidationErrorMessages.DECIMAL_MAX_DIGITS,
            ]
        },
    )
    vat_included: bool = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.VAT_INCLUDED,
        examples=[True, False],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.BOOL_TYPE,
                DTOValidationErrorMessages.BOOL_PARSING,
            ]
        },
    )


class UpdateWholesalerProductDTO(BaseModel):
    """
    Esquema de entrada para validar los datos a actualizar de un producto existente de un
    cliente mayorista.
    """

    name: str | None = Field(
        max_length=WHOLESALER_PRODUCT_CONSTANTS.Limits.NAME_MAX_LENGTH,
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.NAME,
        examples=["Rosario de madera"],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.VALUE_ERROR,
                WHOLESALER_PRODUCT_CONSTANTS.Errors.NAME_IN_USE,
            ]
        },
        default=None,
    )
    categories: list[Annotated[str, Field(max_length=CATEGORY_NAME_MAX_LENGTH)]] | None = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.CATEGORIES,
        examples=[["Rosarios", "Madera"]],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.VALUE_ERROR,
                WHOLESALER_PRODUCT_CONSTANTS.Errors.CATEGORY_NOT_FOUND,
            ]
        },
        default=None,
    )
    description_short: str | None = Field(
        max_length=WHOLESALER_PRODUCT_CONSTANTS.Limits.DESCRIPTION_SHORT_MAX_LENGTH,
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_SHORT,
        examples=["Rosario hecho a mano con cuentas de madera."],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.VALUE_ERROR,
            ]
        },
        default=None,
    )
    description_long: str | None = Field(
        max_length=WHOLESALER_PRODUCT_CONSTANTS.Limits.DESCRIPTION_LONG_MAX_LENGTH,
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG,
        examples=[
            "Este rosario está fabricado a mano utilizando madera de alta calidad, ideal para "
            "orar en el día a día. Cuenta con un diseño elegante y tradicional."
        ],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.VALUE_ERROR,
            ]
        },
        default=None,
    )
    price_sale: Decimal | None = Field(
        ge=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_SALE_MIN_VALUE,
        le=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_SALE_MAX_VALUE,
        max_digits=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_SALE_MAX_DIGITS,
        decimal_places=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_SALE_DECIMAL_PLACES,
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.PRICE_SALE,
        examples=[Decimal("10.50")],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN_EQUAL,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.DECIMAL_MAX_PLACES,
                DTOValidationErrorMessages.DECIMAL_MAX_DIGITS,
            ]
        },
        default=None,
    )
    discount: Decimal | None = Field(
        ge=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_MIN_VALUE,
        le=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_MAX_VALUE,
        max_digits=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_MAX_DIGITS,
        decimal_places=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_DECIMAL_PLACES,
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DISCOUNT,
        examples=[Decimal(value="0.15")],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN_EQUAL,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
                DTOValidationErrorMessages.DECIMAL_MAX_PLACES,
                DTOValidationErrorMessages.DECIMAL_MAX_DIGITS,
            ]
        },
        default=None,
    )
    vat_included: bool | None = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.VAT_INCLUDED,
        examples=[True, False],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.BOOL_TYPE,
                DTOValidationErrorMessages.BOOL_PARSING,
            ]
        },
        default=None,
    )


class WholesalerProductAdminDTO(BaseModel):
    """
    Esquema de salida con el detalle de un producto de clientes mayoristas para administradores.
    """

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    name: str = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.NAME,
        examples=["Rosario de madera"],
    )
    categories: list[str] = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.CATEGORIES,
        examples=[["Rosarios", "Madera"]],
    )
    description_long: str = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG,
        examples=[
            "Este rosario está fabricado a mano utilizando madera de alta calidad, ideal para "
            "orar en el día a día. Cuenta con un diseño elegante y tradicional."
        ],
    )
    price_neto: Decimal = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.PRICE_NETO,
        examples=[Decimal(value="10.50")],
    )
    price_sale: Decimal = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.PRICE_SALE,
        examples=[Decimal(value="10.50")],
    )
    discount: Decimal = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DISCOUNT,
        examples=[Decimal(value="0.15")],
    )
    tax_amount: Decimal = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.TAX_AMOUNT,
        examples=[Decimal(value="0.16")],
    )
    discount_amount: Decimal = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DISCOUNT_AMOUNT,
        examples=[Decimal(value="0.16")],
    )
    status: bool = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.STATUS,
        examples=[True, False],
    )
    vat_included: bool = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.VAT_INCLUDED,
        examples=[True, False],
    )
    created_at: datetime = Field(
        description="Fecha y hora de creación del producto.",
        examples=["2026-10-24T17:25:41.776689+00:00"],
    )


class WholesalerProductSummaryDTO(BaseModel):
    """Esquema de salida con la información resumida de un producto de cliente mayorista."""

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    name: str = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.NAME,
        examples=["Rosario de madera"],
    )
    categories: list[str] = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.CATEGORIES,
        examples=[["Rosarios", "Madera"]],
    )
    description_short: str = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_SHORT,
        examples=["Rosario hecho a mano con cuentas de madera."],
    )
    price_sale: Decimal = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.PRICE_SALE,
        examples=[Decimal(value="10.50")],
    )
    status: bool = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.STATUS,
        examples=[True, False],
    )
    vat_included: bool = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.VAT_INCLUDED,
        examples=[True, False],
    )
