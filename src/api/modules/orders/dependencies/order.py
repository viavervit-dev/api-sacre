from typing import Annotated

from fastapi import Depends

from src.api.modules.orders.repositories import OrderRepository
from src.api.modules.orders.services import GetListService, GetService
from src.api.settings.database import DBSessionDep


def order_repository(db: DBSessionDep) -> OrderRepository:
    """
    Dependencia que provee el repositorio para gestionar órdenes de compra en la base de datos.
    """

    return OrderRepository(db=db)


# Type alias para inyectar el repositorio de órdenes.
OrderRepositoryDep = Annotated[OrderRepository, Depends(order_repository)]


def get_list_service(order_repo: OrderRepositoryDep) -> GetListService:
    """
    Dependencia que provee el servicio encargado de listar órdenes de compra de forma paginada.
    """

    return GetListService(order_repo=order_repo)


# Type alias para inyectar el servicio de listado de órdenes.
GetListServiceDep = Annotated[GetListService, Depends(get_list_service)]


def get_service(order_repo: OrderRepositoryDep) -> GetService:
    """
    Dependencia que provee el servicio encargado de consultar el detalle de una orden de compra.
    """

    return GetService(order_repo=order_repo)


# Type alias para inyectar el servicio de consulta de detalle de una orden.
GetServiceDep = Annotated[GetService, Depends(get_service)]
