# ruff: noqa: E501

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    ARRAY,
    Boolean,
    CheckConstraint,
    DateTime,
    Index,
    Integer,
    Numeric,
    String,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from src.api.modules.inventory.constants.categories import CATEGORY_CONSTANTS
from src.api.modules.inventory.constants.products import PRODUCT_CONSTANTS
from src.api.settings.database import ModelBase

# Constantes para validaciones de campos numéricos
PRICE_NETO_MAX_VALUE = PRODUCT_CONSTANTS.Limits.PRICE_NETO_MAX_VALUE
PRICE_NETO_MIN_VALUE = PRODUCT_CONSTANTS.Limits.PRICE_NETO_MIN_VALUE
PRICE_SALE_MAX_VALUE = PRODUCT_CONSTANTS.Limits.PRICE_SALE_MAX_VALUE
PRICE_SALE_MIN_VALUE = PRODUCT_CONSTANTS.Limits.PRICE_SALE_MIN_VALUE
TAX_AMOUNT_MAX_VALUE = PRODUCT_CONSTANTS.Limits.TAX_AMOUNT_MAX_VALUE
TAX_AMOUNT_MIN_VALUE = PRODUCT_CONSTANTS.Limits.TAX_AMOUNT_MIN_VALUE
STOCK_MAX_VALUE = PRODUCT_CONSTANTS.Limits.STOCK_MAX_VALUE
STOCK_MIN_VALUE = PRODUCT_CONSTANTS.Limits.STOCK_MIN_VALUE
STOCK_HAND_MAX_VALUE = PRODUCT_CONSTANTS.Limits.STOCK_HAND_MAX_VALUE
STOCK_HAND_MIN_VALUE = PRODUCT_CONSTANTS.Limits.STOCK_HAND_MIN_VALUE
STOCK_SALE_MAX_VALUE = PRODUCT_CONSTANTS.Limits.STOCK_SALE_MAX_VALUE
STOCK_SALE_MIN_VALUE = PRODUCT_CONSTANTS.Limits.STOCK_SALE_MIN_VALUE


class Product(ModelBase):
    """Modelo ORM para la gestión de productos del inventario."""

    __tablename__ = "products"
    __table_args__ = (
        Index("ix_products_status_created_at", "status", "created_at"),
        CheckConstraint(
            sqltext=f"price_neto >= {PRICE_NETO_MIN_VALUE} AND price_neto <= {PRICE_NETO_MAX_VALUE}",
            name="price_neto_range",
        ),
        CheckConstraint(
            sqltext=f"price_sale >= {PRICE_SALE_MIN_VALUE} AND price_sale <= {PRICE_SALE_MAX_VALUE}",
            name="price_sale_range",
        ),
        CheckConstraint(
            sqltext=f"tax_amount >= {TAX_AMOUNT_MIN_VALUE} AND tax_amount <= {TAX_AMOUNT_MAX_VALUE}",
            name="tax_amount_range",
        ),
        CheckConstraint(
            sqltext=f"stock >= {STOCK_MIN_VALUE} AND stock <= {STOCK_MAX_VALUE}",
            name="stock_range",
        ),
        CheckConstraint(
            sqltext=f"stock_hand >= {STOCK_HAND_MIN_VALUE} AND stock_hand <= {STOCK_HAND_MAX_VALUE}",
            name="stock_hand_range",
        ),
        CheckConstraint(
            sqltext=f"stock_sale >= {STOCK_SALE_MIN_VALUE} AND stock_sale <= {STOCK_SALE_MAX_VALUE}",
            name="stock_sale_range",
        ),
        {"schema": "inventory"},
    )

    id: Mapped[UUID] = mapped_column(
        doc="Identificador único (UUID v4).",
        server_default=text(text="gen_random_uuid()"),
        default=uuid4,
        primary_key=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(
        String(length=PRODUCT_CONSTANTS.Limits.NAME_MAX_LENGTH),
        doc=PRODUCT_CONSTANTS.Docs.NAME,
        nullable=False,
        unique=True,
    )
    categories: Mapped[list[str]] = mapped_column(
        ARRAY(item_type=String(length=CATEGORY_CONSTANTS.Limits.NAME_MAX_LENGTH)),
        doc=PRODUCT_CONSTANTS.Docs.CATEGORIES,
        nullable=False,
    )
    description_short: Mapped[str] = mapped_column(
        String(length=PRODUCT_CONSTANTS.Limits.DESCRIPTION_SHORT_MAX_LENGTH),
        doc=PRODUCT_CONSTANTS.Docs.DESCRIPTION_SHORT,
        nullable=False,
    )
    description_long: Mapped[str] = mapped_column(
        String(length=PRODUCT_CONSTANTS.Limits.DESCRIPTION_LONG_MAX_LENGTH),
        doc=PRODUCT_CONSTANTS.Docs.DESCRIPTION_LONG,
        nullable=False,
    )
    images: Mapped[list[str]] = mapped_column(
        ARRAY(item_type=String(length=PRODUCT_CONSTANTS.Limits.URL_IMAGES_MAX_LENGTH)),
        doc=PRODUCT_CONSTANTS.Docs.IMAGES,
        nullable=False,
    )
    price_neto: Mapped[Decimal] = mapped_column(
        Numeric(
            precision=PRODUCT_CONSTANTS.Limits.PRICE_NETO_MAX_DIGITS,
            scale=PRODUCT_CONSTANTS.Limits.PRICE_NETO_DECIMAL_PLACES,
            asdecimal=True,
        ),
        doc=PRODUCT_CONSTANTS.Docs.PRICE_NETO,
        nullable=False,
    )
    price_sale: Mapped[Decimal] = mapped_column(
        Numeric(
            precision=PRODUCT_CONSTANTS.Limits.PRICE_SALE_MAX_DIGITS,
            scale=PRODUCT_CONSTANTS.Limits.PRICE_SALE_DECIMAL_PLACES,
            asdecimal=True,
        ),
        doc=PRODUCT_CONSTANTS.Docs.PRICE_SALE,
        nullable=False,
    )
    tax_amount: Mapped[Decimal] = mapped_column(
        Numeric(
            precision=PRODUCT_CONSTANTS.Limits.TAX_AMOUNT_MAX_DIGITS,
            scale=PRODUCT_CONSTANTS.Limits.TAX_AMOUNT_DECIMAL_PLACES,
            asdecimal=True,
        ),
        doc=PRODUCT_CONSTANTS.Docs.TAX_AMOUNT,
        nullable=False,
    )
    stock: Mapped[int] = mapped_column(
        Integer,
        doc=PRODUCT_CONSTANTS.Docs.STOCK,
        nullable=False,
    )
    stock_hand: Mapped[int] = mapped_column(
        Integer,
        doc=PRODUCT_CONSTANTS.Docs.STOCK_HAND,
        nullable=False,
    )
    stock_sale: Mapped[int] = mapped_column(
        Integer,
        doc=PRODUCT_CONSTANTS.Docs.STOCK_SALE,
        nullable=False,
    )
    status: Mapped[bool] = mapped_column(
        Boolean,
        doc=PRODUCT_CONSTANTS.Docs.STATUS,
        nullable=False,
    )
    vat_included: Mapped[bool] = mapped_column(
        Boolean,
        doc=PRODUCT_CONSTANTS.Docs.VAT_INCLUDED,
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
