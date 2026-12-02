from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from src.api.modules.users.constants.admin import ADMIN_CONSTANTS
from src.api.settings.database import ModelBase


class Admin(ModelBase):
    """Modelo ORM para el perfil de un usuario administrador."""

    __tablename__ = "admins"
    __table_args__ = {"schema": "users"}

    id: Mapped[UUID] = mapped_column(
        doc="Identificador único (UUID v4).",
        server_default=text(text="gen_random_uuid()"),
        default=uuid4,
        primary_key=True,
        nullable=False,
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(column="auth.users.id"),
        doc="Identificador único de la cuenta de usuario vinculada a este perfil.",
        unique=True,
        nullable=False,
    )
    first_names: Mapped[str] = mapped_column(
        String(length=ADMIN_CONSTANTS.Limits.FIRST_NAMES_MAX_LENGTH),
        doc=ADMIN_CONSTANTS.Docs.FIRST_NAMES_DESCRIPTION,
        nullable=False,
    )
    last_names: Mapped[str] = mapped_column(
        String(length=ADMIN_CONSTANTS.Limits.LAST_NAMES_MAX_LENGTH),
        doc=ADMIN_CONSTANTS.Docs.LAST_NAMES_DESCRIPTION,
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
