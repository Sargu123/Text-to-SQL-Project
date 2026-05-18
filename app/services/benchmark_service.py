import json
import time
from app.services.sql_generator import generate_sql
from app.services.sql_validator import validate_sql
from app.services.sql_executor import execute_sql

async def benchmark_pipeline(db, schema):

    with open("benchmark/benchmark_questions.json", "r") as f:
        benchmark_questions = json.load(f)

    results = []

    success = 0
    failed = 0

    for item in benchmark_questions:

        question = item["question"]

        try:
            start_total = time.time()

            # -------------------------
            # 1. SQL GENERATION
            # -------------------------
            sql = await generate_sql(question, schema)

            # -------------------------
            # 2. VALIDATION
            # -------------------------
            validate_sql(sql)

            # -------------------------
            # 3. EXECUTION (MISSING IN YOUR CODE)
            # -------------------------
            exec_start = time.time()
            result = execute_sql(db, sql)
            exec_time = round((time.time() - exec_start) * 1000, 2)

            total_time = round((time.time() - start_total) * 1000, 2)

            success += 1

            results.append({
                "question": question,
                "sql": sql,
                "result": result,
                "status": "success",
                "execution_latency_ms": exec_time,
                "total_latency_ms": total_time
            })

        except Exception as e:

            failed += 1

            results.append({
                "question": question,
                "status": "failed",
                "error_type": type(e).__name__,
                "error": str(e)
            })

    return {
        "total": len(benchmark_questions),
        "success": success,
        "failed": failed,
        "success_rate": round(success / len(benchmark_questions) * 100, 2),
        "results": results
    }