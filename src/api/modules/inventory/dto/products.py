from datetime import datetime
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field

from src.api.common.exceptions import DTOValidationErrorMessages
from src.api.modules.inventory.constants.categories import CATEGORY_CONSTANTS
from src.api.modules.inventory.constants.products import PRODUCT_CONSTANTS

# Constantes para validaciones
CATEGORY_NAME_MAX_LENGTH = CATEGORY_CONSTANTS.Limits.NAME_MAX_LENGTH
URL_IMAGES_MAX_LENGTH = PRODUCT_CONSTANTS.Limits.URL_IMAGES_MAX_LENGTH


class CreateProductDTO(BaseModel):
    """Esquema de entrada para validar los datos de un nuevo producto."""

    name: str = Field(
        max_length=PRODUCT_CONSTANTS.Limits.NAME_MAX_LENGTH,
        description=PRODUCT_CONSTANTS.Docs.NAME,
        examples=["Rosario de madera"],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
                PRODUCT_CONSTANTS.Errors.NAME_IN_USE,
            ]
        },
    )
    categories: list[Annotated[str, Field(max_length=CATEGORY_NAME_MAX_LENGTH)]] = Field(
        description=PRODUCT_CONSTANTS.Docs.CATEGORIES,
        examples=[["Rosarios", "Madera"]],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
                PRODUCT_CONSTANTS.Errors.CATEGORY_NOT_FOUND,
            ]
        },
    )
    description_short: str = Field(
        max_length=PRODUCT_CONSTANTS.Limits.DESCRIPTION_SHORT_MAX_LENGTH,
        description=PRODUCT_CONSTANTS.Docs.DESCRIPTION_SHORT,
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
        max_length=PRODUCT_CONSTANTS.Limits.DESCRIPTION_LONG_MAX_LENGTH,
        description=PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG,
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
    images: list[Annotated[str, Field(max_length=URL_IMAGES_MAX_LENGTH)]] = Field(
        min_length=PRODUCT_CONSTANTS.Limits.MINIMUM_NUMBER_IMAGES,
        max_length=PRODUCT_CONSTANTS.Limits.MAXIMUM_NUMBER_IMAGES,
        description=PRODUCT_CONSTANTS.Docs.IMAGES,
        examples=[
            [
                "https://example.com/image1.jpg",
                "https://example.com/image2.jpg",
                "https://example.com/image3.jpg",
            ]
        ],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
                PRODUCT_CONSTANTS.Errors.URL_INVALID,
            ]
        },
    )
    price_sale: Decimal = Field(
        ge=PRODUCT_CONSTANTS.Limits.PRICE_SALE_MIN_VALUE,
        le=PRODUCT_CONSTANTS.Limits.PRICE_SALE_MAX_VALUE,
        max_digits=PRODUCT_CONSTANTS.Limits.PRICE_SALE_MAX_DIGITS,
        decimal_places=PRODUCT_CONSTANTS.Limits.PRICE_SALE_DECIMAL_PLACES,
        description=PRODUCT_CONSTANTS.Docs.PRICE_SALE,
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
    stock: int = Field(
        ge=PRODUCT_CONSTANTS.Limits.STOCK_MIN_VALUE,
        le=PRODUCT_CONSTANTS.Limits.STOCK_MAX_VALUE,
        description=PRODUCT_CONSTANTS.Docs.STOCK,
        examples=[100],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN_EQUAL,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
                DTOValidationErrorMessages.MISSING,
            ]
        },
    )
    vat_included: bool = Field(
        description=PRODUCT_CONSTANTS.Docs.VAT_INCLUDED,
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


class UpdateProductDTO(BaseModel):
    """Esquema de entrada para validar los datos a actualizar de un producto existente."""

    name: str | None = Field(
        max_length=PRODUCT_CONSTANTS.Limits.NAME_MAX_LENGTH,
        description=PRODUCT_CONSTANTS.Docs.NAME,
        examples=["Rosario de madera"],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.VALUE_ERROR,
                PRODUCT_CONSTANTS.Errors.NAME_IN_USE,
            ]
        },
        default=None,
    )
    categories: list[Annotated[str, Field(max_length=CATEGORY_NAME_MAX_LENGTH)]] | None = Field(
        description=PRODUCT_CONSTANTS.Docs.CATEGORIES,
        examples=[["Rosarios", "Madera"]],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.VALUE_ERROR,
                PRODUCT_CONSTANTS.Errors.CATEGORY_NOT_FOUND,
            ]
        },
        default=None,
    )
    description_short: str | None = Field(
        max_length=PRODUCT_CONSTANTS.Limits.DESCRIPTION_SHORT_MAX_LENGTH,
        description=PRODUCT_CONSTANTS.Docs.DESCRIPTION_SHORT,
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
        max_length=PRODUCT_CONSTANTS.Limits.DESCRIPTION_LONG_MAX_LENGTH,
        description=PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG,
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
    images: list[Annotated[str, Field(max_length=URL_IMAGES_MAX_LENGTH)]] | None = Field(
        min_length=PRODUCT_CONSTANTS.Limits.MINIMUM_NUMBER_IMAGES,
        max_length=PRODUCT_CONSTANTS.Limits.MAXIMUM_NUMBER_IMAGES,
        description=PRODUCT_CONSTANTS.Docs.IMAGES,
        examples=[
            [
                "https://example.com/image1.jpg",
                "https://example.com/image2.jpg",
                "https://example.com/image3.jpg",
            ]
        ],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.VALUE_ERROR,
                PRODUCT_CONSTANTS.Errors.URL_INVALID,
            ]
        },
        default=None,
    )
    price_sale: Decimal | None = Field(
        ge=PRODUCT_CONSTANTS.Limits.PRICE_SALE_MIN_VALUE,
        le=PRODUCT_CONSTANTS.Limits.PRICE_SALE_MAX_VALUE,
        max_digits=PRODUCT_CONSTANTS.Limits.PRICE_SALE_MAX_DIGITS,
        decimal_places=PRODUCT_CONSTANTS.Limits.PRICE_SALE_DECIMAL_PLACES,
        description=PRODUCT_CONSTANTS.Docs.PRICE_SALE,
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
    stock: int | None = Field(
        ge=PRODUCT_CONSTANTS.Limits.STOCK_MIN_VALUE,
        le=PRODUCT_CONSTANTS.Limits.STOCK_MAX_VALUE,
        description=PRODUCT_CONSTANTS.Docs.STOCK,
        examples=[100],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN_EQUAL,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
            ]
        },
        default=None,
    )
    vat_included: bool | None = Field(
        description=PRODUCT_CONSTANTS.Docs.VAT_INCLUDED,
        examples=[True, False],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.BOOL_TYPE,
                DTOValidationErrorMessages.BOOL_PARSING,
            ]
        },
        default=None,
    )


