# ruff: noqa: E501

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    ARRAY,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from src.api.modules.inventory.constants.categories import CATEGORY_CONSTANTS
from src.api.modules.inventory.constants.wholesaler_product import WHOLESALER_PRODUCT_CONSTANTS
from src.api.settings.database import ModelBase

# Constantes para validaciones de campos numéricos
DISCOUNT_MAX_VALUE = WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_MAX_VALUE
DISCOUNT_MIN_VALUE = WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_MIN_VALUE
DISCOUNT_AMOUNT_MAX_VALUE = WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_AMOUNT_MAX_VALUE
DISCOUNT_AMOUNT_MIN_VALUE = WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_AMOUNT_MIN_VALUE


class WholesalerProduct(ModelBase):
    """Modelo ORM para la gestión de productos de clientes mayoristas del inventario."""

    __tablename__ = "wholesaler_products"
    __table_args__ = (
        Index(
            "ix_wholesaler_products_status_date",
            "status",
            "date_joined",
        ),
        Index(
            "ix_wholesaler_products_wholesaler_id_status_date",
            "wholesaler_id",
            "status",
            "date_joined",
        ),
        CheckConstraint(
            sqltext=f"discount >= {DISCOUNT_MIN_VALUE} AND discount <= {DISCOUNT_MAX_VALUE}",
            name="discount_range",
        ),
        CheckConstraint(
            sqltext=f"discount_amount >= {DISCOUNT_AMOUNT_MIN_VALUE} AND discount_amount <= {DISCOUNT_AMOUNT_MAX_VALUE}",
            name="discount_amount_range",
        ),
        {"schema": "inventory"},
    )

    id: Mapped[UUID] = mapped_column(
        doc="Identificador único (UUID v4).",
        default=uuid4,
        primary_key=True,
        nullable=False,
    )
    wholesaler_id: Mapped[UUID] = mapped_column(
        ForeignKey(column="auth.users.id", ondelete="CASCADE"),
        doc="Identificador único del cliente mayorista al que pertenece este producto.",
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(
        String(length=WHOLESALER_PRODUCT_CONSTANTS.Limits.NAME_MAX_LENGTH),
        doc=WHOLESALER_PRODUCT_CONSTANTS.Docs.NAME,
        nullable=False,
        unique=True,
    )
    categories: Mapped[list[str]] = mapped_column(
        ARRAY(item_type=String(length=CATEGORY_CONSTANTS.Limits.NAME_MAX_LENGTH)),
        doc=WHOLESALER_PRODUCT_CONSTANTS.Docs.CATEGORIES,
        nullable=False,
    )
    description_short: Mapped[str] = mapped_column(
        String(length=WHOLESALER_PRODUCT_CONSTANTS.Limits.DESCRIPTION_SHORT_MAX_LENGTH),
        doc=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_SHORT,
        nullable=False,
    )
    description_long: Mapped[str] = mapped_column(
        String(length=WHOLESALER_PRODUCT_CONSTANTS.Limits.DESCRIPTION_LONG_MAX_LENGTH),
        doc=WHOLESALER_PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG,
        nullable=False,
    )
    price_neto: Mapped[Decimal] = mapped_column(
        Numeric(
            precision=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_NETO_MAX_DIGITS,
            scale=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_NETO_DECIMAL_PLACES,
            asdecimal=True,
        ),
        doc=WHOLESALER_PRODUCT_CONSTANTS.Docs.PRICE_NETO,
        nullable=False,
    )
    price_sale: Mapped[Decimal] = mapped_column(
        Numeric(
            precision=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_SALE_MAX_DIGITS,
            scale=WHOLESALER_PRODUCT_CONSTANTS.Limits.PRICE_SALE_DECIMAL_PLACES,
            asdecimal=True,
        ),
        doc=WHOLESALER_PRODUCT_CONSTANTS.Docs.PRICE_SALE,
        nullable=False,
    )
    discount: Mapped[Decimal] = mapped_column(
        Numeric(
            precision=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_MAX_DIGITS,
            scale=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_DECIMAL_PLACES,
            asdecimal=True,
        ),
        doc=WHOLESALER_PRODUCT_CONSTANTS.Docs.DISCOUNT,
        nullable=False,
    )
    tax_amount: Mapped[Decimal] = mapped_column(
        Numeric(
            precision=WHOLESALER_PRODUCT_CONSTANTS.Limits.TAX_AMOUNT_MAX_DIGITS,
            scale=WHOLESALER_PRODUCT_CONSTANTS.Limits.TAX_AMOUNT_DECIMAL_PLACES,
            asdecimal=True,
        ),
        doc=WHOLESALER_PRODUCT_CONSTANTS.Docs.TAX_AMOUNT,
        nullable=False,
    )
    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(
            precision=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_AMOUNT_MAX_DIGITS,
            scale=WHOLESALER_PRODUCT_CONSTANTS.Limits.DISCOUNT_AMOUNT_DECIMAL_PLACES,
            asdecimal=True,
        ),
        doc=WHOLESALER_PRODUCT_CONSTANTS.Docs.DISCOUNT_AMOUNT,
        nullable=False,
    )
    status: Mapped[bool] = mapped_column(
        Boolean,
        doc=WHOLESALER_PRODUCT_CONSTANTS.Docs.STATUS,
        nullable=False,
    )
    date_joined: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        doc="Fecha y hora de la creación del registro.",
        default=lambda: datetime.now(tz=UTC),
        nullable=False,
    )
