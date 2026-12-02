from decimal import Decimal
from uuid import UUID

from fastapi.exceptions import RequestValidationError

from src.api.common.exceptions import ResourceNotFound
from src.api.common.utils import FinancialCalculationsMixin
from src.api.modules.auth.constants import UserRoles
from src.api.modules.auth.repositories.interfaces import IUserRepository
from src.api.modules.inventory.constants.wholesaler_product import WHOLESALER_PRODUCT_CONSTANTS
from src.api.modules.inventory.dto.wholesaler_product import (
    CreateWholesalerProductDTO,
    WholesalerProductAdminDTO,
)
from src.api.modules.inventory.models import WholesalerProduct
from src.api.modules.inventory.repositories.interfaces import (
    ICategoryRepository,
    IWholesalerProductRepository,
)


class CreateService(FinancialCalculationsMixin):
    """Servicio encargado de la creación de productos para clientes mayoristas."""

    def __init__(
        self,
        user_repo: IUserRepository,
        wholesaler_product_repo: IWholesalerProductRepository,
        category_repo: ICategoryRepository,
    ) -> None:
        self.__user_repo = user_repo
        self.__wholesaler_product_repo = wholesaler_product_repo
        self.__category_repo = category_repo

    async def add_product(
        self,
        data: CreateWholesalerProductDTO,
        wholesaler_id: UUID,
    ) -> WholesalerProductAdminDTO:
        """
        Crea un producto asignado a un cliente mayorista.

        Raises:
            ResourceNotFound: Si el cliente mayorista no existe en la base de datos.
            RequestValidationError: Si falla alguna validación de las reglas de negocio.
        """

        # Validar que el cliente mayorista exista en la base de datos
        user = await self.__user_repo.get_user(
            filters={"id": wholesaler_id, "role": UserRoles.WHOLESALER.value},
            load_permissions=False,
        )

        if not user:
            raise ResourceNotFound()

        # Creamos el producto
        product = await self.__create_product(data=data, wholesaler_id=wholesaler_id)

        return WholesalerProductAdminDTO.model_construct(**product.to_dict())

    async def __create_product(
        self,
        data: CreateWholesalerProductDTO,
        wholesaler_id: UUID,
    ) -> WholesalerProduct:
        """
        Crea un nuevo producto para un cliente mayorista.

        Raises:
            RequestValidationError: Si falla alguna validacion de negocio.
        """

        # Ejecutamos validaciones de las reglas de negocio
        await self.__run_business_validations(data=data)

        # Inicializar algunos valores por defecto
        product_data = data.model_dump()
        product_data["status"] = True

        # Calcular la información comercial del producto según si el precio de venta incluye IVA
        if product_data["vat_included"]:
            product_data["price_neto"] = self.calculate_price_neto(
                price_sale=product_data["price_sale"],
            )
            product_data["discount_amount"] = self.calculate_discount_amount(
                amount=product_data["price_neto"],
                discount=product_data["discount"],
            )
            product_data["price_neto"] = (
                product_data["price_neto"] - product_data["discount_amount"]
            )
            product_data["tax_amount"] = product_data["price_sale"] - product_data["price_neto"]
        else:
            product_data["price_neto"] = product_data["price_sale"]
            product_data["discount_amount"] = self.calculate_discount_amount(
                amount=product_data["price_neto"],
                discount=product_data["discount"],
            )
            product_data["price_neto"] = (
                product_data["price_neto"] - product_data["discount_amount"]
            )
            product_data["tax_amount"] = Decimal(value="0.0")

        return await self.__wholesaler_product_repo.create_product(
            wholesaler_id=wholesaler_id,
            data=product_data,
        )

    async def __run_business_validations(self, data: CreateWholesalerProductDTO) -> None:
        """
        Ejecuta las validaciones de negocio previas al registro del producto.

        Raises:s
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
