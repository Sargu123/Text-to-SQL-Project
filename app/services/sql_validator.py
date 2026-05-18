import re


# =================================================
# CLEAN SQL
# =================================================

def clean_sql(raw: str) -> str:

    if not raw:
        return ""

    sql = raw.strip()

    # -----------------------------------------
    # Remove markdown blocks
    # -----------------------------------------
    sql = sql.replace("```sql", "").replace("```", "")

    # -----------------------------------------
    # Normalize quotes
    # -----------------------------------------
    sql = sql.replace("`", '"')
    sql = sql.replace('\\"', '"')

    # -----------------------------------------
    # Extract only SELECT query
    # -----------------------------------------
    match = re.search(r"(SELECT[\s\S]+?)(;|$)", sql, re.IGNORECASE)

    if match:
        sql = match.group(1)

    return sql.strip()


# =================================================
# SQL KEYWORDS
# =================================================

SQL_KEYWORDS = {
    "SELECT", "FROM", "WHERE", "JOIN",
    "ON", "GROUP", "BY", "ORDER",
    "LIMIT", "COUNT", "SUM", "AVG",
    "MIN", "MAX", "AS", "AND", "OR",
    "INNER", "LEFT", "RIGHT",
    "DISTINCT", "HAVING"
}


# =================================================
# FORBIDDEN OPERATIONS
# =================================================

FORBIDDEN_KEYWORDS = {
    "DELETE", "DROP", "UPDATE", "INSERT",
    "ALTER", "TRUNCATE", "CREATE",
    "GRANT", "REVOKE"
}


# =================================================
# BUILD IDENTIFIERS FROM SCHEMA
# =================================================

def build_identifier_set(schema: dict):

    identifiers = set()

    for table, columns in schema.items():

        identifiers.add(table)

        for col in columns:

            # supports both formats:
            # ["col"] OR [{"column": "col"}]
            if isinstance(col, dict):
                identifiers.add(col.get("column"))
            else:
                identifiers.add(col)

    return identifiers


# =================================================
# SAFE IDENTIFIER QUOTING (PROTECTED)
# =================================================



def quote_identifiers(sql: str, schema: dict):

    identifiers = build_identifier_set(schema)
    identifiers = sorted(identifiers, key=len, reverse=True)

    # protect strings
    strings = []

    def protect_strings(match):
        strings.append(match.group(0))
        return f"__STR_{len(strings)-1}__"

    sql = re.sub(r"'[^']*'", protect_strings, sql)

    # -----------------------------------------
    # SAFE IDENTIFIER REPLACEMENT (NO SPLIT)
    # -----------------------------------------
    for ident in identifiers:

        if not ident:
            continue

        pattern = rf'(?<!")\b{re.escape(ident)}\b(?!")'

        sql = re.sub(
            pattern,
            lambda m: f'"{m.group(0)}"',
            sql
        )

    # restore strings
    for i, s in enumerate(strings):
        sql = sql.replace(f"__STR_{i}__", s)

    return sql


# =================================================
# SCHEMA VALIDATION
# =================================================

def validate_schema_usage(sql: str, schema: dict):

    allowed_tables = set(schema.keys())

    used_tables = re.findall(
        r'FROM\s+(\w+)|JOIN\s+(\w+)',
        sql,
        re.IGNORECASE
    )

    used_tables = {
        t for pair in used_tables for t in pair if t
    }

    for table in used_tables:

        if table not in allowed_tables:
            raise Exception(f"Invalid table used: {table}")


# =================================================
# VALIDATE SQL (MAIN FUNCTION)
# =================================================

def validate_sql(sql: str, schema: dict | None = None) -> str:

    if schema is None:
        schema = {}

    # -----------------------------------------
    # Step 1: Clean SQL
    # -----------------------------------------
    sql = clean_sql(sql)

    # -----------------------------------------
    # Step 2: Must be SELECT only
    # -----------------------------------------
    if not re.match(r"^\s*SELECT\b", sql, re.IGNORECASE):
        raise Exception("Only SELECT queries are allowed")

    # -----------------------------------------
    # Step 3: Block forbidden keywords
    # -----------------------------------------
    upper_sql = sql.upper()

    for keyword in FORBIDDEN_KEYWORDS:

        if re.search(rf"\b{keyword}\b", upper_sql):
            raise Exception(
                f"Forbidden keyword detected: {keyword}"
            )

    # -----------------------------------------
    # Step 4: Prevent multi-statement attacks
    # -----------------------------------------
    parts = [p.strip() for p in sql.split(";") if p.strip()]

    if len(parts) > 1:
        raise Exception(
            "Multiple SQL statements are not allowed"
        )

    # -----------------------------------------
    # Step 5: Schema validation
    # -----------------------------------------
    if schema:
        validate_schema_usage(sql, schema)
        sql = quote_identifiers(sql, schema)

    return sql.strip()