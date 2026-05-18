from app.services.llm_services import ask_llm
from app.utils.helpers import clean_sql, reduce_schema, format_schema_for_llm

from app.rule_engine import RuleEngine
from app.decomposer import Decomposer
from app.services.sql_validator import validate_sql


decomposer = Decomposer()
rule_engine = RuleEngine()


async def generate_sql(question: str, schema: dict):

    # ------------------------------------------------
    # 1. 🧠 DECOMPOSER (MAIN SOURCE OF TRUTH)
    # ------------------------------------------------
    decomposition = decomposer.decompose(question)

    intent = decomposition.get("intent")
    tables = decomposition.get("tables", [])
    joins = decomposition.get("joins", [])
    filters = decomposition.get("filters", [])
    group_by = decomposition.get("group_by", [])
    aggregations = decomposition.get("aggregations", [])

    # ------------------------------------------------
    # 2. ⚡ RULE ENGINE (FAST PATH)
    # ------------------------------------------------
    rule_sql = rule_engine.build_sql(intent, question)

    if rule_sql:
        return clean_sql(rule_sql)

    # ------------------------------------------------
    # 3. 🔽 REDUCE SCHEMA (ONLY FOR LLM)
    # ------------------------------------------------
    reduced_schema = reduce_schema(schema, question)
    schema_text = format_schema_for_llm(reduced_schema)

    # ------------------------------------------------
    # 4. 🧠 BUILD ENRICHED PROMPT
    # ------------------------------------------------
    with open("app/prompts/sql_prompt.txt", "r") as f:
        template = f.read()

    prompt = template.format(
        schema=schema_text,
        question=question,
        decomposition={
            "intent": intent,
            "tables": tables,
            "joins": joins,
            "filters": filters,
            "group_by": group_by,
            "aggregations": aggregations
        }
    )

    # ------------------------------------------------
    # 5. 🧠 LLM FALLBACK
    # ------------------------------------------------
    sql = await ask_llm(prompt)

    # ------------------------------------------------
    # 6. 🧼 CLEAN OUTPUT
    # ------------------------------------------------
    sql = validate_sql(sql, schema)

    return sql.strip()