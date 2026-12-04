# ruff: noqa: E501
# ruff: noqa: W291

import re
from typing import Any, cast

from alembic.autogenerate import comparators, renderers
from alembic.autogenerate.api import AutogenContext
from alembic.operations import MigrateOperation, Operations
from alembic.operations.ops import UpgradeOps
from sqlalchemy import inspect


def normalize_sql(sql_text: str) -> str:
    """Normaliza SQL para comparación semántica, ignorando diferencias de formato de PostgreSQL."""

    normalized = sql_text
    # Remover casts de PostgreSQL (::type)
    normalized = re.sub(r"::\w+", "", normalized)
    # Normalizar literales numéricos: 0.00 -> 0, 10.50 -> 10.5, etc.
    normalized = re.sub(r"(\d+)\.0+(?!\d)", r"\1", normalized)  # 10.00 -> 10
    normalized = re.sub(r"(\d+\.\d+?)0+(?=\s|$|[<>=])", r"\1", normalized)  # 10.50 -> 10.5
    # Normalizar espacios en blanco
    normalized = re.sub(r"\s+", " ", normalized)
    # Remover espacios alrededor de operadores
    normalized = re.sub(r"\s*([<>=!]+)\s*", r" \1 ", normalized)
    normalized = re.sub(r"\s+(AND|OR)\s+", r" \1 ", normalized, flags=re.IGNORECASE)
    return normalized.strip()


@Operations.register_operation(name="create_check_constraint")
class CreateCheckConstraintOp(MigrateOperation):
    """Operación de migración para crear un CheckConstraint."""

    def __init__(
        self, constraint_name: str, table_name: str, condition: str, schema: str | None = None
    ) -> None:
        self.constraint_name = constraint_name
        self.table_name = table_name
        self.condition = condition
        self.schema = schema

    @classmethod
    def create_check_constraint(
        cls,
        operations: Any,
        constraint_name: str,
        table_name: str,
        condition: str,
        schema: str | None = None,
    ) -> Any:
        """Crea un CheckConstraint en la base de datos."""

        return operations.invoke(
            cls(
                constraint_name=constraint_name,
                table_name=table_name,
                condition=condition,
                schema=schema,
            )
        )

    def reverse(self) -> DropCheckConstraintOp:
        """Devuelve la operación inversa para eliminar el CheckConstraint."""

        return DropCheckConstraintOp(
            constraint_name=self.constraint_name, table_name=self.table_name, schema=self.schema
        )


@Operations.register_operation(name="drop_check_constraint")
class DropCheckConstraintOp(MigrateOperation):
    """Operación de migración para eliminar un CheckConstraint."""

    def __init__(
        self,
        constraint_name: str,
        table_name: str,
        schema: str | None = None,
        condition: str | None = None,
    ) -> None:
        self.constraint_name = constraint_name
        self.table_name = table_name
        self.schema = schema
        self.condition = condition

    @classmethod
    def drop_check_constraint(
        cls,
        operations: Any,
        constraint_name: str,
        table_name: str,
        schema: str | None = None,
    ) -> Any:
        """Elimina un CheckConstraint de la base de datos."""

        return operations.invoke(
            cls(constraint_name=constraint_name, table_name=table_name, schema=schema)
        )

    def reverse(self) -> CreateCheckConstraintOp:
        """Devuelve la operación inversa para recrear el CheckConstraint."""

        if self.condition is None:
            msg = "Cannot reverse drop_check_constraint without the original condition"
            raise NotImplementedError(msg)

        return CreateCheckConstraintOp(
            constraint_name=self.constraint_name,
            table_name=self.table_name,
            condition=self.condition,
            schema=self.schema,
        )


@Operations.implementation_for(CreateCheckConstraintOp)
def create_check_constraint_impl(
    operations: Operations, operation: CreateCheckConstraintOp
) -> None:
    """Ejecuta la creación de un CheckConstraint en la base de datos."""

    schema_prefix = f'"{operation.schema}".' if operation.schema else ""
    operations.execute(
        f'ALTER TABLE {schema_prefix}"{operation.table_name}" '
        f'ADD CONSTRAINT "{operation.constraint_name}" CHECK ({operation.condition})'
    )


@Operations.implementation_for(DropCheckConstraintOp)
def drop_check_constraint_impl(operations: Operations, operation: DropCheckConstraintOp) -> None:
    """Ejecuta la eliminación de un CheckConstraint en la base de datos."""

    schema_prefix = f'"{operation.schema}".' if operation.schema else ""
    operations.execute(
        f'ALTER TABLE {schema_prefix}"{operation.table_name}" DROP CONSTRAINT "{operation.constraint_name}"'
    )


