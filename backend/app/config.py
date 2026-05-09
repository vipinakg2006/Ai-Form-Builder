import os
from dotenv import load_dotenv

load_dotenv()

# Choose provider: "openai" or "groq"
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Groq (free)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")