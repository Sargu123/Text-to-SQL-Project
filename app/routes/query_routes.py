from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas.api_models import AskRequest
from app.schemas.api_models import AskResponse
from app.services.schema_services import load_database_schema
from sqlalchemy import text
from fastapi import FastAPI

from app.services.sql_generator import (
    generate_sql
)

from app.services.sql_validator import (
    validate_sql
)

from app.services.query_executor import (
    execute_sql
)

from app.services.retry_service import (
    retry_fix_sql
)

import logging

router = APIRouter()

logger = logging.getLogger()

@router.post(
    "/ask",
    response_model=AskResponse
)

async def ask_question(
    request: AskRequest,
    db: AsyncSession = Depends(get_db)
):
    schema = await load_database_schema(db)

    retry_attempted = False

    # -------------------------
    # STEP 1: Generate SQL
    # -------------------------
    sql = await generate_sql(request.question, schema)

    try:
        validate_sql(sql)

        execution = await execute_sql(db, sql)

        logger.info({
            "question": request.question,
            "sql": sql,
            "status": "success"
        })

        return AskResponse(
            question=request.question,
            schema_used=str(schema),
            generated_sql=sql,
            result=execution["rows"],
            execution_time_ms=execution["execution_time_ms"],
            retry_attempted=False,
            status="success"
        )

    except Exception as e:
        retry_attempted = True

        # -------------------------
        # STEP 2: Retry Agent (Fix SQL)
        # -------------------------
        try:
            fixed_sql = await retry_fix_sql(
                request.question,
                schema,
                sql,
                str(e)
            )

            validate_sql(fixed_sql)

            execution = await execute_sql(db, fixed_sql)

            logger.info({
                "question": request.question,
                "sql": fixed_sql,
                "status": "retry_success"
            })

            return AskResponse(
                question=request.question,
                schema_used=str(schema),
                generated_sql=fixed_sql,
                result=execution["rows"],
                execution_time_ms=execution["execution_time_ms"],
                retry_attempted=True,
                status="success_after_retry"
            )

        except Exception as retry_error:

            logger.error({
                "question": request.question,
                "sql": sql,
                "error": str(retry_error)
            })

            return AskResponse(
                question=request.question,
                schema_used=str(schema),
                generated_sql=sql,
                result=[],
                execution_time_ms=0,
                retry_attempted=True,
                status="failed",
                error=str(retry_error)
            )