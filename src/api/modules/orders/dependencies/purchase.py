from typing import Annotated

from fastapi import Depends

from src.api.common.payment.dependencies import CreatePaymentLinkServiceDep
from src.api.modules.auth.jwt.dependencies import UserRepositoryDep
from src.api.modules.inventory.dependencies.products import ProductRepositoryDep
from src.api.modules.inventory.dependencies.wholesaler_product import (
    WholesalerProductRepositoryDep,
)
from src.api.modules.orders.dependencies.order import OrderRepositoryDep
from src.api.modules.orders.services.purchase import CreateOrderWholesalerService


def create_order_wholesaler_service(
    create_payment_link_service: CreatePaymentLinkServiceDep,
    order_repo: OrderRepositoryDep,
    user_repo: UserRepositoryDep,
    product_repo: ProductRepositoryDep,
    wholesaler_product_repo: WholesalerProductRepositoryDep,
) -> CreateOrderWholesalerService:
    """
    Dependencia que provee el servicio encargado de registrar órdenes de compra para
    clientes mayoristas.
    """

    return CreateOrderWholesalerService(
        create_payment_link_service=create_payment_link_service,
        wholesaler_product_repo=wholesaler_product_repo,
        product_repo=product_repo,
        order_repo=order_repo,
        user_repo=user_repo,
    )


# Type alias para inyectar el servicio de creación de órdenes de compra para clientes mayoristas.
CreateOrderWholesalerServiceDep = Annotated[
    CreateOrderWholesalerService, Depends(create_order_wholesaler_service)
]
