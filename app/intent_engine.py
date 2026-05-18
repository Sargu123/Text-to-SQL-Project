
class IntentEngine:

    def detect(self, question: str):

        q = question.lower()

        # 🔢 aggregation
        if any(word in q for word in ["count", "how many"]):
            return "COUNT"

        if "average" in q or "avg" in q:
            return "AVG"

        if "total" in q or "sum" in q:
            return "SUM"

        # 📊 group by detection (VERY IMPORTANT)
        if "per" in q or "by" in q:
            return "GROUP_BY"

        # 🔗 join detection
        if "with" in q or "and" in q:
            return "JOIN"

        # default
        return "SELECT"