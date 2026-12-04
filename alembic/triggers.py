"""Módulo para generación automática de triggers de updated_at en migraciones de Alembic."""

# ruff: noqa: E501
# ruff: noqa: W291
# ruff: noqa: SIM102
# ruff: noqa: B007

from typing import Any, cast

from alembic.autogenerate import comparators, renderers
from alembic.autogenerate.api import AutogenContext
from alembic.operations import MigrateOperation, Operations
from alembic.operations.ops import UpgradeOps
from sqlalchemy import inspect, text


def reorder_triggers_hook(revision_file: str) -> None:
    """
    Reorganiza una migración para que los triggers estén en el orden correcto.

    En upgrade(): los triggers van al final (después de crear tablas).
    En downgrade(): los triggers van al principio (antes de eliminar tablas).
    """

    with open(revision_file) as f:
        lines = f.readlines()

    # Encontrar las secciones de upgrade y downgrade
    upgrade_start = None
    upgrade_end = None
    downgrade_start = None
    downgrade_end = None

    for i, line in enumerate(lines):
        if "def upgrade()" in line:
            upgrade_start = i
        elif "def downgrade()" in line:
            upgrade_end = i
            downgrade_start = i
        elif downgrade_start is not None and i > downgrade_start:
            if line.strip() and not line.startswith(" ") and not line.startswith("\t"):
                downgrade_end = i
                break

    if downgrade_end is None:
        downgrade_end = len(lines)

    if upgrade_start is None or upgrade_end is None:
        return

    # Procesar sección upgrade: triggers al final
    _process_section(lines, upgrade_start + 1, upgrade_end, is_upgrade=True)

    # Procesar sección downgrade si existe: triggers al principio
    if downgrade_start is not None:
        _process_section(lines, downgrade_start + 1, downgrade_end, is_upgrade=False)

    with open(revision_file, "w") as f:
        f.writelines(lines)


def _process_section(lines: list[str], start: int, end: int, is_upgrade: bool = True) -> None:
    """
    Procesa una sección (upgrade o downgrade) reorganizando triggers.

    En upgrade: los triggers van al final (después de las tablas).
    En downgrade: los triggers van al principio (antes de las tablas).
    """

    # Separar operaciones, manejando triggers multilinea
    trigger_blocks = []
    other_lines = []
    current_block: list[str] = []
    in_trigger = False

    for i in range(start, end):
        line = lines[i]

        # Detenerse en el comentario de fin de commands
        if "# ### end Alembic commands ###" in line:
            if in_trigger and current_block:
                trigger_blocks.append(current_block)
            # Agregar el comentario de fin a other_lines
            other_lines.append((i, line))
            break

        # Detectar inicio de trigger
        if "op.create_trigger(" in line or "op.drop_trigger(" in line:
            if in_trigger and current_block:
                trigger_blocks.append(current_block)
            in_trigger = True
            current_block = [line]

            # Verificar si esta misma línea también termina el trigger (trigger de una sola línea)
            stripped = line.strip()

            if stripped.endswith(")"):
                # Trigger de una sola línea, agregar type: ignore
                current_block[0] = line.rstrip() + "  # type: ignore[attr-defined]\n"
                trigger_blocks.append(current_block)
                current_block = []
                in_trigger = False
        elif in_trigger:
            # Continuar bloque de trigger
            current_block.append(line)
            # Detectar fin de trigger (línea que termina con ))
            stripped = line.strip()

            if stripped.endswith(")"):
                # Trigger multilinea completado, agregar type: ignore en la primera línea
                if "# type: ignore" not in current_block[0]:
                    current_block[0] = (
                        current_block[0].rstrip() + "  # type: ignore[attr-defined]\n"
                    )

                trigger_blocks.append(current_block)
                current_block = []
                in_trigger = False
        else:
            other_lines.append((i, line))

    # Si no hay triggers, no hacer nada
    if not trigger_blocks:
        return

    # Reconstruir la sección según el tipo
    new_section: list[str] = []

    # Separar el comentario de fin de other_lines
    end_comment = None
    other_lines_without_end = []

    for idx, line in other_lines:
        if "# ### end Alembic commands ###" in line:
            end_comment = line
        else:
            other_lines_without_end.append(line)

    if is_upgrade:
        # En upgrade: otras operaciones primero, triggers al final, luego comentario de fin
        new_section.extend(other_lines_without_end)

        for block in trigger_blocks:
            new_section.extend(block)

        if end_comment:
            new_section.append(end_comment)
    else:
        # En downgrade: triggers primero, otras operaciones después, luego comentario de fin
        for block in trigger_blocks:
            new_section.extend(block)

        new_section.extend(other_lines_without_end)

        if end_comment:
            new_section.append(end_comment)

    # Reemplazar las líneas en el array original
    lines[start:end] = new_section


