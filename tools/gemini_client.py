import os
import logging
from google import genai
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

client = None

if API_KEY:
    client = genai.Client(api_key=API_KEY)
else:
    logger.critical("Gemini client initialization failed: GEMINI_API_KEY is missing.")


def ask_gemini(prompt):
    """
    FAIL-FAST Gemini wrapper with thread-safe operational telemetry.
    """
    if not prompt:
        logger.warning("Invocation aborted: empty prompt passed to ask_gemini.")
        return None

    if not client:
        logger.error("Execution refused: Gemini client is uninitialized.")
        return None

    logger.info("Initiating Gemini API call. Payload weight: %s characters.", len(prompt))

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
        )

        if response and hasattr(response, "text") and response.text:
            token_output = response.text.strip()
            logger.info("Gemini token generation successful. Received: %s characters.", len(token_output))
            return token_output

        logger.error("Gemini API finished without text content.")
        return None

    except Exception as e:
        logger.error("Critical execution error during Gemini API dispatch: %s", e, exc_info=True)
        raise e
