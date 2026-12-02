from decimal import Decimal
from uuid import UUID

from fastapi.exceptions import RequestValidationError

from src.api.common.exceptions import ResourceNotFound
from src.api.common.utils import FinancialCalculationsMixin
from src.api.modules.inventory.constants.wholesaler_product import WHOLESALER_PRODUCT_CONSTANTS
from src.api.modules.inventory.dto.wholesaler_product import (
    UpdateWholesalerProductDTO,
    WholesalerProductAdminDTO,
)
from src.api.modules.inventory.repositories.interfaces import (
    ICategoryRepository,
    IWholesalerProductRepository,
)


class UpdateService(FinancialCalculationsMixin):
    """Servicio encargado de la actualización de productos para clientes mayoristas."""

    def __init__(
        self,
        wholesaler_product_repo: IWholesalerProductRepository,
        category_repo: ICategoryRepository,
    ) -> None:
        self.__wholesaler_product_repo = wholesaler_product_repo
        self.__category_repo = category_repo

    async def update(
        self,
        data: UpdateWholesalerProductDTO,
        product_id: UUID,
    ) -> WholesalerProductAdminDTO:
        """
        Actualiza un producto para un cliente mayorista.

        Raises:
            RequestValidationError: Si falla alguna validación de las reglas de negocio.
            ResourceNotFound: Si el producto no existe en la base de datos.
        """

        # Validar que el producto exista en la base de datos
        product = await self.__wholesaler_product_repo.get_product_by_id(id=product_id)

        if not product:
            raise ResourceNotFound()

        # Ejecutamos validaciones de las reglas de negocio
        await self.__run_business_validations(data=data)

        product_data = data.model_dump(exclude_unset=True)

        # Ajustamos la información comercial del producto según si el precio de venta incluye IVA
        vat_included: bool | None = product_data.get("vat_included")
        price_sale: Decimal | None = product_data.get("price_sale")
        discount: Decimal | None = product_data.get("discount")

        if vat_included is None:
            pass
        elif vat_included:
            product_data["price_neto"] = self.calculate_price_neto(
                price_sale=price_sale or product.price_sale,
            )
            product_data["discount_amount"] = self.calculate_discount_amount(
                amount=product_data["price_neto"],
                discount=discount or product.discount,
            )
            product_data["price_neto"] = (
                product_data["price_neto"] - product_data["discount_amount"]
            )
            product_data["tax_amount"] = (
                (price_sale or product.price_sale) - product_data["price_neto"]  # fmt: off
            )
        else:
            product_data["price_neto"] = price_sale or product.price_sale
            product_data["discount_amount"] = self.calculate_discount_amount(
                amount=product_data["price_neto"],
                discount=discount or product.discount,
            )
            product_data["price_neto"] = (
                product_data["price_neto"] - product_data["discount_amount"]
            )
            product_data["tax_amount"] = Decimal(value="0.0")

        # Actualizar el producto en la base de datos
        updated_product = await self.__wholesaler_product_repo.update_product(
            data=product_data,
            instance=product,
        )

        return WholesalerProductAdminDTO.model_construct(**updated_product.to_dict())

    async def __run_business_validations(self, data: UpdateWholesalerProductDTO) -> None:
        """
        Ejecuta las validaciones de negocio previas a la actualización del producto.

        Raises:
            RequestValidationError: Si falla alguna validación de las reglas de negocio.
        """

        errors = []

        # Validar que el nombre del producto no esté registrado en la base de datos
        if data.name:
            exists = await self.__wholesaler_product_repo.exists_product(
                filters={"name": data.name},
            )

            if exists:
                errors.append(
                    {
                        "loc": ("body", "name"),
                        "msg": WHOLESALER_PRODUCT_CONSTANTS.Errors.NAME_IN_USE,
                        "type": "domain_validation",
                    }
                )

        # Validar que cada categoría exista en la base de datos
        if data.categories:
            for i, category in enumerate(data.categories):
                exists = await self.__category_repo.exists_category(filters={"name": category})

                if not exists:
                    errors.append(
                        {
                            "loc": ("body", "categories", i),  # type: ignore
                            "msg": WHOLESALER_PRODUCT_CONSTANTS.Errors.CATEGORY_NOT_FOUND,
                            "type": "domain_validation",
                        }
                    )

        if errors:
            raise RequestValidationError(errors=errors)
