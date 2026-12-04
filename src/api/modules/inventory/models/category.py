from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from src.api.modules.inventory.constants.categories import CATEGORY_CONSTANTS
from src.api.settings.database import ModelBase


class Category(ModelBase):
    """Modelo ORM para la clasificación y categorización de productos en el inventario."""

    __tablename__ = "categories"
    __table_args__ = {"schema": "inventory"}

    id: Mapped[UUID] = mapped_column(
        doc="Identificador único (UUID v4).",
        server_default=text(text="gen_random_uuid()"),
        default=uuid4,
        primary_key=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(
        String(length=CATEGORY_CONSTANTS.Limits.NAME_MAX_LENGTH),
        doc=CATEGORY_CONSTANTS.Docs.NAME_DESCRIPTION,
        nullable=False,
        unique=True,
    )
    description: Mapped[str] = mapped_column(
        String(length=CATEGORY_CONSTANTS.Limits.DESCRIPTION_MAX_LENGTH),
        doc=CATEGORY_CONSTANTS.Docs.DESCRIPTION_DESCRIPTION,
        nullable=False,
    )
    status: Mapped[bool] = mapped_column(
        Boolean,
        doc=CATEGORY_CONSTANTS.Docs.STATUS_DESCRIPTION,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        doc="Fecha y hora de creación del registro.",
        default=lambda: datetime.now(tz=UTC),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        doc="Fecha y hora de última modificación del registro.",
        default=lambda: datetime.now(tz=UTC),
        server_default=func.now(),
        onupdate=lambda: datetime.now(tz=UTC),
        nullable=False,
    )
