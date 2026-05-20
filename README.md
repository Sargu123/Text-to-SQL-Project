Text-to-SQL AI Engine

An intelligent Text-to-SQL system built with Python that converts natural language questions into executable SQL queries using rule-based logic, intent detection, decomposition, and LLM-assisted query generation.

Features
Natural Language → SQL conversion
Intent detection engine
Question decomposition
Rule-based SQL generation
LLM-assisted query generation
SQL validation layer
Retry and correction mechanism
Database schema-aware querying
SQL execution pipeline
Benchmarking and logging

**Project Structure ---** 

project/
│
├── prompts/
│   ├── sql_prompts.py
│   └── decomposition_prompts.py
│
├── routes/
│   ├── query_routes.py
│   └── health_routes.py
│
├── schemas/
│   ├── request_schema.py
│   └── response_schema.py
│
├── services/
│   ├── benchmark_service.py
│   ├── llm_services.py
│   ├── logger_service.py
│   ├── query_executor.py
│   ├── retry_service.py
│   ├── schema_services.py
│   ├── sql_executor.py
│   ├── sql_generator.py
│   └── sql_validator.py
│
├── utils/
│   ├── logger.py
│   ├── Helpers.py
│
├── config.py
├── database.py
├── decomposer.py
├── intent_engine.py
├── rule_engine.py
├── startup.py
├── main.py
└── requirements.txt


**---- Architecture Flow**

User Question
      ↓
API Routes
      ↓
Intent Engine
      ↓
Question Decomposer
      ↓
SQL Generator
      ↓
SQL Validator
      ↓
Retry Service
      ↓
SQL Executor
      ↓
Benchmark + Logging
      ↓
Response


**----Core Components----**
**---Intent Engine---
Detects the user's intent from natural language queries.**
Example intents:

COUNT
SUM
AVG
GROUP BY
ORDER BY
FILTER
JOIN
AGGREGATION

**----SQL Generator----
Generates SQL queries using:**
Rule-based logic
Intent mapping
Schema awareness
LLM augmentation

**----SQL Validator----
Performs:**
SQL syntax checks
Dangerous query detection
Table validation
Column validation
Query sanitization

**---Retry Service---
Automatically retries failed SQL generation with:**

Error-aware correction
Prompt refinement
Query repair

**---Benchmark Service---**
**Tracks:**

Execution time
Query accuracy
Retry count
Success rate
