import re


class Decomposer:

    def __init__(self):

        # -----------------------------
        # TABLE KEYWORDS
        # -----------------------------
        self.table_keywords = {
            "customer": "customers",
            "customers": "customers",

            "order": "orders",
            "orders": "orders",

            "orderdetail": "orderdetails",
            "orderdetails": "orderdetails",

            "product": "products",
            "products": "products",

            "productline": "productlines",
            "productlines": "productlines",

            "payment": "payments",
            "payments": "payments",

            "employee": "employees",
            "employees": "employees",

            "office": "offices",
            "offices": "offices"
        }

        # -----------------------------
        # ALL COLUMNS
        # -----------------------------
        self.schema_map = {
        "customers": [
        "customerNumber", "customerName", "contactLastName",
        "contactFirstName", "phone", "addressLine1",
        "addressLine2", "city", "state", "postalCode",
        "country", "salesRepEmployeeNumber", "creditLimit"
    ],
        "products": [
        "productCode", "productName", "productLine",
        "productScale", "productVendor", "productDescription",
        "quantityInStock", "buyPrice", "MSRP"
    ],
        "productlines": [
        "productLine", "textDescription", "htmlDescription", "image"
    ],
        "orders": [
        "orderNumber", "orderDate", "requiredDate",
        "shippedDate", "status", "comments", "customerNumber"
    ],
        "orderdetails": [
        "orderNumber", "productCode", "quantityOrdered",
        "priceEach", "orderLineNumber"
    ],
        "payments": [
        "customerNumber", "checkNumber", "paymentDate", "amount"
    ],
        "employees": [
        "employeeNumber", "lastName", "firstName",
        "extension", "email", "officeCode",
        "reportsTo", "jobTitle"
    ],
        "offices": [
        "officeCode", "city", "phone", "addressLine1",
        "addressLine2", "state", "country",
        "postalCode", "territory"
    ]
}

    # =================================================
    # MAIN DECOMPOSE
    # =================================================
    def decompose(self, question: str):

        q = question.lower()

        return {
            "intent": self.detect_intent(q),
            "tables": self.detect_tables(q),
            "columns": self.detect_columns(q),
            "filters": self.detect_filters(q),
            "joins": self.detect_joins(q),
            "group_by": self.detect_group_by(q),
            "order_by": self.detect_order_by(q),
            "limit": self.detect_limit(q)
        }

    # =================================================
    # INTENT
    # =================================================
    def detect_intent(self, q):

        if "count" in q or "how many" in q:
            return "COUNT"

        if "average" in q or "avg" in q:
            return "AVG"

        if "sum" in q or "total" in q:
            return "SUM"

        if "max" in q or "highest" in q:
            return "MAX"

        if "min" in q or "lowest" in q:
            return "MIN"

        if "per" in q or "group by" in q:
            return "GROUP_BY"

        # 🔥 IMPORTANT FIX
        if any(x in q for x in ["all", "list", "show", "display", "get"]):
            return "SELECT_ALL"

        return "SELECT"

    # =================================================
    # TABLE DETECTION
    # =================================================
    def detect_tables(self, q):

        tables = []

        for key, table in self.table_keywords.items():
            if key in q:
                tables.append(table)

        return list(set(tables))

    # =================================================
    # COLUMN DETECTION (FIXED)
    # =================================================
    def detect_columns(self, q):

        detected = []

        alias_map = {
            "name": ["customername", "productname", "firstname", "lastname"],
            "price": ["buyprice", "priceeach", "msrp", "amount"],
            "country": ["country"],
            "city": ["city"],
            "status": ["status"]
        }

        for key, cols in alias_map.items():
            if key in q:
                detected.extend(cols)

        return list(set(detected))

    # =================================================
    # FILTERS
    # =================================================
    def detect_filters(self, q):

        filters = {}

        countries = ["germany", "usa", "france", "canada"]

        for c in countries:
            if c in q:
                filters["country"] = c.title()

        return filters

    # =================================================
    # JOINS
    # =================================================
    def detect_joins(self, q):

        joins = []

        if "customer" in q and "order" in q:
            joins.append("customers.customerNumber = orders.customerNumber")

        if "product" in q and "order" in q:
            joins.append("orders.orderNumber = orderdetails.orderNumber")

        if "product" in q and "productline" in q:
            joins.append("products.productLine = productlines.productLine")

        return joins

    # =================================================
    # GROUP BY
    # =================================================
    def detect_group_by(self, q):

        groups = []

        group_map = {
            "country": "country",
            "status": "status",
            "product line": "productline",
            "city": "city"
        }

        for k, v in group_map.items():
            if k in q:
                groups.append(v)

        return list(set(groups))

    # =================================================
    # ORDER BY
    # =================================================
    def detect_order_by(self, q):

        if "highest" in q or "top" in q:
            return "DESC"

        if "lowest" in q:
            return "ASC"

        return None

    # =================================================
    # LIMIT
    # =================================================
    def detect_limit(self, q):

        match = re.search(r"top\s+(\d+)", q)
        return int(match.group(1)) if match else None