import json
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, Union

if TYPE_CHECKING:
    import deltalake
    import pyarrow as pa
    from deltalake2db import DeltaTableMeta

DeltaTableLike = Union[str, Path, "DeltaTableMeta", "deltalake.DeltaTable"]


def load_delta_meta(
    path_or_table: "DeltaTableLike", storage_options: Mapping[str, Any] | None = None, *, engine: str = "polars"
) -> "DeltaTableMeta":
    """Reads the delta log metadata with deltalake2db. A `deltalake.DeltaTable` is accepted for backwards
    compatibility, only its location is used, so pass the `storage_options` for it too."""
    from deltalake2db import DeltaTableMeta, get_deltalake_meta

    if isinstance(path_or_table, DeltaTableMeta):
        return path_or_table
    uri: Any = path_or_table if isinstance(path_or_table, str) else getattr(path_or_table, "table_uri", None)
    if callable(uri):
        uri = uri()
    path: str = uri if isinstance(uri, str) else str(path_or_table)
    if engine == "duckdb":
        import duckdb
        from deltalake2db import DuckDBMetaEngine

        with duckdb.connect() as con:
            return get_deltalake_meta(DuckDBMetaEngine(con), path, storage_options)
    from deltalake2db import PolarsMetaEngine

    return get_deltalake_meta(PolarsMetaEngine(), path, storage_options)


def get_arrow_schema(meta: "DeltaTableMeta") -> "pa.Schema":
    import deltalake
    import pyarrow as pa

    assert meta.schema is not None, "delta table has no schema"
    return pa.schema(deltalake.Schema.from_json(json.dumps(meta.schema)).to_arrow())  # type: ignore


def get_last_write_time(meta: "DeltaTableMeta") -> datetime:
    return meta.last_write_time
