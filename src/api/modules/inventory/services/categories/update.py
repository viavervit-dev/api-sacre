from uuid import UUID

from fastapi.exceptions import RequestValidationError

from src.api.common.exceptions import ResourceNotFound
from src.api.modules.inventory.constants.categories import CATEGORY_CONSTANTS
from src.api.modules.inventory.dto.categories import CategoryAdminDTO, UpdateCategoryDTO
from src.api.modules.inventory.repositories.interfaces import ICategoryRepository


class UpdateService:
    """Servicio encargado de la actualización de categorías de productos."""

    def __init__(self, category_repo: ICategoryRepository) -> None:
        self.__category_repo = category_repo

    async def update(
        self,
        data: UpdateCategoryDTO,
        category_id: UUID,
    ) -> CategoryAdminDTO:
        """
        Actualiza una categoría tras validar las reglas de negocio del dominio.

        Raises:
            RequestValidationError: Si falla alguna validación de las reglas de negocio.
            ResourceNotFound: Si la categoría no existe en la base de datos.
        """

        # Validar que la categoría exista en la base de datos
        category = await self.__category_repo.get_category_by_id(id=category_id)

        if not category:
            raise ResourceNotFound()

        # Ejecutamos validaciones de las reglas de negocio
        await self.__run_business_validations(data=data)

        # Actualizar el producto en la base de datos
        updated_category = await self.__category_repo.update_category(
            data=data.model_dump(exclude_unset=True),
            instance=category,
        )

        return CategoryAdminDTO.model_construct(**updated_category.to_dict())

    async def __run_business_validations(self, data: UpdateCategoryDTO) -> None:
        """
        Ejecuta las validaciones de reglas de negocio previas a la actualización.

        Raises:
            RequestValidationError: Si falla alguna validación de las reglas de negocio.
        """

        # Validar que el nombre de la categoría no esté registrado en la base de datos
        if data.name:
            exists = await self.__category_repo.exists_category(filters={"name": data.name})

            if exists:
                raise RequestValidationError(
                    errors=[
                        {
                            "loc": ("body", "name"),
                            "msg": CATEGORY_CONSTANTS.Errors.NAME_IN_USE,
                            "type": "domain_validation",
                        }
                    ]
                )
