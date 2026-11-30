# ruff: noqa: E501
# ruff: noqa: W291

from typing import Any

from alembic.autogenerate import comparators, renderers
from alembic.autogenerate.api import AutogenContext
from alembic.operations import MigrateOperation, Operations
from alembic.operations.ops import UpgradeOps
from sqlalchemy import inspect


@Operations.register_operation(name="create_schema")
class CreateSchemaOp(MigrateOperation):
    """Operación de migración para crear un esquema."""

    def __init__(self, schema: str) -> None:
        self.schema = schema

    @classmethod
    def create_schema(cls, operations: Any, schema: str) -> Any:
        """Crea un esquema en la base de datos."""

        return operations.invoke(cls(schema=schema))

    def reverse(self) -> DropSchemaOp:
        """Devuelve la operación inversa para eliminar el esquema."""

        return DropSchemaOp(schema=self.schema)


@Operations.register_operation(name="drop_schema")
class DropSchemaOp(MigrateOperation):
    """Operación de migración para eliminar un esquema."""

    def __init__(self, schema: str) -> None:
        self.schema = schema

    @classmethod
    def drop_schema(cls, operations: Any, schema: str) -> Any:
        """Elimina un esquema de la base de datos."""

        return operations.invoke(cls(schema=schema))

    def reverse(self) -> CreateSchemaOp:
        """
        Devuelve la operación inversa para crear el esquema.

        ADVERTENCIA: El rollback recrea el esquema vacío. No restaura objetos eliminados.
        """

        return CreateSchemaOp(schema=self.schema)


@Operations.register_operation(name="rename_schema")
class RenameSchemaOp(MigrateOperation):
    """Operación de migración para renombrar un esquema."""

    def __init__(self, old_schema: str, new_schema: str) -> None:
        self.old_schema = old_schema
        self.new_schema = new_schema

    @classmethod
    def rename_schema(cls, operations: Any, old_schema: str, new_schema: str) -> Any:
        """Renombra un esquema en la base de datos."""

        return operations.invoke(cls(old_schema=old_schema, new_schema=new_schema))

    def reverse(self) -> RenameSchemaOp:
        """Devuelve la operación inversa para restaurar el nombre previo del esquema."""

        return RenameSchemaOp(old_schema=self.new_schema, new_schema=self.old_schema)


# Renderers: dictan el código exacto que se escribe en el archivo de migración
@renderers.dispatch_for(target=CreateSchemaOp)
def render_create_schema(autogen_context: AutogenContext, op: CreateSchemaOp) -> str:
    """Renderiza la operación de creación de esquema en el archivo de migración."""

    return f"op.execute('CREATE SCHEMA IF NOT EXISTS \"{op.schema}\";')"


@renderers.dispatch_for(target=DropSchemaOp)
def render_drop_schema(autogen_context: AutogenContext, op: DropSchemaOp) -> str:
    """Renderiza la operación de eliminación de esquema en el archivo de migración."""

    return f"op.execute('DROP SCHEMA IF EXISTS \"{op.schema}\" RESTRICT;')"


@renderers.dispatch_for(target=RenameSchemaOp)
def render_rename_schema(autogen_context: AutogenContext, op: RenameSchemaOp) -> str:
    """Renderiza la operación de renombramiento de esquema en el archivo de migración."""

    return f'op.execute(\'ALTER SCHEMA "{op.old_schema}" RENAME TO "{op.new_schema}";\')'


