from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

class Settings:
    app_name = os.getenv("APP_NAME", "Intelligent DevOps Incident Management")
    database_path = ROOT / os.getenv("DATABASE_PATH", "data/incidents.db")
    chroma_path = ROOT / os.getenv("CHROMA_PATH", "data/chroma")
    knowledge_path = ROOT / os.getenv("KNOWLEDGE_BASE_PATH", "knowledge_base")
    rag_top_k = int(os.getenv("RAG_TOP_K", "4"))
    llm_api_key = os.getenv("LLM_API_KEY", "")
    llm_model = os.getenv("LLM_MODEL", "")
    llm_base_url = os.getenv("LLM_BASE_URL", "")
    session_secret = os.getenv("SESSION_SECRET", "change-this-secret-before-deployment")
settings = Settings()
