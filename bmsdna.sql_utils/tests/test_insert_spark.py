from pathlib import Path
from typing import TYPE_CHECKING

import pytest

# resolved at import time: blocking path calls do not belong in the async tests
USER2_DELTA = str(Path("tests/data/user2").resolve())
FAKER_DELTA = str(Path("tests/data/faker").resolve())

if TYPE_CHECKING:
    from pyspark.sql import SparkSession

    from tests.conftest import DbConnection


@pytest.mark.asyncio
async def test_insert_user2(connection: "DbConnection", spark_session: "SparkSession"):
    from bmsdna.sql_utils.db_io.source_spark import SourceSpark

    df = spark_session.sql(f'select * from delta.`{USER2_DELTA}` order by "User_-_iD", __timestamp')

    s = SourceSpark(df)
    from tests.utils import execute_compare

    await execute_compare(
        source=s,
        keys=["User_-_iD", "__timestamp"],
        connection=connection,
        delta_path="tests/data/user2",
        target_table=("lake_import", "user_from_spark"),
    )


@pytest.mark.asyncio
async def test_insert_user2_json(connection: "DbConnection", spark_session: "SparkSession"):
    from bmsdna.sql_utils.db_io.source_spark import SourceSpark

    df = spark_session.sql(f'select * from delta.`{USER2_DELTA}` order by "User_-_iD", __timestamp')

    s = SourceSpark(df)
    s.use_json_insert = True
    from tests.utils import execute_compare

    await execute_compare(
        source=s,
        keys=["User_-_iD", "__timestamp"],
        connection=connection,
        delta_path="tests/data/user2",
        target_table=("lake_import", "user_from_spark"),
    )


@pytest.mark.asyncio
# @pytest.mark.skip("invalid characters, must be fixed in lakeapi2sql")
async def test_insert_faker(connection: "DbConnection", spark_session: "SparkSession"):
    from bmsdna.sql_utils.db_io.source_spark import SourceSpark

    df = spark_session.sql(f"select * from delta.`{FAKER_DELTA}`")

    s = SourceSpark(df)
    s.use_json_insert = False
    from tests.utils import execute_compare

    await execute_compare(
        source=s,
        keys=["id"],
        connection=connection,
        delta_path="tests/data/faker",
        target_table=("lake_import", "faker_from_spark"),
        test_data=False,  # date types / unicode seems to be broken by pandas
    )


@pytest.mark.asyncio
async def test_insert_faker_json(connection: "DbConnection", spark_session: "SparkSession"):
    from bmsdna.sql_utils.db_io.source_spark import SourceSpark

    df = spark_session.sql(f"select * from delta.`{FAKER_DELTA}`")

    s = SourceSpark(df)
    s.use_json_insert = True
    from tests.utils import execute_compare

    await execute_compare(
        source=s,
        keys=["id"],
        connection=connection,
        delta_path="tests/data/faker",
        target_table=("lake_import", "faker_from_spark"),
        test_data=False,  # date types / unicode seems to be broken by pandas
    )