def _schema_has_objects(inspector: Any, schema: str) -> bool:
    """Verifica si un schema tiene objetos (tablas, vistas, funciones, tipos, secuencias)."""

    # Tablas
    if inspector.get_table_names(schema=schema):
        return True

    # Vistas
    if inspector.get_view_names(schema=schema):
        return True

    # Secuencias
    if inspector.get_sequence_names(schema=schema):
        return True

    # Funciones y procedimientos (requiere consulta directa)
    conn = inspector.bind

    if conn is not None:
        result = conn.execute(
            """
            SELECT COUNT(*) 
            FROM information_schema.routines 
            WHERE routine_schema = %s
            """,
            (schema,),
        )
        if result.scalar() > 0:
            return True

        # Tipos custom
        result = conn.execute(
            """
            SELECT COUNT(*)
            FROM pg_type t
            JOIN pg_namespace n ON t.typnamespace = n.oid
            WHERE n.nspname = %s AND t.typtype IN ('e', 'c')
            """,
            (schema,),
        )
        if result.scalar() > 0:
            return True

    return False


@comparators.dispatch_for(target="schema")
def compare_schemas(
    autogen_context: AutogenContext,
    upgrade_ops: UpgradeOps,
    schemas: set[str | None],
) -> None:
    """
    Compara los esquemas definidos en los modelos SQLAlchemy con los existentes en la base de
    datos. Detecta esquemas nuevos, eliminados y renombrados.
    """

    conn = autogen_context.connection

    if conn is None:
        return

    metadata = autogen_context.metadata

    # Obtener esquemas necesarios según los modelos (tablas y secuencias)
    table_schemas = {
        table.schema
        for table in metadata.tables.values()  # type: ignore[union-attr]
        if table.schema is not None
    }
    seq_schemas = {
        seq.schema
        for seq in metadata._sequences.values()  # type: ignore[union-attr]
        if seq.schema is not None
    }
    model_schemas = table_schemas | seq_schemas

    # Obtener esquemas existentes en la BD
    inspector = autogen_context.inspector or inspect(conn)
    existing_schemas = set(inspector.get_schema_names())

    # Filtrar schemas del sistema
    model_schemas_filtered = {
        s
        for s in model_schemas
        if s not in ("public", "information_schema")
        and not s.startswith("pg_")
        and autogen_context.run_name_filters(s, "schema", {})
    }

    existing_schemas_filtered = {
        s
        for s in existing_schemas
        if s not in ("public", "information_schema")
        and not s.startswith("pg_")
        and autogen_context.run_name_filters(s, "schema", {})
    }

    # Detectar renames: schemas con mismo "signature" (tablas/objetos) pero diferente nombre
    # Heurística: si un schema nuevo tiene exactamente los mismos objetos que un schema candidato
    # a eliminar, probablemente es un rename
    new_schemas = model_schemas_filtered - existing_schemas_filtered
    candidate_drop_schemas = existing_schemas_filtered - model_schemas_filtered

    renames: list[tuple[str, str]] = []  # (old_name, new_name)
    detected_new = set(new_schemas)
    detected_drops = set(candidate_drop_schemas)

    # Intentar detectar renames comparando objetos
    for new_schema in new_schemas:
        new_tables = set()

        for table in metadata.tables.values():  # type: ignore[union-attr]
            if table.schema == new_schema:
                new_tables.add(table.name)

        for old_schema in candidate_drop_schemas:
            old_tables = set(inspector.get_table_names(schema=old_schema))

            # Si las tablas coinciden exactamente, probablemente es un rename
            if new_tables and new_tables == old_tables:
                renames.append((old_schema, new_schema))
                detected_new.discard(new_schema)
                detected_drops.discard(old_schema)
                break

    # Detectar esquemas verdaderamente nuevos
    for schema in sorted(detected_new, reverse=True):
        upgrade_ops.ops.insert(0, CreateSchemaOp(schema=schema))

    # Detectar renames
    for old_schema, new_schema in renames:
        upgrade_ops.ops.append(RenameSchemaOp(old_schema=old_schema, new_schema=new_schema))

    # Detectar esquemas a eliminar (solo si están completamente vacíos)
    for schema in detected_drops:
        if _schema_has_objects(inspector, schema):
            # Schema tiene objetos, no es seguro eliminar
            # Esto puede indicar un error en el modelo o un schema manual
            continue

        upgrade_ops.ops.append(DropSchemaOp(schema=schema))
