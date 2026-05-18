from app.decomposer import Decomposer
decomposer = Decomposer()
class RuleEngine:

    def build_sql(self, intent: str, question: str):

        q = question.lower()

        decomposition = decomposer.decompose(question)

        # -----------------------------
        # GROUP BY
        # -----------------------------
        if intent == "GROUP_BY":
            return self._dynamic_group_by(q)

        # -----------------------------
        # COUNT
        # -----------------------------
        if intent == "COUNT":
            table = self._detect_table(q)
            return f"SELECT COUNT(*) FROM {table};"

        # -----------------------------
        if intent == "SELECT":

            table = self._detect_table(q)

            # 🔥 USE DECOMPOSER OUTPUT
            columns = decomposition.get("columns", [])

            # fallback if no columns detected
            if not columns:
                columns = self._guess_columns(table)

            if not columns:
                return f"SELECT * FROM {table};"

            cols_sql = ", ".join(columns)

            return f"SELECT {cols_sql} FROM {table};"

        return None

    # -----------------------------
    # GROUP BY ENGINE
    # -----------------------------
    def _dynamic_group_by(self, q: str):

        table = self._detect_table(q)

        group_column = self._pick_group_column(table)
        measure_column = self._pick_measure_column(table)

        return f"""
        SELECT {group_column}, COUNT({measure_column}) AS total
        FROM {table}
        GROUP BY {group_column};
        """

    # -----------------------------
    # GROUP COLUMN
    # -----------------------------
    def _pick_group_column(self, table: str):

        group_map = {
            "customers": "country",
            "orders": "status",
            "products": "productLine",
            "employees": "jobTitle",
            "payments": "customerNumber",
            "orderdetails": "orderNumber",
            "offices": "country",
            "productlines": "productLine"
        }

        return group_map.get(table, "id")

    # -----------------------------
    # MEASURE COLUMN
    # -----------------------------
    def _pick_measure_column(self, table: str):

        measure_map = {
            "customers": "customerNumber",
            "orders": "orderNumber",
            "products": "productCode",
            "employees": "employeeNumber",
            "payments": "amount",
            "orderdetails": "orderNumber",
            "offices": "officeCode",
            "productlines": "productLine"
        }

        return measure_map.get(table, "*")

    # -----------------------------
    # TABLE DETECTION
    # -----------------------------
    def _detect_table(self, q: str):

        if "customer" in q:
            return "customers"
        if "order" in q:
            return "orders"
        if "product" in q:
            return "products"
        if "payment" in q:
            return "payments"
        if "employee" in q:
            return "employees"
        if "office" in q:
            return "offices"
        if "productline" in q:
            return "productlines"

        return "products"

    # -----------------------------
    # COLUMN FALLBACK
    # -----------------------------
    def _guess_columns(self, table: str):

        column_map = {
            "products": ["productName", "buyPrice"],
            "customers": ["customerName", "country"],
            "orders": ["orderNumber", "status"],
            "payments": ["amount"],
            "employees": ["firstName", "lastName"],
            "offices": ["city", "country"],
            "orderdetails": ["productCode", "priceEach"],
            "productlines": ["productLine"]
        }

        return column_map.get(table, [])