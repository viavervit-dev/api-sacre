from typing import Annotated

from fastapi import Depends, Request

from src.api.common.exceptions import MissingJWT
from src.api.modules.auth.constants import ExceptionErrorMessages


class JWTAuthentication:
    """
    Extractor de tokens JWT de acceso y actualización desde cookies HTTP.

    Se instancia con `auto_error` para controlar si la ausencia de tokens
    debe lanzar excepción o retornar `None`. Se usa como dependencia en
    endpoints que necesitan extraer credenciales de las cookies.
    """

    def __init__(self, auto_error: bool = True) -> None:
        self.auto_error = auto_error

    async def __call__(self, request: Request) -> tuple[str | None, str | None]:
        """
        Extrae los tokens JWT de las cookies de la solicitud HTTP.

        Args:
            request: Solicitud HTTP de FastAPI con las cookies a inspeccionar.

        Returns:
            tuple[str | None, str | None]: Tupla `(access_token, refresh_token)`.
                Cada elemento es `None` si la cookie no existe y `auto_error` es `False`.

        Raises:
            MissingJWT: Si `auto_error` es `True` y falta alguno de los tokens requeridos.
        """

        # Extraer tokens exclusivamente de las cookies
        access_token = request.cookies.get("access_token", None)
        refresh_token = request.cookies.get("refresh_token", None)

        if not access_token and self.auto_error:
            raise MissingJWT(message=ExceptionErrorMessages.ACCESS_JWT_MISSING.value)
        if not refresh_token and self.auto_error:
            raise MissingJWT(message=ExceptionErrorMessages.REFRESH_JWT_MISSING.value)

        return access_token, refresh_token


# Instancia opcional para flujos donde permitimos usuarios anónimos
get_tokens_optional = JWTAuthentication(auto_error=False)
# Type alias para inyectar tokens opcionales (acceso y actualización) como dependencia.
TokensOptionalDep = Annotated[tuple[str | None, str | None], Depends(get_tokens_optional)]

# Instancia estricta para flujos donde se requieren usuarios autenticados
get_tokens = JWTAuthentication(auto_error=True)
# Type alias para inyectar tokens obligatorios (acceso y actualización) como dependencia.
TokensDep = Annotated[tuple[str, str], Depends(get_tokens)]
