from typing import Annotated
from uuid import UUID

from fastapi import Depends

from src.api.common.exceptions import (
    AuthenticationFailed,
    UserNotFound,
)
from src.api.modules.auth.constants import ExceptionErrorMessages
from src.api.modules.auth.dependencies import UserRepositoryDep
from src.api.modules.auth.jwt.credentials import TokensDep, TokensOptionalDep
from src.api.modules.auth.jwt.utils import decode_token
from src.api.modules.auth.models import User
from src.api.modules.auth.services.jwt import (
    AuthenticateAdminService,
    GetAuthenticatedUserService,
    LogoutService,
    RefreshTokenService,
)


async def get_user(tokens: TokensDep, user_repo: UserRepositoryDep) -> User:
    """
    Dependencia que resuelve el usuario autenticado a partir del token JWT,
    validando existencia en base de datos y versión de sesión activa.
    """

    access_token, _ = tokens
    payload = decode_token(token=access_token, expected_type="access")
    user_id = UUID(payload["sub"])

    # Buscamos el usuario
    instance = await user_repo.get_user(filters={"id": user_id, "role": payload["user_role"]})

    if not instance:
        raise UserNotFound()

    if instance.session_version != payload["session_version"]:
        raise AuthenticationFailed(message=ExceptionErrorMessages.AUTH_SESSION_EXPIRED.value)

    return instance


# Type alias para inyectar el usuario autenticado como dependencia en endpoints.
UserDep = Annotated[User, Depends(get_user)]


async def get_user_optional(
    tokens: TokensOptionalDep,
    user_repo: UserRepositoryDep,
) -> User | None:
    """
    Dependencia que resuelve el usuario autenticado de forma opcional,
    retornando None si no se proporciona token válido.
    """

    access_token, _ = tokens

    if not access_token:
        return None

    payload = decode_token(token=access_token, expected_type="access")
    user_id = UUID(payload["sub"])

    # Buscamos el usuario
    instance = await user_repo.get_user(filters={"id": user_id, "role": payload["user_role"]})

    if not instance:
        raise UserNotFound()

    if instance.session_version != payload["session_version"]:
        raise AuthenticationFailed(message=ExceptionErrorMessages.AUTH_SESSION_EXPIRED.value)

    return instance


# Type alias para inyectar el usuario autenticado opcional como dependencia.
UserOptionalDep = Annotated[User | None, Depends(get_user_optional)]


def retrieve_user_service() -> type[GetAuthenticatedUserService]:
    """Dependencia que provee la clase del servicio para obtener el usuario autenticado."""

    return GetAuthenticatedUserService


# Type alias para inyectar la clase del servicio de obtención de usuario autenticado.
GetAuthenticatedUserServiceDep = Annotated[
    type[GetAuthenticatedUserService], Depends(retrieve_user_service)
]


def authenticate_admin_service(user_repo: UserRepositoryDep) -> AuthenticateAdminService:
    """Dependencia que provee el servicio encargado de autenticar administradores."""

    return AuthenticateAdminService(user_repo=user_repo)


# Type alias para inyectar el servicio de autenticación de administradores.
AuthenticateAdminServiceDep = Annotated[
    AuthenticateAdminService, Depends(authenticate_admin_service)
]


def logout_service(user_repo: UserRepositoryDep) -> LogoutService:
    """Dependencia que provee el servicio encargado de invalidar sesiones de usuario."""

    return LogoutService(user_repo=user_repo)


# Type alias para inyectar el servicio de cierre de sesión.
LogoutServiceDep = Annotated[LogoutService, Depends(logout_service)]


def refresh_token_service(user_repo: UserRepositoryDep) -> RefreshTokenService:
    """Dependencia que provee el servicio encargado de renovar tokens JWT."""

    return RefreshTokenService(user_repo=user_repo)


# Type alias para inyectar el servicio de renovación de tokens.
RefreshTokenServiceDep = Annotated[RefreshTokenService, Depends(refresh_token_service)]
