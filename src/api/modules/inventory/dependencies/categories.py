from typing import Annotated

from fastapi import Depends

from src.api.modules.inventory.repositories import CategoryRepository
from src.api.modules.inventory.services.categories import (
    CreateService,
    DeleteService,
    GetListService,
    UpdateService,
)
from src.api.settings.database import DBSessionDep


def category_repository(db: DBSessionDep) -> CategoryRepository:
    """
    Dependencia que provee el repositorio para gestionar categorías de productos en base de datos.
    """

    return CategoryRepository(db=db)


CategoryRepositoryDep = Annotated[CategoryRepository, Depends(category_repository)]


def get_list_service(category_repo: CategoryRepositoryDep) -> GetListService:
    """Dependencia que provee el servicio encargado de listar categorías de forma paginada."""

    return GetListService(category_repo=category_repo)


GetListServiceDep = Annotated[GetListService, Depends(get_list_service)]


def create_service(category_repo: CategoryRepositoryDep) -> CreateService:
    """Dependencia que provee el servicio encargado de registrar nuevas categorías."""

    return CreateService(category_repo=category_repo)


CreateServiceDep = Annotated[CreateService, Depends(create_service)]


def delete_service(category_repo: CategoryRepositoryDep) -> DeleteService:
    """Dependencia que provee el servicio encargado de eliminar categorías existentes."""

    return DeleteService(category_repo=category_repo)


DeleteServiceDep = Annotated[DeleteService, Depends(delete_service)]


def update_service(category_repo: CategoryRepositoryDep) -> UpdateService:
    """Dependencia que provee el servicio encargado de actualizar datos de categorías."""

    return UpdateService(category_repo=category_repo)


UpdateServiceDep = Annotated[UpdateService, Depends(update_service)]
