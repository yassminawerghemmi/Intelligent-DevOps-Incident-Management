from pathlib import Path
import re
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from starlette.middleware.sessions import SessionMiddleware
from pydantic import BaseModel, Field, EmailStr
from typing import Literal
from app.config import settings
from app.graph import run_workflow
from app.database import init_db, create, get, all_items, decide, create_user, get_user_by_email, get_user, verify_password
from app.rag import reindex

app = FastAPI(title=settings.app_name, version="1.1.0")
app.add_middleware(SessionMiddleware, secret_key=settings.session_secret, same_site="lax", https_only=False, max_age=60*60*8)
static = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static), name="static")

class AnalyzeRequest(BaseModel):
    logs: str = Field(min_length=5, max_length=50000)
    service: str = "unknown-service"
    environment: str = "development"
class ApprovalRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    comment: str = ""
class AuthRequest(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)

def current_user(request: Request):
    user_id = request.session.get("user_id")
    user = get_user(user_id) if user_id else None
    if not user:
        request.session.clear()
        raise HTTPException(status_code=401, detail="Please sign in to continue.")
    return user

@app.on_event("startup")
def startup():
    init_db()
    try: reindex()
    except Exception as e: print("RAG indexing:", e)

@app.get("/")
def home(): return FileResponse(static / "index.html")
@app.get("/api/health")
def health(): return {"status":"ok", "llm_configured":bool(settings.llm_api_key and settings.llm_model)}
@app.post("/api/auth/register")
def register(req: AuthRequest, request: Request):
    email = req.email.lower().strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(400, "Invalid email address.")
    if get_user_by_email(email): raise HTTPException(409, "An account with this email already exists.")
    try: user = create_user(email, req.password)
    except Exception: raise HTTPException(400, "Unable to create this account.")
    request.session["user_id"] = user["id"]
    return {"user": user}
@app.post("/api/auth/login")
def login(req: AuthRequest, request: Request):
    user = get_user_by_email(req.email)
    if not user or not verify_password(req.password, user["password_hash"]):
        raise HTTPException(401, "Incorrect email or password.")
    request.session["user_id"] = user["id"]
    return {"user":{"id":user["id"], "email":user["email"]}}
@app.get("/api/auth/me")
def me(user=Depends(current_user)): return {"user":user}
@app.post("/api/auth/logout")
def logout(request: Request, user=Depends(current_user)):
    request.session.clear(); return {"status":"logged_out"}
@app.post("/api/incidents/analyze")
def analyze(req: AnalyzeRequest, user=Depends(current_user)):
    result = run_workflow(req.logs, req.service, req.environment)
    return create(req.service, req.environment, req.logs, result)
@app.get("/api/incidents")
def history(user=Depends(current_user)): return all_items()
@app.get("/api/incidents/{ident}")
def detail(ident: str, user=Depends(current_user)):
    item = get(ident)
    if not item: raise HTTPException(404, "Incident not found")
    return item
@app.post("/api/incidents/{ident}/approval")
def approval(ident: str, req: ApprovalRequest, user=Depends(current_user)):
    item = decide(ident, req.decision, req.comment)
    if not item: raise HTTPException(404, "Incident not found")
    return item
@app.post("/api/knowledge/reindex")
def knowledge_reindex(user=Depends(current_user)): return reindex()
