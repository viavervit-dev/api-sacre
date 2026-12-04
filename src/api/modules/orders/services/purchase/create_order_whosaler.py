import asyncio
import logging
from datetime import UTC, datetime
from uuid import UUID

from fastapi.exceptions import RequestValidationError

from src.api.common.exceptions import DomainRuleViolation, ResourceNotFound
from src.api.common.payment.services import CreatePaymentLinkService
from src.api.common.utils import FinancialCalculationsMixin
from src.api.modules.auth.constants import UserRoles
from src.api.modules.auth.repositories.interfaces import IUserRepository
from src.api.modules.inventory.repositories.interfaces import (
    IProductRepository,
    IWholesalerProductRepository,
)
from src.api.modules.orders.constants.order import ORDER_CONSTANTS, OrderStatus
from src.api.modules.orders.dto.order import (
    CreateOrderDTO,
    ReadCustomerDataDTO,
    ReadOrderDTO,
    ReadProductDataDTO,
)
from src.api.modules.orders.repositories.interfaces import IOrderRepository

logger = logging.getLogger(__name__)


class CreateOrderWholesalerService(FinancialCalculationsMixin):
    """Servicio encargado de la creación de órdenes de compra para clientes mayoristas."""

    def __init__(
        self,
        wholesaler_product_repo: IWholesalerProductRepository,
        product_repo: IProductRepository,
        order_repo: IOrderRepository,
        create_payment_link_service: CreatePaymentLinkService,
        user_repo: IUserRepository,
    ) -> None:
        self.__wholesaler_product_repo = wholesaler_product_repo
        self.__product_repo = product_repo
        self.__order_repo = order_repo
        self.__user_repo = user_repo
        self.__create_payment_link_service = create_payment_link_service

    async def create(self, data: CreateOrderDTO, wholesaler_id: UUID) -> tuple[ReadOrderDTO, str]:
        """
        Crea una nueva orden de compra para un cliente mayorista.

        Returns:
            tuple[ReadOrderDTO, str]: Una tupla que contiene el DTO de la orden creada y
                el enlace de pago generado por el servicio de pagos.

        Raises:
            ResourceNotFound: Si el cliente mayorista no existe en la base de datos.
            RequestValidationError: Si falla alguna validación de las reglas de negocio.
        """

        # Validar que el cliente mayorista exista
        user = await self.__user_repo.get_user(
            filters={"id": wholesaler_id, "role": UserRoles.WHOLESALER.value},
            load_permissions=False,
        )

        if not user:
            raise ResourceNotFound()

        # Ejecutar validaciones de las reglas de negocio
        await self.__run_business_validations(data=data)

        # Establecer el estado inicial de algunos campos (sin link todavía)
        order_data = data.model_dump()
        order_data["order_number"] = await self.__order_repo.get_next_order_number()

        # Capturar la instantánea (snapshot) de los datos del cliente
        order_data["customer_data"] = {
            "id": user.id,
            "name_or_company_name": user.wholesaler.name_or_company_name,
            "extra_contacts": user.wholesaler.extra_contacts,
            "location": user.wholesaler.location,
            "phone": user.wholesaler.phone,
            "ruc": user.wholesaler.ruc,
            "email": user.email,
        }

        # Reservamos la orden en la base de datos
        try:
            order_data["status"] = OrderStatus.CREATED
            order_data["status_history"] = {
                OrderStatus.CREATED: datetime.now(tz=UTC).isoformat(),
            }
            order = await self.__order_repo.create_order(data=order_data)
        except DomainRuleViolation as exc:
            raise RequestValidationError(
                errors=[
                    {
                        "loc": ("body", "idempotency_key"),
                        "msg": ORDER_CONSTANTS.Errors.IDEMPOTENCY_KEY_EXISTS,
                        "type": "domain_validation",
                    }
                ]
            ) from exc

        # Llamada externa al servicio de pagos
        try:
            payment_link = await self.__create_payment_link_service.create(order_data=order_data)
            order = await self.__order_repo.add_status_event(
                order=order,
                status=OrderStatus.PENDING_PAYMENT,
                timestamp=datetime.now(tz=UTC).isoformat(),
            )
        except Exception:
            try:
                await self.__order_repo.cancel_order(
                    cancelled_at=datetime.now(tz=UTC).isoformat(),
                    order=order,
                )
            except Exception as cleanup_exc:
                logger.error(
                    "No se pudo cancelar la orden %s tras fallo en pasarela: %s",
                    order.order_number,
                    cleanup_exc,
                    exc_info=True,
                )

            raise

        # Extraer estructuras anidadas para instanciar el DTO de respuesta
        order_data = order.to_dict()
        customer_data = order_data.pop("customer_data")
        product_data = order_data.pop("product_data")
        response = ReadOrderDTO.model_construct(
            **order_data,
            customer_data=ReadCustomerDataDTO.model_construct(**customer_data),
            items=[ReadProductDataDTO.model_construct(**p) for p in product_data],
        )

        return response, payment_link

    async def __run_business_validations(self, data: CreateOrderDTO) -> None:
        """
        Ejecuta las validaciones de negocio previas a la creación de una orden.

        Raises:
            RequestValidationError: Si falla alguna validación de las reglas de negocio.
        """

        errors: list[dict] = []

        # Recopilar IDs de productos para consulta en lote
        product_ids = [item.id for item in data.items]

        # Ejecutar concurrentemente: idempotencia + búsqueda en ambos catálogos
        idempotency_exists, regular_products, wholesaler_products = await asyncio.gather(
            self.__order_repo.exists_order(
                filters={"idempotency_key": data.idempotency_key},
            ),
            self.__product_repo.get_products_by_ids(ids=product_ids),
            self.__wholesaler_product_repo.get_products_by_ids(ids=product_ids),
        )

        # 1. Validar que la idempotency_key no exista en la base de datos
        if idempotency_exists:
            raise RequestValidationError(
                errors=[
                    {
                        "loc": ("body", "idempotency_key"),
                        "msg": ORDER_CONSTANTS.Errors.IDEMPOTENCY_KEY_EXISTS,
                        "type": "domain_validation",
                    }
                ]
            )

        # Unificar ambos catálogos en un solo mapa para acceso por ID
        db_products_map = {product.id: product for product in regular_products}
        db_products_map.update({product.id: product for product in wholesaler_products})  # type: ignore

        # Acumuladores para validación de totales de la orden
        item_totals: list = []
        item_taxes: list = []

        for idx, item in enumerate(data.items):
            db_product = db_products_map.get(item.id)

            # 2. Validar que el producto exista en la base de datos
            if db_product is None:
                errors.append(
                    {
                        "loc": ("body", "items", idx, "id"),
                        "msg": ORDER_CONSTANTS.Errors.PRODUCT_NOT_FOUND,
                        "type": "domain_validation",
                    }
                )
                continue

            # 3. Validar que el nombre (descripción) coincida con el registro en BD
            if item.descripcion != db_product.name:
                errors.append(
                    {
                        "loc": ("body", "items", idx, "descripcion"),
                        "msg": ORDER_CONSTANTS.Errors.DESCRIPTION_MISMATCH,
                        "type": "domain_validation",
                    }
                )

            # 3. Validar que el precio neto coincida con el registro en BD
            if item.price_neto != db_product.price_neto:
                errors.append(
                    {
                        "loc": ("body", "items", idx, "price_neto"),
                        "msg": ORDER_CONSTANTS.Errors.PRICE_NETO_MISMATCH,
                        "type": "domain_validation",
                    }
                )

            # 4. Validar que el total del ítem sea correcto: units × price_neto
            expected_item_total = self.multiply(
                value=item.price_neto,
                multiplier=item.units,
            )
            if item.total != expected_item_total:
                errors.append(
                    {
                        "loc": ("body", "items", idx, "total"),
                        "msg": ORDER_CONSTANTS.Errors.TOTAL_PRODUCT_INVALID,
                        "type": "domain_validation",
                    }
                )

            # Acumular para validación de totales de la orden
            item_totals.append(item.total)
            item_taxes.append(item.tax_amount)

        # 5. Validar totales de la orden
        calculated_subtotal = self.sum(item_totals)
        calculated_taxes = self.sum(item_taxes)
        calculated_total = self.sum([calculated_subtotal, calculated_taxes])

        if data.total_excluding_taxes != calculated_subtotal:
            errors.append(
                {
                    "loc": ("body", "total_excluding_taxes"),
                    "msg": ORDER_CONSTANTS.Errors.SUBTOTAL_INVALID,
                    "type": "domain_validation",
                }
            )

        if data.total_taxes != calculated_taxes:
            errors.append(
                {
                    "loc": ("body", "total_taxes"),
                    "msg": ORDER_CONSTANTS.Errors.TAX_AMOUNT_INVALID,
                    "type": "domain_validation",
                }
            )

        if data.total != calculated_total:
            errors.append(
                {
                    "loc": ("body", "total"),
                    "msg": ORDER_CONSTANTS.Errors.TOTAL_INVALID,
                    "type": "domain_validation",
                }
            )

        if errors:
            raise RequestValidationError(errors=errors)
