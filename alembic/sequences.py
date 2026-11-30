# ruff: noqa: E501
# ruff: noqa: W291

from typing import Any

from alembic.autogenerate import comparators, renderers
from alembic.autogenerate.api import AutogenContext
from alembic.operations import MigrateOperation, Operations
from alembic.operations.ops import UpgradeOps
from sqlalchemy import text


@Operations.register_operation(name="create_sequence")
class CreateSequenceOp(MigrateOperation):
    """Operación de migración para crear una secuencia."""

    def __init__(
        self,
        sequence_name: str,
        schema: str | None = None,
        start: int = 1,
        increment: int = 1,
        minvalue: int | None = None,
        maxvalue: int | None = None,
    ) -> None:
        self.sequence_name = sequence_name
        self.schema = schema
        self.start = start
        self.increment = increment
        self.minvalue = minvalue
        self.maxvalue = maxvalue

    @classmethod
    def create_sequence(
        cls,
        operations: Any,
        sequence_name: str,
        schema: str | None = None,
        start: int = 1,
        increment: int = 1,
        minvalue: int | None = None,
        maxvalue: int | None = None,
    ) -> Any:
        """Crea una secuencia en la base de datos."""

        return operations.invoke(
            cls(
                sequence_name,
                schema=schema,
                start=start,
                increment=increment,
                minvalue=minvalue,
                maxvalue=maxvalue,
            )
        )

    def reverse(self) -> DropSequenceOp:
        """Devuelve la operación inversa para eliminar la secuencia."""

        return DropSequenceOp(self.sequence_name, schema=self.schema)


@Operations.register_operation(name="drop_sequence")
class DropSequenceOp(MigrateOperation):
    """Operación de migración para eliminar una secuencia."""

    def __init__(
        self,
        sequence_name: str,
        schema: str | None = None,
        # Metadata para rollback (opcional)
        start: int | None = None,
        increment: int | None = None,
        minvalue: int | None = None,
        maxvalue: int | None = None,
        current_value: int | None = None,
    ) -> None:
        self.sequence_name = sequence_name
        self.schema = schema
        self.start = start
        self.increment = increment
        self.minvalue = minvalue
        self.maxvalue = maxvalue
        self.current_value = current_value

    @classmethod
    def drop_sequence(cls, operations: Any, sequence_name: str, schema: str | None = None) -> Any:
        """Elimina una secuencia de la base de datos."""

        return operations.invoke(cls(sequence_name, schema=schema))

    def reverse(self) -> CreateSequenceOp:
        """
        Devuelve la operación inversa para crear la secuencia.

        ADVERTENCIA: Si la secuencia había avanzado, el rollback la recrea desde start (default 1).
        El valor actual se pierde irreversiblemente.
        """

        # Usar el valor actual si está disponible, sino usar start
        start_val = self.current_value if self.current_value is not None else (self.start or 1)

        return CreateSequenceOp(
            self.sequence_name,
            schema=self.schema,
            start=start_val,
            increment=self.increment or 1,
            minvalue=self.minvalue,
            maxvalue=self.maxvalue,
        )


@Operations.register_operation(name="alter_sequence")
class AlterSequenceOp(MigrateOperation):
    """Operación de migración para modificar propiedades de una secuencia."""

    def __init__(
        self,
        sequence_name: str,
        schema: str | None = None,
        start: int | None = None,
        increment: int | None = None,
        minvalue: int | None = None,
        maxvalue: int | None = None,
        # Valores anteriores para rollback
        old_start: int | None = None,
        old_increment: int | None = None,
        old_minvalue: int | None = None,
        old_maxvalue: int | None = None,
    ) -> None:
        self.sequence_name = sequence_name
        self.schema = schema
        self.start = start
        self.increment = increment
        self.minvalue = minvalue
        self.maxvalue = maxvalue
        self.old_start = old_start
        self.old_increment = old_increment
        self.old_minvalue = old_minvalue
        self.old_maxvalue = old_maxvalue

    @classmethod
    def alter_sequence(
        cls,
        operations: Any,
        sequence_name: str,
        schema: str | None = None,
        start: int | None = None,
        increment: int | None = None,
        minvalue: int | None = None,
        maxvalue: int | None = None,
    ) -> Any:
        """Modifica propiedades de una secuencia en la base de datos."""

        return operations.invoke(
            cls(
                sequence_name,
                schema=schema,
                start=start,
                increment=increment,
                minvalue=minvalue,
                maxvalue=maxvalue,
            )
        )

    def reverse(self) -> AlterSequenceOp:
        """Devuelve la operación inversa para restaurar las propiedades anteriores."""

        return AlterSequenceOp(
            self.sequence_name,
            schema=self.schema,
            start=self.old_start,
            increment=self.old_increment,
            minvalue=self.old_minvalue,
            maxvalue=self.old_maxvalue,
        )


