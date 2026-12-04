# ruff: noqa: F401
# ruff: noqa: E402

import asyncio
import os
import sys
from logging.config import fileConfig
from pathlib import Path
from typing import Any

# Permite a Python encontrar módulos hermanos dentro de la carpeta alembic/
sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_constraints
import schemas
import sequences
import triggers
from alembic import context
from alembic.runtime.migration import MigrationContext
from dotenv import load_dotenv
from sqlalchemy import create_engine, pool, text
from sqlalchemy.engine import Connection

import src.api.settings.models
from src.api.settings.database import ModelBase
from src.api.settings.parameters import api_parameters

config = context.config


if (
    config.config_file_name is not None
    and config.config_file_name.endswith(".ini")
    and os.path.exists(path=config.config_file_name)
):
    fileConfig(fname=config.config_file_name)

# Metadata de la Base declarativa. Alembic la compara contra el esquema real
# de la BD para determinar qué cambios generar con --autogenerate.
target_metadata = ModelBase.metadata


def include_name(name: str | None, type_: Any, parent_names: Any) -> bool:
    """
    Filtra los objetos para que Alembic no compare ni intente alterar
    esquemas internos propios de PostgreSQL (como pg_catalog, pg_toast, etc.).
    """

    if type_ == "schema":
        if name is None:
            return True

        # Ignorar esquemas internos de PostgreSQL
        if name.startswith("pg_") or name == "information_schema":
            return False

    return True


def reorder_operations(context: MigrationContext, revision: Any, revision_directives: Any) -> None:
    """Reordena las operaciones de migración para garantizar el orden correcto.

    En upgrade:
    1. DROP constraints/triggers (antes de eliminar columnas)
    2. DROP columnas, ADD columnas, ALTER columnas
    3. CREATE constraints/triggers (después de crear columnas)

    En downgrade (orden inverso):
    1. DROP constraints/triggers (antes de eliminar columnas)
    2. DROP columnas, ADD columnas, ALTER columnas
    3. CREATE constraints/triggers (después de crear columnas)

    Este hook se ejecuta después de que todos los comparadores han generado las operaciones.
    """

    for migration_script in revision_directives:
        # Reordenar upgrade
        upgrade_ops = migration_script.upgrade_ops
        drop_constraints_upgrade = []
        create_constraints_upgrade = []
        other_ops_upgrade = []

        for op in upgrade_ops.ops:
            op_type = op.__class__.__name__

            if op_type in ("DropCheckConstraintOp", "DropTriggerOp"):
                drop_constraints_upgrade.append(op)
            elif op_type in ("CreateCheckConstraintOp", "CreateTriggerOp"):
                create_constraints_upgrade.append(op)
            else:
                other_ops_upgrade.append(op)

        # Reconstruir: DROP constraints → otras operaciones → CREATE constraints
        upgrade_ops.ops = drop_constraints_upgrade + other_ops_upgrade + create_constraints_upgrade

        # Reordenar downgrade (mismo orden lógico: DROP antes, CREATE después)
        downgrade_ops = migration_script.downgrade_ops
        drop_constraints_downgrade = []
        create_constraints_downgrade = []
        other_ops_downgrade = []

        for op in downgrade_ops.ops:
            op_type = op.__class__.__name__

            if op_type in ("DropCheckConstraintOp", "DropTriggerOp"):
                drop_constraints_downgrade.append(op)
            elif op_type in ("CreateCheckConstraintOp", "CreateTriggerOp"):
                create_constraints_downgrade.append(op)
            else:
                other_ops_downgrade.append(op)

        # Reconstruir: DROP constraints → otras operaciones → CREATE constraints
        downgrade_ops.ops = (
            drop_constraints_downgrade + other_ops_downgrade + create_constraints_downgrade
        )


def get_database_url() -> str:
    """Obtiene la URL de la base de datos para Alembic."""

    alembic_database_url = api_parameters.alembic_database_url

    if not alembic_database_url:
        raise ValueError(
            "La URL de la base de datos para Alembic no está configurada. "
            "Asegúrate de establecer 'ALEMBIC_DATABASE_URL' en el archivo "
            ".env o en las variables de entorno."
        )

    return alembic_database_url


def run_migrations_offline() -> None:
    """Ejecuta las migraciones en modo `offline`."""

    context.configure(
        url=get_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_schemas=True,
        include_name=include_name,
        process_revision_directives=reorder_operations,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Ejecuta las migraciones en modo `online`."""

    connectable = create_engine(
        url=get_database_url(),
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        # Configuramos el contexto con el filtro de esquemas del sistema
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_schemas=True,
            include_name=include_name,
            process_revision_directives=reorder_operations,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
