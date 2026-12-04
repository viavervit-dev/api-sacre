from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from src.api.common.exceptions import DTOValidationErrorMessages
from src.api.modules.countries.dto import ReadLocationEcuadorDTO
from src.api.modules.orders.constants.order import ORDER_CONSTANTS, OrderStatus
from src.api.modules.users.dto.wholesaler import ReadExtraContactsDTO


class ReadCustomerDataDTO(BaseModel):
    """Esquema de salida con los datos del cliente asociados a una orden/transacción."""

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    email: str = Field(
        description="Correo electrónico del cliente.",
        examples=["user@email.com"],
    )
    name_or_company_name: str = Field(
        description="Nombre o razón social del cliente.",
        examples=["Juan Pablo", "Parroquia San José de Chaltura"],
    )
    ruc: str | None = Field(
        description="Registro Único de Contribuyentes del cliente.",
        examples=["1790011674001", None],
    )
    phone: str = Field(
        description="Número de teléfono del cliente.",
        examples=["+593 123456789"],
    )
    location: ReadLocationEcuadorDTO = Field(
        description="Datos de ubicación y dirección de entrega.",
    )
    extra_contacts: list[ReadExtraContactsDTO] | None = Field(
        description="Contactos adicionales del cliente.",
        examples=[
            [
                {
                    "country": "Ecuador",
                    "province": "Pichincha",
                    "canton": "Quito",
                    "city": "Zámbiza",
                    "address": "Manzana 12 casa 32",
                }
            ],
            None,
        ],
    )


class ProductDataDTO(BaseModel):
    """Esquema de entrada para validar cada ítem de una orden/transacción."""

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.UUID_TYPE,
                DTOValidationErrorMessages.UUID_PARSING,
                DTOValidationErrorMessages.UUID_VERSION,
            ]
        },
    )
    units: int = Field(
        gt=ORDER_CONSTANTS.Limits.UNITS_PRODUCT_MIN_VALUE,
        le=ORDER_CONSTANTS.Limits.UNITS_PRODUCT_MAX_VALUE,
        description=ORDER_CONSTANTS.Docs.UNITS_PRODUCT,
        examples=[100],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
                DTOValidationErrorMessages.MISSING,
            ]
        },
    )
    descripcion: str = Field(
        max_length=ORDER_CONSTANTS.Limits.DESCRIPTION_PRODUCT_MAX_LENGTH,
        description=ORDER_CONSTANTS.Docs.DESCRIPTION_PRODUCT,
        examples=["Rosario de madera"],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
            ]
        },
    )
    price_neto: Decimal = Field(
        gt=ORDER_CONSTANTS.Limits.PRICE_NETO_PRODUCT_MIN_VALUE,
        le=ORDER_CONSTANTS.Limits.PRICE_NETO_PRODUCT_MAX_VALUE,
        max_digits=ORDER_CONSTANTS.Limits.PRICE_NETO_PRODUCT_MAX_DIGITS,
        decimal_places=ORDER_CONSTANTS.Limits.PRICE_NETO_PRODUCT_DECIMAL_PLACES,
        description=ORDER_CONSTANTS.Docs.PRICE_NETO_PRODUCT,
        examples=[Decimal(value="10.50")],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.DECIMAL_MAX_PLACES,
                DTOValidationErrorMessages.DECIMAL_MAX_DIGITS,
            ]
        },
    )
    total: Decimal = Field(
        gt=ORDER_CONSTANTS.Limits.TOTAL_PRODUCT_MIN_VALUE,
        le=ORDER_CONSTANTS.Limits.TOTAL_PRODUCT_MAX_VALUE,
        max_digits=ORDER_CONSTANTS.Limits.TOTAL_PRODUCT_MAX_DIGITS,
        decimal_places=ORDER_CONSTANTS.Limits.TOTAL_PRODUCT_DECIMAL_PLACES,
        description=ORDER_CONSTANTS.Docs.TOTAL_PRODUCT,
        examples=[Decimal(value="10.50")],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.DECIMAL_MAX_PLACES,
                DTOValidationErrorMessages.DECIMAL_MAX_DIGITS,
            ]
        },
    )
    tax_amount: Decimal = Field(
        gt=ORDER_CONSTANTS.Limits.TAX_AMOUNT_PRODUCT_MIN_VALUE,
        le=ORDER_CONSTANTS.Limits.TAX_AMOUNT_PRODUCT_MAX_VALUE,
        max_digits=ORDER_CONSTANTS.Limits.TAX_AMOUNT_PRODUCT_MAX_DIGITS,
        decimal_places=ORDER_CONSTANTS.Limits.TAX_AMOUNT_PRODUCT_DECIMAL_PLACES,
        description=ORDER_CONSTANTS.Docs.TAX_AMOUNT_PRODUCT,
        examples=[Decimal(value="10.50")],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.DECIMAL_MAX_PLACES,
                DTOValidationErrorMessages.DECIMAL_MAX_DIGITS,
            ]
        },
    )


class ReadProductDataDTO(BaseModel):
    """Esquema de salida con el detalle de cada ítem de una orden/transacción."""

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    units: int = Field(
        description=ORDER_CONSTANTS.Docs.UNITS_PRODUCT,
        examples=[100],
    )
    descripcion: str = Field(
        description=ORDER_CONSTANTS.Docs.DESCRIPTION_PRODUCT,
        examples=["Rosario de madera"],
    )
    price_neto: Decimal = Field(
        description=ORDER_CONSTANTS.Docs.PRICE_NETO_PRODUCT,
        examples=[Decimal("10.50")],
    )
    total: Decimal = Field(
        description=ORDER_CONSTANTS.Docs.TOTAL_PRODUCT,
        examples=[Decimal("10.50")],
    )
    tax_amount: Decimal = Field(
        description=ORDER_CONSTANTS.Docs.TAX_AMOUNT_PRODUCT,
        examples=[Decimal("10.50")],
    )