# Renderers: dictan el código exacto que se escribe en el archivo de migración
@renderers.dispatch_for(target=CreateSequenceOp)
def render_create_sequence(autogen_context: AutogenContext, op: CreateSequenceOp) -> str:
    """Renderiza la operación de creación de secuencia en el archivo de migración."""

    full_name = f'"{op.schema}"."{op.sequence_name}"' if op.schema else f'"{op.sequence_name}"'
    clauses = []

    if op.start is not None:
        clauses.append(f"START WITH {op.start}")
    if op.increment is not None and op.increment != 1:
        clauses.append(f"INCREMENT BY {op.increment}")
    if op.minvalue is not None:
        clauses.append(f"MINVALUE {op.minvalue}")
    if op.maxvalue is not None:
        clauses.append(f"MAXVALUE {op.maxvalue}")

    options = f" {' '.join(clauses)}" if clauses else ""

    return f"op.execute('CREATE SEQUENCE IF NOT EXISTS {full_name}{options};')"


@renderers.dispatch_for(target=DropSequenceOp)
def render_drop_sequence(autogen_context: AutogenContext, op: DropSequenceOp) -> str:
    """Renderiza la operación de eliminación de secuencia en el archivo de migración."""

    full_name = f'"{op.schema}"."{op.sequence_name}"' if op.schema else f'"{op.sequence_name}"'

    return f"op.execute('DROP SEQUENCE IF EXISTS {full_name} RESTRICT;')"


@renderers.dispatch_for(target=AlterSequenceOp)
def render_alter_sequence(autogen_context: AutogenContext, op: AlterSequenceOp) -> str:
    """Renderiza la operación de modificación de secuencia en el archivo de migración."""

    full_name = f'"{op.schema}"."{op.sequence_name}"' if op.schema else f'"{op.sequence_name}"'
    clauses = []

    if op.start is not None:
        clauses.append(f"START WITH {op.start}")
    if op.increment is not None:
        clauses.append(f"INCREMENT BY {op.increment}")
    if op.minvalue is not None:
        clauses.append(f"MINVALUE {op.minvalue}")
    if op.maxvalue is not None:
        clauses.append(f"MAXVALUE {op.maxvalue}")

    options = f" {' '.join(clauses)}" if clauses else ""

    return f"op.execute('ALTER SEQUENCE {full_name}{options};')"


def _get_sequence_properties(
    conn: Any, schema: str | None, sequence_name: str
) -> dict[str, Any] | None:
    """Obtiene las propiedades actuales de una secuencia desde la base de datos."""

    schema_filter = f"AND schemaname = '{schema}'" if schema else "AND schemaname = 'public'"
    query = text(f"""
        SELECT start_value, increment_by, min_value, max_value, last_value
        FROM pg_sequences
        WHERE sequencename = '{sequence_name}' {schema_filter}
    """)

    try:
        result = conn.execute(query).fetchone()

        if result:
            return {
                "start": int(result[0]) if result[0] is not None else None,
                "increment": int(result[1]) if result[1] is not None else 1,
                "minvalue": int(result[2]) if result[2] is not None else None,
                "maxvalue": int(result[3]) if result[3] is not None else None,
                "current_value": int(result[4]) if result[4] is not None else None,
            }
    except Exception:
        pass

    return None


def _sequence_has_dependencies(conn: Any, schema: str | None, sequence_name: str) -> bool:
    """Verifica si una secuencia tiene dependencias (columnas que la usan)."""

    schema_filter = f"n.nspname = '{schema}'" if schema else "n.nspname = 'public'"
    query = text(f"""
        SELECT COUNT(*)
        FROM pg_catalog.pg_depend d
        JOIN pg_catalog.pg_class c ON d.objid = c.oid
        JOIN pg_catalog.pg_namespace n ON c.relnamespace = n.oid
        WHERE c.relkind = 'S'
          AND c.relname = '{sequence_name}'
          AND {schema_filter}
          AND d.deptype IN ('a', 'i')
    """)

    try:
        result = conn.execute(query).fetchone()
        return result and result[0] > 0
    except Exception:
        return False


