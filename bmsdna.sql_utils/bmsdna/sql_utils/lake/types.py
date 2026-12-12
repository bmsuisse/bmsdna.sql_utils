from dataclasses import dataclass
from typing import NotRequired, Optional

import sqlglot.expressions as ex
from typing_extensions import TypedDict


class FieldType(TypedDict):
    type_str: str
    fields: NotRequired[list["FieldWithType"] | None]
    inner: NotRequired[Optional["FieldType"]]


@dataclass(frozen=True)
class SQLField:
    column_name: str
    data_type: ex.DataType


class FieldWithType(TypedDict):
    name: str
    type: FieldType
    max_str_length: NotRequired[int | None]


class LakeMetadata(TypedDict):
    partition_values: list[dict]
    partition_columns: list[str]
    max_string_lengths: dict[str, int]
    schema: list[FieldWithType]
    modified_date: str


class LakeMetadataWithIntegrity(LakeMetadata):
    has_integrity_value: bool
    integrity_sums: list[dict]
    sql_integrity_sums: list[dict]
