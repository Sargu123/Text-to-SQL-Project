import time
import traceback
from sqlalchemy import text


def safe_value(v):
    if isinstance(v, bytes):
        return v.decode("utf-8", errors="ignore")
    return v


async def execute_sql(db, sql: str):

    start = time.time()

    try:
        result = await db.execute(text(sql))

        rows = result.mappings().all()

        execution_time_ms = round(
            (time.time() - start) * 1000,
            2
        )

        return {
            "status": "success",
            "rows": [dict(row) for row in rows],
            "row_count": len(rows),
            "execution_time_ms": execution_time_ms,
            "error": None
        }

    except Exception as e:

        return {
            "status": "failed",
            "rows": [],          # FIXED
            "row_count": 0,      # FIXED
            "error": repr(e),
            "traceback": traceback.format_exc(),
            "execution_time_ms": round(
                (time.time() - start) * 1000,
                2
            )
        }