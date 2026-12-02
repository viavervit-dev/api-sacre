from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from src.api.common.exceptions import DTOValidationErrorMessages
from src.api.modules.inventory.constants.categories import CATEGORY_CONSTANTS


class CreateCategoryDTO(BaseModel):
    """Esquema de entrada para validar los datos de una nueva categoría."""

    name: str = Field(
        max_length=CATEGORY_CONSTANTS.Limits.NAME_MAX_LENGTH,
        description=CATEGORY_CONSTANTS.Docs.NAME_DESCRIPTION,
        examples=["Rosarios"],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
                CATEGORY_CONSTANTS.Errors.NAME_IN_USE,
            ]
        },
    )
    description: str = Field(
        max_length=CATEGORY_CONSTANTS.Limits.DESCRIPTION_MAX_LENGTH,
        description=CATEGORY_CONSTANTS.Docs.DESCRIPTION_DESCRIPTION,
        examples=[
            "Descubre nuestra colección de rosarios, elaborados con dedicación y pensados para "
            "acompañarte en cada momento de oración y reflexión. Contamos con una amplia variedad "
            "de diseños que combinan tradición, elegancia y calidad, ideales tanto para uso "
            "personal como para regalo."
        ],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.MISSING,
                DTOValidationErrorMessages.VALUE_ERROR,
            ]
        },
    )


class UpdateCategoryDTO(BaseModel):
    """Esquema de entrada para validar los datos a actualizar de una categoría existente."""

    name: str | None = Field(
        max_length=CATEGORY_CONSTANTS.Limits.NAME_MAX_LENGTH,
        description=CATEGORY_CONSTANTS.Docs.NAME_DESCRIPTION,
        examples=["Rosarios"],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.VALUE_ERROR,
                CATEGORY_CONSTANTS.Errors.NAME_IN_USE,
            ]
        },
        default=None,
    )
    description: str | None = Field(
        max_length=CATEGORY_CONSTANTS.Limits.DESCRIPTION_MAX_LENGTH,
        description=CATEGORY_CONSTANTS.Docs.DESCRIPTION_DESCRIPTION,
        examples=[
            "Descubre nuestra colección de rosarios, elaborados con dedicación y pensados para "
            "acompañarte en cada momento de oración y reflexión. Contamos con una amplia variedad "
            "de diseños que combinan tradición, elegancia y calidad, ideales tanto para uso "
            "personal como para regalo."
        ],
        json_schema_extra={
            "x-validation-errors": [
                DTOValidationErrorMessages.STRING_TOO_LONG,
                DTOValidationErrorMessages.VALUE_ERROR,
            ]
        },
        default=None,
    )


class CategoryAdminDTO(BaseModel):
    """Esquema de salida con el detalle de una categoría para administradores."""

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    name: str = Field(
        description=CATEGORY_CONSTANTS.Docs.NAME_DESCRIPTION,
        examples=["Rosarios"],
    )
    description: str = Field(
        description=CATEGORY_CONSTANTS.Docs.DESCRIPTION_DESCRIPTION,
        examples=[
            "Descubre nuestra colección de rosarios, elaborados con dedicación y pensados para "
            "acompañarte en cada momento de oración y reflexión. Contamos con una amplia variedad "
            "de diseños que combinan tradición, elegancia y calidad, ideales tanto para uso "
            "personal como para regalo."
        ],
    )
    status: bool = Field(
        description=CATEGORY_CONSTANTS.Docs.STATUS_DESCRIPTION,
        examples=[True, False],
    )
    created_at: datetime = Field(
        description="Fecha y hora de creación de la categoría.",
        examples=["2026-10-24T17:25:41.776689+00:00"],
    )


class CategorySummaryDTO(BaseModel):
    """Esquema de salida con la información resumida de una categoría."""

    id: UUID = Field(
        description="Identificador único (UUID v4).",
        examples=["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
    )
    name: str = Field(
        description=CATEGORY_CONSTANTS.Docs.NAME_DESCRIPTION,
        examples=["Rosarios"],
    )
    description: str = Field(
        description=CATEGORY_CONSTANTS.Docs.DESCRIPTION_DESCRIPTION,
        examples=[
            "Descubre nuestra colección de rosarios, elaborados con dedicación y pensados para "
            "acompañarte en cada momento de oración y reflexión. Contamos con una amplia variedad "
            "de diseños que combinan tradición, elegancia y calidad, ideales tanto para uso "
            "personal como para regalo."
        ],
    )
