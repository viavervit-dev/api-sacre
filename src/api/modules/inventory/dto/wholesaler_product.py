from datetime import datetime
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
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.NAME_DESCRIPTION,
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
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.CATEGORIES_DESCRIPTION,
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
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_SHORT_DESCRIPTION,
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
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG_DESCRIPTION,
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
    exclusive: bool = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.EXCLUSIVE_DESCRIPTION,
        examples=[True, False],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.BOOL_TYPE,
                DTOValidationErrorMessages.BOOL_PARSING,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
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
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.NAME_DESCRIPTION,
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
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.CATEGORIES_DESCRIPTION,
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
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_SHORT_DESCRIPTION,
        examples=["Rosario hecho a mano con cuentas de madera."],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
            ]
        },
        default=None,
    )
    description_long: str | None = Field(
        max_length=WHOLESALER_PRODUCT_CONSTANTS.Limits.DESCRIPTION_LONG_MAX_LENGTH,
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG_DESCRIPTION,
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
        default=None,
    )
    exclusive: bool | None = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.EXCLUSIVE_DESCRIPTION,
        examples=[True, False],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.BOOL_TYPE,
                DTOValidationErrorMessages.BOOL_PARSING,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
            ]
        },
        default=None,
    )


class WholesalerProductBasicDTO(BaseModel):
    """
    Esquema de salida con la información básica de un producto de un cliente mayorista para
    consulta general.
    """

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    name: str = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.NAME_DESCRIPTION,
        examples=["Rosario de madera"],
    )
    categories: list[str] = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.CATEGORIES_DESCRIPTION,
        examples=[["Rosarios", "Madera"]],
    )
    description_short: str = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_SHORT_DESCRIPTION,
        examples=["Rosario hecho a mano con cuentas de madera."],
    )


class WholesalerProductAdminDTO(WholesalerProductBasicDTO):
    """
    Esquema de salida con información administrativa de un producto de un cliente mayorista para
    gestión interna.
    """

    description_long: str = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG_DESCRIPTION,
        examples=[
            "Este rosario está fabricado a mano utilizando madera de alta calidad, ideal para "
            "orar en el día a día. Cuenta con un diseño elegante y tradicional."
        ],
    )
    status: bool = Field(
        description=WHOLESALER_PRODUCT_CONSTANTS.Docs.STATUS_DESCRIPTION,
        examples=[True, False],
    )
    date_joined: datetime = Field(
        description="Fecha y hora de creación del producto.",
        examples=["2026-10-24T17:25:41.776689+00:00"],
    )
