from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from sqlalchemy.orm import Session
import uvicorn
import os
from dotenv import load_dotenv

from database import get_db, init_db
from models import Lead, Company, Interaction
from services.prospecting_service import ProspectingService
from services.ai_service import AIService
from services.scoring_service import ScoringService
from api.routes import leads, companies, interactions, prospecting

# Carregar variáveis de ambiente
load_dotenv()

app = FastAPI(
    title="IA de Prospecção",
    description="Sistema inteligente para prospecção de leads e automação de vendas",
    version="1.0.0"
)

# Configurar templates e arquivos estáticos
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Incluir rotas da API
app.include_router(leads.router, prefix="/api/leads", tags=["leads"])
app.include_router(companies.router, prefix="/api/companies", tags=["companies"])
app.include_router(interactions.router, prefix="/api/interactions", tags=["interactions"])
app.include_router(prospecting.router, prefix="/api/prospecting", tags=["prospecting"])

# Inicializar serviços
prospecting_service = ProspectingService()
ai_service = AIService()
scoring_service = ScoringService()

@app.on_event("startup")
async def startup_event():
    """Inicializar banco de dados na startup"""
    init_db()

@app.get("/")
async def dashboard(request: Request):
    """Dashboard principal"""
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/health")
async def health_check():
    """Verificação de saúde da API"""
    return {"status": "healthy", "service": "prospecting-ai"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )