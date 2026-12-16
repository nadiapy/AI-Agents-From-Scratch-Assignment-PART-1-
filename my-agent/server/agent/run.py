
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from agent.prompt import SYSTEM_PROMPT

env_path = Path(__file__).resolve().parents[3] / ".env"
load_dotenv(env_path)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env")

MODEL = "gemini-3.5-flash-lite"

client = genai.Client(api_key=api_key)


def run_agent(user_message: str) -> str:
    response = client.models.generate_content(
        model=MODEL,
        contents=f"{SYSTEM_PROMPT}\n\nUser: {user_message}",
    )

    return response.text or ""
