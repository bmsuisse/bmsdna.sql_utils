# Libary for minimal SQL Server Utils

- Call a stored proc with results and store in a data class list
- Load a Table from DeltaLake into SQL Server

This package has very few docs. It's used internally and maybe documented better in a later stage

## Connections

Connections are made with [`mssql-python`](https://pypi.org/project/mssql-python/), which ships its own driver. Do not specify `Driver=` in connection strings.

## Migrating to 0.15

- `pyodbc`, `aioodbc` and `arrow-odbc` are no longer used. The `odbc` extra, `bmsdna.sql_utils.async_db_helper` and the `odbc`/`odbc_driver` arguments of `build_connection_string` are gone.
- `mssql-python` is now a regular dependency, the `mssql` extra is gone.
- `MultipleActiveResultSets` is not a valid connection string keyword for `mssql-python`.
- Delta sources now use `deltalake2db` 1.x. `DeltaSource` / `DeltaPolarsSource` accept a path or a `deltalake2db.DeltaTableMeta`; passing a `deltalake.DeltaTable` only uses its location, so also pass `storage_options`.
