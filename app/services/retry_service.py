
from app.services.llm_services import ask_llm


async def retry_fix_sql(
    question,
    schema,
    sql,
    error):
    with open("app/prompts/retry_prompt.txt","r") as f:

        template = f.read()

    prompt = template.format(
        question=question,
        schema=schema,
        sql=sql,
        error=error
    )

    fixed_sql = await ask_llm(prompt)

    fixed_sql = fixed_sql.replace(
        "```sql",
        ""
    )
    fixed_sql = fixed_sql.replace(
        "```",
        ""
    )

    return fixed_sql.strip()