@renderers.dispatch_for(target=CreateCheckConstraintOp)
def render_create_check_constraint(
    autogen_context: AutogenContext, op: CreateCheckConstraintOp
) -> str:
    """Renderiza la operación de creación de CheckConstraint en el archivo de migración."""

    schema_prefix = f'"{op.schema}".' if op.schema else ""
    return (
        f'op.execute(\'ALTER TABLE {schema_prefix}"{op.table_name}" '
        f'ADD CONSTRAINT "{op.constraint_name}" CHECK ({op.condition})\')'
    )


@renderers.dispatch_for(target=DropCheckConstraintOp)
def render_drop_check_constraint(
    autogen_context: AutogenContext, op: DropCheckConstraintOp
) -> str:
    """Renderiza la operación de eliminación de CheckConstraint en el archivo de migración."""

    schema_prefix = f'"{op.schema}".' if op.schema else ""
    return (
        f'op.execute(\'ALTER TABLE {schema_prefix}"{op.table_name}" '
        f'DROP CONSTRAINT "{op.constraint_name}"\')'
    )


@comparators.dispatch_for(target="schema")
def compare_check_constraints(
    autogen_context: AutogenContext,
    upgrade_ops: UpgradeOps,
    schemas: set[str | None],
) -> None:
    """
    Compara los CheckConstraints definidos en los modelos SQLAlchemy con los existentes en la base
    de datos. Detecta constraints nuevos y detecta constraints que se dejaron de usar y los elimina.
    """

    conn = autogen_context.connection

    if conn is None:
        return

    metadata = autogen_context.metadata
    inspector = autogen_context.inspector or inspect(conn)

    # Obtener todos los CheckConstraints de los modelos
    model_constraints: dict[tuple[str | None, str], dict[str, str]] = {}

    for table in metadata.tables.values():  # type: ignore[union-attr]
        if table.schema not in schemas and table.schema is not None:
            continue

        if not autogen_context.run_name_filters(
            cast("str | None", table.name), "table", {"schema_name": table.schema}
        ):
            continue

        table_key = (table.schema, table.name)
        model_constraints[table_key] = {}

        for constraint in table.constraints:
            if constraint.__class__.__name__ == "CheckConstraint":
                constraint_name = cast("str | None", constraint.name)
                if constraint_name and autogen_context.run_name_filters(
                    constraint_name,
                    "check_constraint",
                    {"table_name": cast("str | None", table.name), "schema_name": table.schema},
                ):
                    sql_text = str(cast("Any", constraint).sqltext).strip()
                    model_constraints[table_key][cast("str", constraint_name)] = sql_text

    # Comparar con los CheckConstraints existentes en la BD
    for table_key, model_checks in model_constraints.items():
        schema, table_name = table_key

        # Si la tabla no existe en la BD aún, Alembic ya incluye sus constraints en CreateTableOp
        if table_name not in inspector.get_table_names(schema=schema):
            continue

        # Obtener constraints existentes en la BD
        db_constraints_list = inspector.get_check_constraints(table_name, schema=schema)
        db_constraints: dict[str, str] = {
            c["name"]: c["sqltext"].strip() for c in db_constraints_list if c["name"]
        }

        # Detectar constraints nuevos o modificados
        for constraint_name, sql_text in model_checks.items():
            if constraint_name not in db_constraints:
                # Constraint nuevo
                upgrade_ops.ops.append(
                    CreateCheckConstraintOp(
                        constraint_name=constraint_name,
                        table_name=table_name,
                        condition=sql_text,
                        schema=schema,
                    )
                )
            elif normalize_sql(db_constraints[constraint_name]) != normalize_sql(sql_text):
                # Constraint modificado: PostgreSQL no permite ALTER CHECK, hay que recrear
                upgrade_ops.ops.append(
                    DropCheckConstraintOp(
                        constraint_name=constraint_name,
                        table_name=table_name,
                        schema=schema,
                        condition=db_constraints[constraint_name],
                    )
                )
                upgrade_ops.ops.append(
                    CreateCheckConstraintOp(
                        constraint_name=constraint_name,
                        table_name=table_name,
                        condition=sql_text,
                        schema=schema,
                    )
                )

        # Detectar constraints que ya no existen en el modelo
        for constraint_name in db_constraints:
            if constraint_name not in model_checks:
                upgrade_ops.ops.append(
                    DropCheckConstraintOp(
                        constraint_name=constraint_name,
                        table_name=table_name,
                        schema=schema,
                        condition=db_constraints[constraint_name],
                    )
                )