class ProductCustomerDTO(BaseModel):
    """Esquema de salida con el detalle de un producto para clientes."""

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    name: str = Field(
        description=PRODUCT_CONSTANTS.Docs.NAME,
        examples=["Rosario de madera"],
    )
    categories: list[str] = Field(
        description=PRODUCT_CONSTANTS.Docs.CATEGORIES,
        examples=[["Rosarios", "Madera"]],
    )
    description_long: str = Field(
        description=PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG,
        examples=[
            "Este rosario está fabricado a mano utilizando madera de alta calidad, ideal para "
            "orar en el día a día. Cuenta con un diseño elegante y tradicional."
        ],
    )
    images: list[str] = Field(
        description=PRODUCT_CONSTANTS.Docs.IMAGES,
        examples=[
            [
                "https://example.com/image1.jpg",
                "https://example.com/image2.jpg",
                "https://example.com/image3.jpg",
            ]
        ],
    )
    price_sale: Decimal = Field(
        description=PRODUCT_CONSTANTS.Docs.PRICE_SALE,
        examples=[Decimal("15.00")],
    )
    stock_sale: int = Field(
        description=PRODUCT_CONSTANTS.Docs.STOCK_SALE,
        examples=[20],
    )
    vat_included: bool = Field(
        description=PRODUCT_CONSTANTS.Docs.VAT_INCLUDED,
        examples=[True, False],
    )


