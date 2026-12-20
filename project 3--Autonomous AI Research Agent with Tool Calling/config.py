"""Central configuration for the research agent.

All settings come from environment variables (loaded from a local ".env" file
by python-dotenv). Secrets such as API keys are NEVER hard-coded.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# The ONLY folder the file-reader tool is allowed to read from.
DATA_DIR = BASE_DIR / "data"

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash").strip()
TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0"))

MAX_SEARCH_RESULTS = int(os.getenv("MAX_SEARCH_RESULTS", "5"))
MAX_FILE_CHARS = 20_000          # truncate very large files before sending to the LLM
ALLOWED_EXTENSIONS = {".txt", ".md"}
RECURSION_LIMIT = 25             # safety cap on agent steps (prevents infinite loops)


class ConfigError(Exception):
    """Raised when required configuration is missing."""


def validate_config() -> None:
    """Fail early with a friendly message if the API key is missing."""
    if not GOOGLE_API_KEY or GOOGLE_API_KEY == "your_api_key_here":
        raise ConfigError(
            "GOOGLE_API_KEY is missing. Copy .env.example to .env and add your "
            "key (free at https://aistudio.google.com/apikey)."
        )
