import logging
import os
from pythonjsonlogger import jsonlogger

os.makedirs("logs", exist_ok=True)

logger = logging.getLogger()
logger.setLevel(logging.INFO)
handler = logging.FileHandler(
    "logs/query_logs.log"
)

logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
formatter = jsonlogger.JsonFormatter()
handler.setFormatter(formatter)

logger.addHandler(handler)