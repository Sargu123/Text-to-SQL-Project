import re
import httpx
from app.config import settings


def clean_llm_output(text: str) -> str:

    if not text:
        return ""

    text = text.strip()

    # Remove markdown formatting
    text = text.replace("```sql", "")
    text = text.replace("```", "")

    # Extract SQL query only
    match = re.search(
        r"(SELECT[\s\S]*?;)",
        text,
        re.IGNORECASE
    )

    if match:
        return match.group(1).strip()

    return text.strip()


async def ask_llm(prompt: str):

    timeout = httpx.Timeout(
        connect=30.0,
        read=300.0,
        write=30.0,
        pool=30.0
    )

    try:

        async with httpx.AsyncClient(
            timeout=timeout
        ) as client:

            response = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": settings.OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0,
                        "num_predict": 200
                    }
                }
            )

            response.raise_for_status()

            data = response.json()

            raw = data.get("response", "")

            cleaned = clean_llm_output(raw)

            return cleaned

    except httpx.ReadTimeout:

        return "ERROR: Ollama request timed out"

    except httpx.ConnectError:

        return "ERROR: Cannot connect to Ollama server"

    except httpx.HTTPStatusError as e:

        return f"ERROR: HTTP {e.response.status_code}"

    except Exception as e:

        return f"ERROR: {repr(e)}"