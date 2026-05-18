
import re
def reduce_schema(schema: dict, question: str):

    q = question.lower()
    reduced = {}

    for table, cols in schema.items():

        table_match = table.lower() in q

        matched_cols = [
            c for c in cols
            if c["column"].lower() in q
        ]

        # include table if:
        # - table is mentioned OR
        # - any column matches
        if table_match or matched_cols:

            reduced[table] = cols

    # fallback: avoid empty schema
    if not reduced:
        return schema

    return reduced

def format_schema_for_llm(schema: dict):

    lines = []

    for table, columns in schema.items():

        col_names = [
            col["column"] for col in columns
        ]

        lines.append(
            f"{table}: {', '.join(col_names)}"
        )

    return "\n".join(lines)


def clean_sql(raw: str) -> str:

    if not raw:
        return ""

    sql = raw.strip()

    # --------------------------------------------
    # 1. REMOVE MARKDOWN
    # --------------------------------------------
    sql = sql.replace("```sql", "")
    sql = sql.replace("```", "")

    # --------------------------------------------
    # 2. CONVERT MYSQL BACKTICKS → POSTGRES QUOTES
    # --------------------------------------------
    sql = sql.replace("`", '"')

    # --------------------------------------------
    # 3. REMOVE ESCAPED QUOTES
    # --------------------------------------------
    sql = sql.replace('\\"', '"')

    # --------------------------------------------
    # 4. EXTRACT FIRST SELECT STATEMENT
    # --------------------------------------------
    match = re.search(
        r"(SELECT[\s\S]+?;?)$",
        sql,
        re.IGNORECASE
    )

    if match:
        sql = match.group(1)

    # --------------------------------------------
    # 5. FINAL CLEANUP
    # --------------------------------------------
    sql = sql.strip()

    return sql