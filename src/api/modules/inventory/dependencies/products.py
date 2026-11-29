from typing import Annotated

from fastapi import Depends

from src.api.modules.inventory.dependencies.categories import CategoryRepositoryDep
from src.api.modules.inventory.repositories import ProductRepository
from src.api.modules.inventory.services.products import (
    CreateService,
    DeleteService,
    GetListService,
    GetService,
    UpdateService,
)
from src.api.settings.database import DBSessionDep


def product_repository(db: DBSessionDep) -> ProductRepository:
    """
    Dependencia que provee el repositorio para gestionar productos del catálogo en base de datos.
    """

    return ProductRepository(db=db)


# Type alias para inyectar el repositorio de productos.
ProductRepositoryDep = Annotated[ProductRepository, Depends(product_repository)]


def get_list_service(product_repo: ProductRepositoryDep) -> GetListService:
    """Dependencia que provee el servicio encargado de listar productos de forma paginada."""

    return GetListService(product_repo=product_repo)


# Type alias para inyectar el servicio de listado de productos.
GetListServiceDep = Annotated[GetListService, Depends(get_list_service)]


def get_service(product_repo: ProductRepositoryDep) -> GetService:
    """Dependencia que provee el servicio encargado de consultar el detalle de un producto."""

    return GetService(product_repo=product_repo)


# Type alias para inyectar el servicio de consulta de detalle de producto.
GetServiceDep = Annotated[GetService, Depends(get_service)]


def create_service(
    product_repo: ProductRepositoryDep,
    category_repo: CategoryRepositoryDep,
) -> CreateService:
    """Dependencia que provee el servicio encargado de registrar productos."""

    return CreateService(product_repo=product_repo, category_repo=category_repo)


# Type alias para inyectar el servicio de registro de productos.
CreateServiceDep = Annotated[CreateService, Depends(create_service)]


def update_service(
    product_repo: ProductRepositoryDep,
    category_repo: CategoryRepositoryDep,
) -> UpdateService:
    """Dependencia que provee el servicio encargado de actualizar datos de productos."""

    return UpdateService(product_repo=product_repo, category_repo=category_repo)


# Type alias para inyectar el servicio de actualización de productos.
UpdateServiceDep = Annotated[UpdateService, Depends(update_service)]


def delete_service(product_repo: ProductRepositoryDep) -> DeleteService:
    """Dependencia que provee el servicio encargado de eliminar productos existentes."""

    return DeleteService(product_repo=product_repo)


# Type alias para inyectar el servicio de eliminación de productos.
DeleteServiceDep = Annotated[DeleteService, Depends(delete_service)]
