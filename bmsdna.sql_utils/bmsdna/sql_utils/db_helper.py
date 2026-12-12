from dataclasses import dataclass
from typing import Any, LiteralString, TypeVar

from bmsdna.sql_utils.dbapi import Connection
from bmsdna.sql_utils.query import SQLObjectNameType
from bmsdna.sql_utils.result import make_class_from_cursor
from bmsdna.sql_utils.sql_gen import get_param_style, get_proc_exec_sql

SomeDataClass = TypeVar("SomeDataClass")
Row = tuple


def get_one_real_row(cursor: Any) -> Row | None:
    while cursor.description is None or len(cursor.description) == 0:
        if not cursor.nextset():
            return None
    return cursor.fetchone()


def get_all_real_rows(cursor: Any) -> list[Row] | None:
    while cursor.description is None or len(cursor.description) == 0:
        if not cursor.nextset():
            return None
    return cursor.fetchall()


def execute_proc_with_results(
    result_type: type[SomeDataClass],
    connection: Connection,
    name: SQLObjectNameType,
    arg_dict: dict[LiteralString, Any] | None,
    commit=True,
) -> list[SomeDataClass] | None:
    with connection.cursor() as cur:
        st = get_param_style(connection)
        args = list(arg_dict.items()) if arg_dict else []
        str_sql = get_proc_exec_sql(name, args, st)
        prm_values = tuple([value for (_, value) in args])
        cur.execute(
            str_sql,
            prm_values,
        )

        row = get_all_real_rows(cur)
        if commit:
            connection.commit()
        assert cur.description is not None
        return make_class_from_cursor(result_type, cur.description, row)


def execute_proc_with_single_result(
    result_type: type[SomeDataClass],
    connection: Connection,
    name: SQLObjectNameType,
    arg_dict: dict[LiteralString, Any] | None,
    commit=True,
) -> SomeDataClass | None:
    with connection.cursor() as cur:
        st = get_param_style(connection)
        args = list(arg_dict.items()) if arg_dict else []
        str_sql = get_proc_exec_sql(name, args, st)
        prm_values = tuple([value for (_, value) in args])
        cur.execute(
            str_sql,
            prm_values,
        )

        row = get_one_real_row(cur)
        if commit:
            connection.commit()
        assert cur.description is not None
        return make_class_from_cursor(result_type, cur.description, row)


@dataclass(frozen=True)
class ExecInfo:
    row_counts: int
    messages: list[Any]


def execute_proc_no_result(
    connection: Connection,
    name: SQLObjectNameType,
    arg_dict: dict[LiteralString, Any] | None,
    commit=True,
):
    with connection.cursor() as cur:
        st = get_param_style(connection)
        args = list(arg_dict.items()) if arg_dict else []
        str_sql = get_proc_exec_sql(name, args, st)
        prm_values = tuple([value for (_, value) in args])
        prm_values = tuple([value for (_, value) in arg_dict.items()]) if arg_dict else ()
        messages = []
        row_counts = 0
        cur.execute(
            str_sql,
            prm_values,
        )
        if "messages" in dir(cur):
            messages.append(cur.messages)  # type: ignore
        row_counts = row_counts + (max(0, cur.rowcount))
        while cur.nextset():
            pass
        if commit:
            connection.commit()
        return ExecInfo(row_counts, messages)