class CreateOrderDTO(BaseModel):
    """
    Esquema de entrada para validar los datos y totales requeridos al crear una orden/transacción.
    """

    idempotency_key: UUID = Field(
        description=ORDER_CONSTANTS.Docs.IDEMPOTENCY_KEY,
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.UUID_TYPE,
                DTOValidationErrorMessages.UUID_PARSING,
                DTOValidationErrorMessages.UUID_VERSION,
            ]
        },
    )
    items: list[ProductDataDTO] = Field(
        min_length=ORDER_CONSTANTS.Limits.ITEMS_MIN_LENGTH,
        max_length=ORDER_CONSTANTS.Limits.ITEMS_MAX_LENGTH,
        description=ORDER_CONSTANTS.Docs.ITEMS,
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
            ]
        },
    )
    total_excluding_taxes: Decimal = Field(
        gt=ORDER_CONSTANTS.Limits.TOTAL_EXCLUDING_TAXES_MIN_VALUE,
        le=ORDER_CONSTANTS.Limits.TOTAL_EXCLUDING_TAXES_MAX_VALUE,
        max_digits=ORDER_CONSTANTS.Limits.TOTAL_EXCLUDING_TAXES_MAX_DIGITS,
        decimal_places=ORDER_CONSTANTS.Limits.TOTAL_EXCLUDING_TAXES_DECIMAL_PLACES,
        description=ORDER_CONSTANTS.Docs.TOTAL_EXCLUDING_TAXES,
        examples=[Decimal(value="10.50")],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.DECIMAL_MAX_PLACES,
                DTOValidationErrorMessages.DECIMAL_MAX_DIGITS,
            ]
        },
    )
    total_taxes: Decimal = Field(
        ge=ORDER_CONSTANTS.Limits.TOTAL_TAXES_MIN_VALUE,
        le=ORDER_CONSTANTS.Limits.TOTAL_TAXES_MAX_VALUE,
        max_digits=ORDER_CONSTANTS.Limits.TOTAL_TAXES_MAX_DIGITS,
        decimal_places=ORDER_CONSTANTS.Limits.TOTAL_TAXES_DECIMAL_PLACES,
        description=ORDER_CONSTANTS.Docs.TOTAL_TAXES,
        examples=[Decimal(value="10.50")],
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
    total: Decimal = Field(
        gt=ORDER_CONSTANTS.Limits.TOTAL_MIN_VALUE,
        le=ORDER_CONSTANTS.Limits.TOTAL_MAX_VALUE,
        max_digits=ORDER_CONSTANTS.Limits.TOTAL_MAX_DIGITS,
        decimal_places=ORDER_CONSTANTS.Limits.TOTAL_DECIMAL_PLACES,
        description=ORDER_CONSTANTS.Docs.TOTAL,
        examples=[Decimal(value="10.50")],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.GREATER_THAN,
                DTOValidationErrorMessages.VALUE_ERROR,
                DTOValidationErrorMessages.LESS_THAN_EQUAL,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.DECIMAL_MAX_PLACES,
                DTOValidationErrorMessages.DECIMAL_MAX_DIGITS,
            ]
        },
    )


class ReadOrderDTO(BaseModel):
    """Esquema de salida con el detalle completo de una orden/transacción."""

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    order_number: str = Field(
        description=ORDER_CONSTANTS.Docs.ORDER_NUMBER,
        examples=["ORD-2026-000001"],
    )
    customer_data: ReadCustomerDataDTO = Field(
        description=ORDER_CONSTANTS.Docs.CUSTOMER_DATA,
    )
    items: list[ReadProductDataDTO] = Field(
        description=ORDER_CONSTANTS.Docs.ITEMS,
    )
    total_excluding_taxes: Decimal = Field(
        description=ORDER_CONSTANTS.Docs.TOTAL_EXCLUDING_TAXES,
        examples=[Decimal("10.50")],
    )
    total_taxes: Decimal = Field(
        description=ORDER_CONSTANTS.Docs.TOTAL_TAXES,
        examples=[Decimal("10.50")],
    )
    total: Decimal = Field(
        description=ORDER_CONSTANTS.Docs.TOTAL,
        examples=[Decimal("10.50")],
    )
    status: str = Field(
        description=ORDER_CONSTANTS.Docs.STATUS,
        examples=OrderStatus.values(),
    )
    status_history: dict[str, Any] = Field(
        description=ORDER_CONSTANTS.Docs.STATUS_HISTORY,
        examples=[
            {
                OrderStatus.CREATED: "2026-10-23T17:25:35.776689+00:00",
                OrderStatus.PENDING_PAYMENT: "2026-10-23T17:25:41.776689+00:00",
                OrderStatus.PAID: "2026-10-24T17:25:41.776689+00:00",
            }
        ],
    )
    created_at: datetime = Field(
        description="Fecha y hora de creación de la orden/transacción.",
        examples=["2026-10-24T17:25:41.776689+00:00"],
    )


class ReadOrderSummaryDTO(BaseModel):
    """Esquema de salida con la información resumida de una orden/transacción."""

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    order_number: str = Field(
        description=ORDER_CONSTANTS.Docs.ORDER_NUMBER,
        examples=["ORD-2026-000001"],
    )
    customer: str = Field(
        description=ORDER_CONSTANTS.Docs.CUSTOMER,
    )
    total: Decimal = Field(
        description=ORDER_CONSTANTS.Docs.TOTAL,
        examples=[Decimal("10.50")],
    )
    status: str = Field(
        description=ORDER_CONSTANTS.Docs.STATUS,
        examples=OrderStatus.values(),
    )