@Operations.register_operation(name="create_trigger")
class CreateTriggerOp(MigrateOperation):
    """Operación de migración para crear un trigger."""

    def __init__(
        self,
        trigger_name: str,
        table_name: str,
        schema: str | None = None,
        function_name: str = "update_updated_at_column",
    ) -> None:
        self.trigger_name = trigger_name
        self.table_name = table_name
        self.schema = schema
        self.function_name = function_name

    @classmethod
    def create_trigger(
        cls,
        operations: Any,
        trigger_name: str,
        table_name: str,
        schema: str | None = None,
        function_name: str = "update_updated_at_column",
    ) -> Any:
        """Crea un trigger en la base de datos."""

        return operations.invoke(
            cls(
                trigger_name=trigger_name,
                table_name=table_name,
                schema=schema,
                function_name=function_name,
            )
        )

    def reverse(self) -> DropTriggerOp:
        """Devuelve la operación inversa para eliminar el trigger."""

        return DropTriggerOp(
            trigger_name=self.trigger_name,
            table_name=self.table_name,
            schema=self.schema,
        )


@Operations.register_operation(name="drop_trigger")
class DropTriggerOp(MigrateOperation):
    """Operación de migración para eliminar un trigger."""

    def __init__(
        self,
        trigger_name: str,
        table_name: str,
        schema: str | None = None,
        function_name: str | None = None,
    ) -> None:
        self.trigger_name = trigger_name
        self.table_name = table_name
        self.schema = schema
        self.function_name = function_name

    @classmethod
    def drop_trigger(
        cls,
        operations: Any,
        trigger_name: str,
        table_name: str,
        schema: str | None = None,
    ) -> Any:
        """Elimina un trigger de la base de datos."""

        return operations.invoke(
            cls(trigger_name=trigger_name, table_name=table_name, schema=schema)
        )

    def reverse(self) -> CreateTriggerOp:
        """Devuelve la operación inversa para recrear el trigger."""

        return CreateTriggerOp(
            trigger_name=self.trigger_name,
            table_name=self.table_name,
            schema=self.schema,
            function_name=self.function_name or "update_updated_at_column",
        )


@Operations.implementation_for(CreateTriggerOp)
def create_trigger_impl(operations: Operations, operation: CreateTriggerOp) -> None:
    """Ejecuta la creación de un trigger en la base de datos."""

    schema_prefix = f'"{operation.schema}".' if operation.schema else ""
    full_table_name = f'{schema_prefix}"{operation.table_name}"'

    # Crear la función si no existe
    operations.execute(
        """
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ language 'plpgsql';
        """
    )

    # Crear el trigger
    operations.execute(
        f"""
        CREATE TRIGGER {operation.trigger_name}
            BEFORE UPDATE ON {full_table_name}
            FOR EACH ROW
            EXECUTE FUNCTION update_updated_at_column();
        """
    )


@Operations.implementation_for(DropTriggerOp)
def drop_trigger_impl(operations: Operations, operation: DropTriggerOp) -> None:
    """Ejecuta la eliminación de un trigger en la base de datos."""

    schema_prefix = f'"{operation.schema}".' if operation.schema else ""
    full_table_name = f'{schema_prefix}"{operation.table_name}"'

    operations.execute(f"DROP TRIGGER IF EXISTS {operation.trigger_name} ON {full_table_name}")


@renderers.dispatch_for(target=CreateTriggerOp)
def render_create_trigger(autogen_context: AutogenContext, op: CreateTriggerOp) -> str:
    """Renderiza la operación de creación de trigger en el archivo de migración."""

    schema_prefix = f'"{op.schema}".' if op.schema else ""
    full_table_name = f'{schema_prefix}"{op.table_name}"'

    return (
        f"op.execute('CREATE TRIGGER {op.trigger_name} BEFORE UPDATE ON {full_table_name} "
        f"FOR EACH ROW EXECUTE FUNCTION {op.function_name}()')"
    )


@renderers.dispatch_for(target=DropTriggerOp)
def render_drop_trigger(autogen_context: AutogenContext, op: DropTriggerOp) -> str:
    """Renderiza la operación de eliminación de trigger en el archivo de migración."""

    schema_prefix = f'"{op.schema}".' if op.schema else ""
    full_table_name = f'{schema_prefix}"{op.table_name}"'

    return f"op.execute('DROP TRIGGER IF EXISTS {op.trigger_name} ON {full_table_name}')"


