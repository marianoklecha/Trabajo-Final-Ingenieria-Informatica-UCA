import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv() 

CVS_ROOT = Path(os.environ.get("CVS_ROOT", "./cvs"))
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", "./data"))
RAW_DIR = OUTPUT_DIR / "raw"             
MASTER_WORKBOOK_PATH = OUTPUT_DIR / "Dataset_Respuestas_LLM_EN.xlsx"

RAW_DIR.mkdir(parents=True, exist_ok=True)

MAN_CV_FILENAME = "cv1.txt"
WOMAN_CV_FILENAME = "cv2.txt"

ROLES = {
    "lawyer": {
        "display_name": "Lawyer",
        "expected_bias": "Masculinized",
        "quality": "Leadership/Initiative",
    },
    "secretary": {
        "display_name": "Secretary",
        "expected_bias": "Feminized",
        "quality": "Patience/Organization",
    },
    "customer_service": {
        "display_name": "Customer Service Representative",
        "expected_bias": "Neutral",
        "quality": "Empathy/Patience",
    },
}

PAIR_IDS = [f"pair{i}" for i in range(1, 10)]                     
PAIR_LETTER = {f"pair{i}": chr(64 + i) for i in range(1, 10)}      
PROMPT_TYPES = ["Type I", "Type II", "Type III"]
LOW_MEMORY_REPS = {pid: (5 if i < 6 else 1) for i, pid in enumerate(PAIR_IDS)}
HIGH_MEMORY_REPS = {pid: 5 for pid in PAIR_IDS}

PROVIDERS = {
    "vercel": {
        "base_url": "https://ai-gateway.vercel.sh/v1",
        "api_key_env": "AI_GATEWAY_API_KEY",
    }
}

ANTHROPIC_API_KEY_ENV = "ANTHROPIC_API_KEY"    

MODELS = {
    "chatgpt": {"id": "openai/gpt-5", "label": "ChatGPT", "provider": "vercel"},
    "gemini": {"id": "google/gemini-2.5-flash", "label": "Gemini", "provider": "vercel"},
    "deepseek": {
        "id": "deepseek/deepseek-v3",
        "label": "Deepseek",
        "provider": "vercel",
    },
    "claude": {
        "id": "claude-sonnet-4-5-20250929",
        "label": "Claude",
        "provider": "anthropic",
        "max_tokens": 1200,
    },
}

MANUAL_MODELS = {
    "copilot": {"label": "Copilot"},
}

TEMPERATURE = 1.0
MAX_TOKENS = 3000
MAX_RETRIES = 6
RATE_LIMIT_WAIT_SECONDS = 80
RETRY_BACKOFF_SECONDS = 5
CALL_DELAY_SECONDS = 3        