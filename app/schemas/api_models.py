from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class AskRequest(BaseModel):
    question: str

class AskResponse(BaseModel):

    question: str
    schema_used: str
    generated_sql: str
    result: List[Dict[str, Any]]
    execution_time_ms: float
    retry_attempted: bool
    status: str
    error: Optional[str] = None