def _table_has_updated_at_trigger(conn: Any, schema: str | None, table_name: str) -> bool:
    """Verifica si una tabla ya tiene un trigger para updated_at."""

    schema_filter = "n.nspname = 'public'" if not schema else f"n.nspname = '{schema}'"

    query = text(
        f"""
        SELECT COUNT(*)
        FROM pg_catalog.pg_trigger t
        JOIN pg_catalog.pg_class c ON t.tgrelid = c.oid
        JOIN pg_catalog.pg_namespace n ON c.relnamespace = n.oid
        WHERE c.relname = '{table_name}'
          AND {schema_filter}
          AND t.tgname LIKE '%updated_at%'
    """
    )

    try:
        result = conn.execute(query).fetchone()
        return result and result[0] > 0
    except Exception:
        return False


def _get_table_triggers(conn: Any, schema: str | None, table_name: str) -> list[dict[str, Any]]:
    """Obtiene todos los triggers de una tabla."""

    schema_filter = "n.nspname = 'public'" if not schema else f"n.nspname = '{schema}'"

    query = text(
        f"""
        SELECT t.tgname, p.proname
        FROM pg_catalog.pg_trigger t
        JOIN pg_catalog.pg_class c ON t.tgrelid = c.oid
        JOIN pg_catalog.pg_namespace n ON c.relnamespace = n.oid
        JOIN pg_catalog.pg_proc p ON t.tgfoid = p.oid
        WHERE c.relname = '{table_name}'
          AND {schema_filter}
          AND NOT t.tgisinternal
    """
    )

    try:
        result = conn.execute(query).fetchall()
        return [{"name": row[0], "function": row[1]} for row in result]
    except Exception:
        return []


@comparators.dispatch_for(target="schema")
def compare_triggers(
    autogen_context: AutogenContext,
    upgrade_ops: UpgradeOps,
    schemas: set[str | None],
) -> None:
    """
    Compara las columnas con onupdate en los modelos SQLAlchemy con los triggers existentes en la
    base de datos. Detecta triggers nuevos para columnas updated_at y elimina triggers obsoletos.
    """

    conn = autogen_context.connection

    if conn is None:
        return

    metadata = autogen_context.metadata
    inspector = autogen_context.inspector or inspect(conn)

    # Buscar columnas con onupdate en los modelos
    model_columns_with_onupdate: dict[tuple[str | None, str], list[str]] = {}

    for table in metadata.tables.values():  # type: ignore[union-attr]
        # No filtrar por schema, procesar todas las tablas del metadata
        if not autogen_context.run_name_filters(
            cast("str | None", table.name), "table", {"schema_name": table.schema}
        ):
            continue

        table_key = (table.schema, table.name)
        model_columns_with_onupdate[table_key] = []

        for column in table.columns:
            # Verificar si la columna tiene onupdate definido
            if hasattr(column, "onupdate") and column.onupdate is not None:
                model_columns_with_onupdate[table_key].append(column.name)

    # Comparar con triggers existentes en la BD
    for table_key, columns in model_columns_with_onupdate.items():
        schema, table_name = table_key

        # Solo procesar tablas que tienen columnas con onupdate
        if not columns:
            continue

        # Verificar si la tabla existe en la BD
        table_exists = table_name in inspector.get_table_names(schema=schema)

        # Si la tabla no existe en la BD, se está creando en esta migración
        if not table_exists:
            trigger_name = f"update_{table_name}_updated_at"

            # Agregar el trigger al final de las operaciones
            upgrade_ops.ops.append(
                CreateTriggerOp(
                    trigger_name=trigger_name,
                    table_name=table_name,
                    schema=schema,
                ),
            )
            continue

        # La tabla ya existe: verificar si ya tiene un trigger para updated_at
        has_trigger = _table_has_updated_at_trigger(conn, schema, table_name)

        # Si hay columnas con onupdate pero no hay trigger, crearlo
        if not has_trigger:
            trigger_name = f"update_{table_name}_updated_at"

            upgrade_ops.ops.append(
                CreateTriggerOp(
                    trigger_name=trigger_name,
                    table_name=table_name,
                    schema=schema,
                ),
            )

    # Detectar triggers obsoletos (tablas que ya no tienen columnas con onupdate)
    for table_key, columns in model_columns_with_onupdate.items():
        schema, table_name = table_key

        if table_name not in inspector.get_table_names(schema=schema):
            continue

        # Si no hay columnas con onupdate pero sí hay trigger, eliminarlo
        if not columns:
            triggers = _get_table_triggers(conn, schema, table_name)

            for trigger in triggers:
                if "updated_at" in trigger["name"]:
                    upgrade_ops.ops.append(
                        DropTriggerOp(
                            trigger_name=trigger["name"],
                            table_name=table_name,
                            schema=schema,
                            function_name=trigger["function"],
                        )
                    )


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        reorder_triggers_hook(sys.argv[1])