class ProducAdminDTO(BaseModel):
    """Esquema de salida con el detalle de un producto para administradores."""

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    name: str = Field(
        description=PRODUCT_CONSTANTS.Docs.NAME,
        examples=["Rosario de madera"],
    )
    categories: list[str] = Field(
        description=PRODUCT_CONSTANTS.Docs.CATEGORIES,
        examples=[["Rosarios", "Madera"]],
    )
    description_long: str = Field(
        description=PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG,
        examples=[
            "Este rosario está fabricado a mano utilizando madera de alta calidad, ideal para "
            "orar en el día a día. Cuenta con un diseño elegante y tradicional."
        ],
    )
    images: list[str] = Field(
        description=PRODUCT_CONSTANTS.Docs.IMAGES,
        examples=[
            [
                "https://example.com/image1.jpg",
                "https://example.com/image2.jpg",
                "https://example.com/image3.jpg",
            ]
        ],
    )
    price_neto: Decimal = Field(
        description=PRODUCT_CONSTANTS.Docs.PRICE_NETO,
        examples=[Decimal("15.00")],
    )
    price_sale: Decimal = Field(
        description=PRODUCT_CONSTANTS.Docs.PRICE_SALE,
        examples=[Decimal("10.50")],
    )
    tax_amount: Decimal = Field(
        description=PRODUCT_CONSTANTS.Docs.TAX_AMOUNT,
        examples=[Decimal("0.16")],
    )
    stock: int = Field(
        description=PRODUCT_CONSTANTS.Docs.STOCK,
        examples=[100],
    )
    stock_hand: int = Field(
        description=PRODUCT_CONSTANTS.Docs.STOCK_HAND,
        examples=[80],
    )
    stock_sale: int = Field(
        description=PRODUCT_CONSTANTS.Docs.STOCK_SALE,
        examples=[20],
    )
    status: bool = Field(
        description=PRODUCT_CONSTANTS.Docs.STATUS,
        examples=[True, False],
    )
    vat_included: bool = Field(
        description=PRODUCT_CONSTANTS.Docs.VAT_INCLUDED,
        examples=[True, False],
    )
    created_at: datetime = Field(
        description="Fecha y hora de creación del producto.",
        examples=["2026-10-24T17:25:41.776689+00:00"],
    )


class ProductSummaryDTO(BaseModel):
    """Esquema de salida con la información resumida de un producto."""

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    name: str = Field(
        description=PRODUCT_CONSTANTS.Docs.NAME,
        examples=["Rosario de madera"],
    )
    categories: list[str] = Field(
        description=PRODUCT_CONSTANTS.Docs.CATEGORIES,
        examples=[["Rosarios", "Madera"]],
    )
    description_short: str = Field(
        description=PRODUCT_CONSTANTS.Docs.DESCRIPTION_SHORT,
        examples=["Rosario hecho a mano con cuentas de madera."],
    )
    images: list[str] = Field(
        description=PRODUCT_CONSTANTS.Docs.IMAGES,
        examples=[
            [
                "https://example.com/image1.jpg",
                "https://example.com/image2.jpg",
                "https://example.com/image3.jpg",
            ]
        ],
    )
    price_sale: Decimal = Field(
        description=PRODUCT_CONSTANTS.Docs.PRICE_SALE,
        examples=[Decimal("15.00")],
    )
    stock_sale: int = Field(
        description=PRODUCT_CONSTANTS.Docs.STOCK_SALE,
        examples=[20],
    )
    vat_included: bool = Field(
        description=PRODUCT_CONSTANTS.Docs.VAT_INCLUDED,
        examples=[True, False],
    )
