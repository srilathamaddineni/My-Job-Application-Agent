import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent

load_dotenv(PROJECT_ROOT / ".env")

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
GMAIL_SENDER = "srilatha.maddineni17@gmail.com"
MODEL = "claude-opus-4-5"
MAX_ITERATIONS = 10
RESUME_PATH = str(PROJECT_ROOT / "assets" / "Srilatha_Maddineni_Resume.pdf")
CREDENTIALS_PATH = str(PROJECT_ROOT / "credentials.json")
TOKEN_PATH = str(PROJECT_ROOT / "token.json")
