from src.api.common.exceptions import PermissionDenied
from src.api.modules.auth.jwt.dependencies import UserDep, UserOptionalDep
from src.api.modules.auth.models import User


class UserPermissionChecker:
    """
    Validador de roles y permisos para usuarios autenticados.

    Se instancia con los roles y permisos requeridos, y se usa como dependencia
    en endpoints que necesitan control de acceso basado en roles y permisos específicos.
    """

    def __init__(self, allowed_roles: list[str], permissions: dict[str, str]) -> None:
        self.__allowed_roles = allowed_roles
        self.__permissions = permissions

    async def __call__(self, user: UserDep) -> User:
        """
        Ejecuta la validación de roles y permisos sobre el usuario autenticado.

        Args:
            user: Usuario autenticado inyectado por FastAPI.

        Raises:
            PermissionDenied: Si el rol no está en `allowed_roles` o no cumple el permiso.
        """

        # Verificamos si el rol del usuario es el permitido
        if user.role not in self.__allowed_roles:
            raise PermissionDenied()

        # Verificamos si el usuario tiene el permiso específico requerido
        for role, permission in self.__permissions.items():
            if user.role == role and not user.has_permission(permission_name=permission):
                raise PermissionDenied()

        return user


class UserOptionalPermissionChecker:
    """
    Validador de roles y permisos con soporte para acceso anónimo.

    Similar a `UserPermissionChecker`, pero permite solicitudes sin usuario autenticado
    (retorna `None` en lugar de lanzar excepción). Útil para endpoints que funcionan
    tanto para usuarios autenticados como anónimos.
    """

    def __init__(self, allowed_roles: list[str], permissions: dict[str, str]) -> None:
        self.__allowed_roles = allowed_roles
        self.__permissions = permissions

    async def __call__(self, user: UserOptionalDep) -> User | None:
        """
        Ejecuta la validación de roles y permisos si existe usuario autenticado.

        Args:
            user: Usuario autenticado inyectado por FastAPI, o `None` si no hay tokens.

        Raises:
            PermissionDenied: Si habiendo usuario, su rol no está en `allowed_roles`
                o no cumple el permiso.
        """

        if not user:
            return None

        # Verificamos si el rol del usuario es el permitido
        if user.role not in self.__allowed_roles:
            raise PermissionDenied()

        # Verificamos si el usuario tiene el permiso específico requerido
        for role, permission in self.__permissions.items():
            if user.role == role and not user.has_permission(permission_name=permission):
                raise PermissionDenied()

        return user
