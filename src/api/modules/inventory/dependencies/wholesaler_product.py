from typing import Annotated

from fastapi import Depends

from src.api.modules.auth.jwt.dependencies import UserRepositoryDep
from src.api.modules.inventory.dependencies.categories import CategoryRepositoryDep
from src.api.modules.inventory.repositories import WholesalerProductRepository
from src.api.modules.inventory.services.wholesaler_product import (
    CreateService,
    DeleteService,
    GetListService,
    GetService,
    UpdateService,
)
from src.api.settings.database import DBSessionDep


def wholesaler_product_repository(db: DBSessionDep) -> WholesalerProductRepository:
    """
    Dependencia que provee el repositorio para gestionar productos de clientes mayoristas
    en base de datos.
    """

    return WholesalerProductRepository(db=db)


# Type alias para inyectar el repositorio de productos de clientes mayoristas.
WholesalerProductRepositoryDep = Annotated[
    WholesalerProductRepository, Depends(wholesaler_product_repository)
]


def get_list_service(wholesaler_product_repo: WholesalerProductRepositoryDep) -> GetListService:
    """
    Dependencia que provee el servicio encargado de listar productos de clientes mayoristas de
    forma paginada.
    """

    return GetListService(wholesaler_product_repo=wholesaler_product_repo)


# Type alias para inyectar el servicio de listado de productos de clientes mayoristas.
GetListServiceDep = Annotated[GetListService, Depends(get_list_service)]


def get_service(
    wholesaler_product_repo: WholesalerProductRepositoryDep,
    user_repo: UserRepositoryDep,
) -> GetService:
    """
    Dependencia que provee el servicio encargado de consultar el detalle de un producto de
    clientes mayoristas.
    """

    return GetService(wholesaler_product_repo=wholesaler_product_repo, user_repo=user_repo)


# Type alias para inyectar el servicio de consulta de detalle de producto de cliente mayorista.
GetServiceDep = Annotated[GetService, Depends(get_service)]


def create_service(
    user_repo: UserRepositoryDep,
    category_repo: CategoryRepositoryDep,
    wholesaler_product_repo: WholesalerProductRepositoryDep,
) -> CreateService:
    """
    Dependencia que provee el servicio encargado de registrar productos de clientes mayoristas.
    """

    return CreateService(
        category_repo=category_repo,
        wholesaler_product_repo=wholesaler_product_repo,
        user_repo=user_repo,
    )


# Type alias para inyectar el servicio de registro de productos de clientes mayoristas.
CreateServiceDep = Annotated[CreateService, Depends(create_service)]


def update_service(
    category_repo: CategoryRepositoryDep,
    wholesaler_product_repo: WholesalerProductRepositoryDep,
) -> UpdateService:
    """
    Dependencia que provee el servicio encargado de actualizar datos de productos de
    clientes mayoristas.
    """

    return UpdateService(
        category_repo=category_repo,
        wholesaler_product_repo=wholesaler_product_repo,
    )


# Type alias para inyectar el servicio de actualización de productos de clientes mayoristas.
UpdateServiceDep = Annotated[UpdateService, Depends(update_service)]


def delete_service(
    wholesaler_product_repo: WholesalerProductRepositoryDep,
) -> DeleteService:
    """
    Dependencia que provee el servicio encargado de eliminar productos de clientes
    mayoristas existentes.
    """

    return DeleteService(wholesaler_product_repo=wholesaler_product_repo)


# Type alias para inyectar el servicio de eliminación de productos de clientes mayoristas.
DeleteServiceDep = Annotated[DeleteService, Depends(delete_service)]
