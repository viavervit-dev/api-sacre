# ruff: noqa: E501

from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import UUID as SQLAlchemyUUID
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Numeric,
    Sequence,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.api.modules.orders.constants.order import ORDER_CONSTANTS
from src.api.settings.database import ModelBase

# Constantes para validaciones de campos numéricos
TOTAL_EXCLUDING_TAXES_MIN_VALUE = ORDER_CONSTANTS.Limits.TOTAL_EXCLUDING_TAXES_MIN_VALUE
TOTAL_EXCLUDING_TAXES_MAX_VALUE = ORDER_CONSTANTS.Limits.TOTAL_EXCLUDING_TAXES_MAX_VALUE
TOTAL_TAXES_MIN_VALUE = ORDER_CONSTANTS.Limits.TOTAL_TAXES_MIN_VALUE
TOTAL_TAXES_MAX_VALUE = ORDER_CONSTANTS.Limits.TOTAL_TAXES_MAX_VALUE
TOTAL_MIN_VALUE = ORDER_CONSTANTS.Limits.TOTAL_MIN_VALUE
TOTAL_MAX_VALUE = ORDER_CONSTANTS.Limits.TOTAL_MAX_VALUE


# Secuencia atómica para el número de ordenes de compra
order_number_seq = Sequence(
    name="order_number_seq",
    schema="orders",
    start=1,
    metadata=ModelBase.metadata,
)


class Order(ModelBase):
    """Modelo ORM para la gestión de órdenes/transacciones."""

    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint(
            sqltext=f"total_excluding_taxes > {TOTAL_EXCLUDING_TAXES_MIN_VALUE} AND total_excluding_taxes <= {TOTAL_EXCLUDING_TAXES_MAX_VALUE}",
            name="total_excluding_taxes_range",
        ),
        CheckConstraint(
            sqltext=f"total_taxes >= {TOTAL_TAXES_MIN_VALUE} AND total_taxes <= {TOTAL_TAXES_MAX_VALUE}",
            name="total_taxes_range",
        ),
        CheckConstraint(
            sqltext=f"total > {TOTAL_MIN_VALUE} AND total <= {TOTAL_MAX_VALUE}",
            name="total_range",
        ),
        {"schema": "orders"},
    )

    id: Mapped[UUID] = mapped_column(
        doc="Identificador único (UUID v4).",
        server_default=text(text="gen_random_uuid()"),
        default=uuid4,
        primary_key=True,
        nullable=False,
    )
    idempotency_key: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        doc=ORDER_CONSTANTS.Docs.IDEMPOTENCY_KEY,
        unique=True,
        nullable=False,
        index=True,
    )
    order_number: Mapped[str] = mapped_column(
        String(length=15),
        doc=ORDER_CONSTANTS.Docs.ORDER_NUMBER,
        unique=True,
        nullable=False,
    )
    type: Mapped[str] = mapped_column(
        String(length=40),
        doc=ORDER_CONSTANTS.Docs.TYPE,
        nullable=False,
    )
    customer_data: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        doc=ORDER_CONSTANTS.Docs.CUSTOMER_DATA,
        nullable=False,
    )
    items: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB,
        doc=ORDER_CONSTANTS.Docs.ITEMS,
        nullable=False,
    )
    total_excluding_taxes: Mapped[Decimal] = mapped_column(
        Numeric(
            precision=ORDER_CONSTANTS.Limits.TOTAL_EXCLUDING_TAXES_MAX_DIGITS,
            scale=ORDER_CONSTANTS.Limits.TOTAL_EXCLUDING_TAXES_DECIMAL_PLACES,
            asdecimal=True,
        ),
        doc=ORDER_CONSTANTS.Docs.TOTAL_EXCLUDING_TAXES,
        nullable=False,
    )
    total_taxes: Mapped[Decimal] = mapped_column(
        Numeric(
            precision=ORDER_CONSTANTS.Limits.TOTAL_TAXES_MAX_DIGITS,
            scale=ORDER_CONSTANTS.Limits.TOTAL_TAXES_DECIMAL_PLACES,
            asdecimal=True,
        ),
        doc=ORDER_CONSTANTS.Docs.TOTAL_TAXES,
        nullable=False,
    )
    total: Mapped[Decimal] = mapped_column(
        Numeric(
            precision=ORDER_CONSTANTS.Limits.TOTAL_MAX_DIGITS,
            scale=ORDER_CONSTANTS.Limits.TOTAL_DECIMAL_PLACES,
            asdecimal=True,
        ),
        doc=ORDER_CONSTANTS.Docs.TOTAL,
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(length=100),
        doc=ORDER_CONSTANTS.Docs.STATUS,
        nullable=False,
        index=True,
    )
    status_history: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        doc=ORDER_CONSTANTS.Docs.STATUS_HISTORY,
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
