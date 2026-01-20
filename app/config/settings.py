import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_KEYS = [k.strip() for k in os.getenv("GEMINI_KEYS", "").split(",") if k.strip()]
COHERE_KEYS = os.getenv("COHERE_API_KEY", "").split(",")

GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL_NAME")

# ----- TopK configuration (override via environment) -----
def _get_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except Exception:
        return default

TOPK_NORMAL = _get_int("TOPK_NORMAL", 200)
TOPK_NORMAL_SINGLE_METHOD = _get_int("TOPK_NORMAL_SINGLE_METHOD", 200)
TOPK_TEMPORAL = _get_int("TOPK_TEMPORAL", 200)
TOPK_PREV = _get_int("TOPK_PREV", 250)
TOPK_IS = _get_int("TOPK_IS", 200)
