import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

gemini_api_key = os.getenv("GEMINI_API_KEY")
supabase_url = os.getenv("SUPABASE_URL")
supabase_secret_key = os.getenv("SUPABASE_SECRET_KEY")

CHAT_MODEL = "gemini-3.5-flash-lite"
EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSIONS = 1536
GEMINI_TIMEOUT_MS = 30_000
DATABASE_TIMEOUT_SECONDS = 15
DAILY_REQUEST_LIMIT = 100
PER_MINUTE_REQUEST_LIMIT = 5

if __name__ == "__main__":
    if gemini_api_key:
        print("GEMINI_API_KEY is set.")
    else:
        print("GEMINI_API_KEY is not set. Please check your .env file.")
    if supabase_url and supabase_secret_key:
        print("Supabase credentials are set.")
    else:
        print("Supabase credentials are not set. Please check your .env file.")