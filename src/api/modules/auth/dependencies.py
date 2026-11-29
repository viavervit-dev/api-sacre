from typing import Annotated

from fastapi import Depends

from src.api.modules.auth.repositories import UserRepository
from src.api.modules.auth.repositories.interfaces import IUserRepository
from src.api.settings.database import DBSessionDep


def user_repository(db: DBSessionDep) -> IUserRepository:
    """
    Dependencia que provee el repositorio para gestionar la información base de los usuarios
    en la base de datos.
    """

    return UserRepository(db=db)


# Type alias para inyectar el repositorio base de usuarios.
UserRepositoryDep = Annotated[UserRepository, Depends(user_repository)]
