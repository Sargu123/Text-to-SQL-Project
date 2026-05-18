from sqlalchemy import text

async def load_database_schema(db):

    query = """
    SELECT
        table_name,
        column_name,
        data_type
    FROM information_schema.columns
    WHERE table_schema='public'
    ORDER BY table_name;
    """

    result = await db.execute(text(query))
    rows = result.mappings().all()

    schema = {}

    for row in rows:

        table = row["table_name"]

        if table not in schema:
            schema[table] = []

        schema[table].append({
            "column": row["column_name"],
            "type": row["data_type"]
        })

    return schema