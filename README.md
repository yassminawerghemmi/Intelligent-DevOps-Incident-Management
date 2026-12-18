# Intelligent DevOps Incident Management

An AI-powered application for detecting, analyzing, and managing DevOps incidents using **FastAPI, LangGraph, RAG, ChromaDB, and SQLite**.

## Features

- User registration, sign-in, and sign-out.
- Log analysis and incident classification.
- RAG-based retrieval from Markdown and text knowledge-base documents.
- LangGraph workflow: log analysis → document retrieval → diagnosis → remediation planning.
- AI-generated root-cause diagnosis and remediation recommendations.
- Human approval or rejection of proposed solutions; no system commands are executed.
- Incident history stored in SQLite.
- API documentation through Swagger UI.

## Technologies

- **Backend:** Python, FastAPI, Pydantic
- **AI workflow:** LangGraph, LangChain
- **Retrieval:** RAG, ChromaDB
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **LLM provider:** Groq API (optional)
- **Server:** Uvicorn

## Installation on Windows

Python 3.11 is recommended. Run these commands from the project directory in PowerShell:

```powershell
py -3.11 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set a strong random value for `SESSION_SECRET` in `.env` before deployment.

## Run the application

```powershell
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 for the application or http://127.0.0.1:8000/docs for the API documentation. Create an account from the sign-in page.

## Optional Groq configuration

Add your credentials to `.env`:

```env
LLM_API_KEY=your_api_key
LLM_MODEL=llama-3.3-70b-versatile
LLM_BASE_URL=https://api.groq.com/openai/v1
```

Without an API key, the application uses its built-in fallback diagnosis and remediation plans.

## RAG knowledge base

Add `.md` or `.txt` files to `knowledge_base/`, then select **Re-index knowledge base** in the application.

## Security and limitations

Passwords are hashed with PBKDF2-HMAC-SHA256 and sessions are signed. This prototype is intended for local use. Before production deployment, enable HTTPS, configure a strong `SESSION_SECRET`, add CSRF protection and rate limiting, and isolate incident data by user. Incident records are currently stored in a shared local SQLite database. No commands are executed on the infrastructure.

## Project structure

- `app/graph.py` — LangGraph workflow
- `app/rag.py` — ChromaDB and document ingestion
- `app/analyzer.py` — log analysis
- `app/main.py` — API and authentication
- `app/database.py` — SQLite, accounts, and incidents
- `app/static/` — web interface
- `knowledge_base/` — sample technical documentation