# Comparador: compara SQLAlchemy Metadata vs PostgreSQL
@comparators.dispatch_for(target="schema")
def compare_sequences(
    autogen_context: AutogenContext,
    upgrade_ops: UpgradeOps,
    schemas: set[str | None],
) -> None:
    """
    Compara las secuencias definidas en SQLAlchemy Metadata con las existentes en la base de datos.
    Detecta secuencias nuevas, eliminadas y modificadas (start, increment, minvalue, maxvalue).
    """

    conn = autogen_context.connection

    if conn is None:
        return

    # Secuencias definidas en los modelos (metadata)
    metadata_sequences: dict[tuple[str | None, str], Any] = {}

    for seq in autogen_context.metadata._sequences.values():  # type: ignore[union-attr]
        # Validar filtros de nombres de Alembic (include_name)
        if seq.schema and not autogen_context.run_name_filters(seq.schema, "schema", {}):
            continue
        if not autogen_context.run_name_filters(seq.name, "sequence", {"schema_name": seq.schema}):  # type: ignore[arg-type]
            continue

        metadata_sequences[(seq.schema, seq.name)] = seq

    # Secuencias existentes (excluyendo las que pertenecen a columnas SERIAL o IDENTITY)
    query = text("""
        SELECT n.nspname AS schema_name, c.relname AS sequence_name
        FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE c.relkind = 'S'
          AND NOT EXISTS (
              SELECT 1 FROM pg_catalog.pg_depend d
              WHERE d.objid = c.oid
                AND d.deptype IN ('a', 'i')
          );
    """)
    result = conn.execute(query).fetchall()
    db_sequences = {
        (row[0], row[1])
        for row in result
        if (
            row[0] not in ("public", "information_schema")
            and not (row[0] and row[0].startswith("pg_"))
            and autogen_context.run_name_filters(row[0], "schema", {})
        )
        or (row[0] in (None, "public") and None in schemas)
    }

    # Detectar secuencias nuevas (se insertan DESPUÉS de cualquier CreateSchemaOp)
    for (schema, name), seq in metadata_sequences.items():
        if (schema, name) not in db_sequences:
            start_val = seq.start if seq.start is not None else 1
            increment_val = getattr(seq, "increment", 1) or 1
            minvalue_val = getattr(seq, "minvalue", None)
            maxvalue_val = getattr(seq, "maxvalue", None)

            insert_idx = 0

            for idx, op in enumerate(upgrade_ops.ops):
                if op.__class__.__name__ == "CreateSchemaOp":
                    insert_idx = idx + 1

            upgrade_ops.ops.insert(
                insert_idx,
                CreateSequenceOp(
                    name,
                    schema=schema,
                    start=start_val,
                    increment=increment_val,
                    minvalue=minvalue_val,
                    maxvalue=maxvalue_val,
                ),
            )

    # Detectar secuencias eliminadas o modificadas
    for schema, name in db_sequences:
        if (schema, name) not in metadata_sequences:
            # Secuencia eliminada: verificar dependencias antes de marcar para drop
            if _sequence_has_dependencies(conn, schema, name):
                # La secuencia está en uso, no es seguro eliminarla
                continue

            # Obtener propiedades actuales para rollback más preciso
            props = _get_sequence_properties(conn, schema, name)

            insert_drop_idx = len(upgrade_ops.ops)

            for idx, op in enumerate(upgrade_ops.ops):
                if op.__class__.__name__ == "DropSchemaOp":
                    insert_drop_idx = idx
                    break

            upgrade_ops.ops.insert(
                insert_drop_idx,
                DropSequenceOp(
                    name,
                    schema=schema,
                    start=props["start"] if props else None,
                    increment=props["increment"] if props else None,
                    minvalue=props["minvalue"] if props else None,
                    maxvalue=props["maxvalue"] if props else None,
                    current_value=props["current_value"] if props else None,
                ),
            )
        else:
            # Secuencia existe en ambos: verificar si cambió alguna propiedad
            model_seq = metadata_sequences[(schema, name)]
            db_props = _get_sequence_properties(conn, schema, name)

            if db_props is None:
                continue

            # Comparar propiedades
            model_start = model_seq.start if model_seq.start is not None else 1
            model_increment = getattr(model_seq, "increment", 1) or 1
            model_minvalue = getattr(model_seq, "minvalue", None)
            model_maxvalue = getattr(model_seq, "maxvalue", None)

            changes = {}
            old_values = {}

            if model_start != db_props["start"]:
                changes["start"] = model_start
                old_values["old_start"] = db_props["start"]
            if model_increment != db_props["increment"]:
                changes["increment"] = model_increment
                old_values["old_increment"] = db_props["increment"]
            if model_minvalue is not None and model_minvalue != db_props["minvalue"]:
                changes["minvalue"] = model_minvalue
                old_values["old_minvalue"] = db_props["minvalue"]
            if model_maxvalue is not None and model_maxvalue != db_props["maxvalue"]:
                changes["maxvalue"] = model_maxvalue
                old_values["old_maxvalue"] = db_props["maxvalue"]

            # Si hay cambios, generar ALTER SEQUENCE
            if changes:
                upgrade_ops.ops.append(
                    AlterSequenceOp(
                        name,
                        schema=schema,
                        start=changes.get("start"),
                        increment=changes.get("increment"),
                        minvalue=changes.get("minvalue"),
                        maxvalue=changes.get("maxvalue"),
                        **old_values,
                    )
                )
