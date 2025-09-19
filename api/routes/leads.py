from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from database import get_db
from models import Lead, Company
from services.scoring_service import ScoringService
from services.ai_service import AIService

router = APIRouter()
scoring_service = ScoringService()
ai_service = AIService()

class LeadCreate(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    job_title: Optional[str] = None
    department: Optional[str] = None
    seniority_level: Optional[str] = None
    company_id: Optional[int] = None
    company_name: Optional[str] = None
    linkedin_url: Optional[str] = None
    twitter_url: Optional[str] = None
    source: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None

class LeadUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    job_title: Optional[str] = None
    department: Optional[str] = None
    seniority_level: Optional[str] = None
    company_id: Optional[int] = None
    linkedin_url: Optional[str] = None
    twitter_url: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None

class LeadResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str
    phone: Optional[str]
    job_title: Optional[str]
    department: Optional[str]
    seniority_level: Optional[str]
    company_id: Optional[int]
    company_name: Optional[str]
    linkedin_url: Optional[str]
    twitter_url: Optional[str]
    source: Optional[str]
    status: str
    score: float
    notes: Optional[str]
    tags: Optional[List[str]]
    last_contacted: Optional[str]
    next_follow_up: Optional[str]
    created_at: str
    updated_at: Optional[str]

    class Config:
        from_attributes = True

@router.get("/", response_model=List[LeadResponse])
async def get_leads(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = None,
    company_id: Optional[int] = None,
    min_score: Optional[float] = Query(None, ge=0, le=100),
    db: Session = Depends(get_db)
):
    """Lista todos os leads com filtros opcionais"""
    query = db.query(Lead)
    
    if status:
        query = query.filter(Lead.status == status)
    
    if company_id:
        query = query.filter(Lead.company_id == company_id)
    
    if min_score is not None:
        query = query.filter(Lead.score >= min_score)
    
    leads = query.offset(skip).limit(limit).all()
    
    # Converter para response model
    lead_responses = []
    for lead in leads:
        lead_data = LeadResponse(
            id=lead.id,
            first_name=lead.first_name,
            last_name=lead.last_name,
            email=lead.email,
            phone=lead.phone,
            job_title=lead.job_title,
            department=lead.department,
            seniority_level=lead.seniority_level,
            company_id=lead.company_id,
            company_name=lead.company.name if lead.company else None,
            linkedin_url=lead.linkedin_url,
            twitter_url=lead.twitter_url,
            source=lead.source,
            status=lead.status,
            score=lead.score,
            notes=lead.notes,
            tags=lead.tags,
            last_contacted=lead.last_contacted.isoformat() if lead.last_contacted else None,
            next_follow_up=lead.next_follow_up.isoformat() if lead.next_follow_up else None,
            created_at=lead.created_at.isoformat(),
            updated_at=lead.updated_at.isoformat() if lead.updated_at else None
        )
        lead_responses.append(lead_data)
    
    return lead_responses

@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: int, db: Session = Depends(get_db)):
    """Obtém um lead específico"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    
    return LeadResponse(
        id=lead.id,
        first_name=lead.first_name,
        last_name=lead.last_name,
        email=lead.email,
        phone=lead.phone,
        job_title=lead.job_title,
        department=lead.department,
        seniority_level=lead.seniority_level,
        company_id=lead.company_id,
        company_name=lead.company.name if lead.company else None,
        linkedin_url=lead.linkedin_url,
        twitter_url=lead.twitter_url,
        source=lead.source,
        status=lead.status,
        score=lead.score,
        notes=lead.notes,
        tags=lead.tags,
        last_contacted=lead.last_contacted.isoformat() if lead.last_contacted else None,
        next_follow_up=lead.next_follow_up.isoformat() if lead.next_follow_up else None,
        created_at=lead.created_at.isoformat(),
        updated_at=lead.updated_at.isoformat() if lead.updated_at else None
    )

@router.post("/", response_model=LeadResponse)
async def create_lead(lead_data: LeadCreate, db: Session = Depends(get_db)):
    """Cria um novo lead"""
    # Verificar se email já existe
    existing_lead = db.query(Lead).filter(Lead.email == lead_data.email).first()
    if existing_lead:
        raise HTTPException(status_code=400, detail="Email já cadastrado")
    
    # Criar ou encontrar empresa
    company_id = lead_data.company_id
    if lead_data.company_name and not company_id:
        company = db.query(Company).filter(Company.name == lead_data.company_name).first()
        if not company:
            company = Company(name=lead_data.company_name)
            db.add(company)
            db.commit()
            db.refresh(company)
        company_id = company.id
    
    # Criar lead
    lead = Lead(
        first_name=lead_data.first_name,
        last_name=lead_data.last_name,
        email=lead_data.email,
        phone=lead_data.phone,
        job_title=lead_data.job_title,
        department=lead_data.department,
        seniority_level=lead_data.seniority_level,
        company_id=company_id,
        linkedin_url=lead_data.linkedin_url,
        twitter_url=lead_data.twitter_url,
        source=lead_data.source,
        notes=lead_data.notes,
        tags=lead_data.tags or []
    )
    
    # Calcular score
    lead_dict = {
        'first_name': lead.first_name,
        'last_name': lead.last_name,
        'job_title': lead.job_title,
        'company_name': lead_data.company_name,
        'industry': None,  # Seria obtido da empresa
        'company_size': None,  # Seria obtido da empresa
        'seniority_level': lead.seniority_level,
        'email': lead.email,
        'linkedin_url': lead.linkedin_url,
        'location': None  # Seria obtido da empresa
    }
    
    lead.score = scoring_service.calculate_lead_score(lead_dict)
    
    db.add(lead)
    db.commit()
    db.refresh(lead)
    
    return LeadResponse(
        id=lead.id,
        first_name=lead.first_name,
        last_name=lead.last_name,
        email=lead.email,
        phone=lead.phone,
        job_title=lead.job_title,
        department=lead.department,
        seniority_level=lead.seniority_level,
        company_id=lead.company_id,
        company_name=lead_data.company_name,
        linkedin_url=lead.linkedin_url,
        twitter_url=lead.twitter_url,
        source=lead.source,
        status=lead.status,
        score=lead.score,
        notes=lead.notes,
        tags=lead.tags,
        last_contacted=lead.last_contacted.isoformat() if lead.last_contacted else None,
        next_follow_up=lead.next_follow_up.isoformat() if lead.next_follow_up else None,
        created_at=lead.created_at.isoformat(),
        updated_at=lead.updated_at.isoformat() if lead.updated_at else None
    )

@router.put("/{lead_id}", response_model=LeadResponse)
async def update_lead(lead_id: int, lead_data: LeadUpdate, db: Session = Depends(get_db)):
    """Atualiza um lead existente"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    
    # Atualizar campos fornecidos
    update_data = lead_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(lead, field, value)
    
    # Recalcular score se dados relevantes foram alterados
    if any(field in update_data for field in ['job_title', 'seniority_level', 'company_id']):
        lead_dict = {
            'first_name': lead.first_name,
            'last_name': lead.last_name,
            'job_title': lead.job_title,
            'company_name': lead.company.name if lead.company else None,
            'industry': lead.company.industry if lead.company else None,
            'company_size': lead.company.size if lead.company else None,
            'seniority_level': lead.seniority_level,
            'email': lead.email,
            'linkedin_url': lead.linkedin_url,
            'location': lead.company.location if lead.company else None
        }
        lead.score = scoring_service.calculate_lead_score(lead_dict)
    
    db.commit()
    db.refresh(lead)
    
    return LeadResponse(
        id=lead.id,
        first_name=lead.first_name,
        last_name=lead.last_name,
        email=lead.email,
        phone=lead.phone,
        job_title=lead.job_title,
        department=lead.department,
        seniority_level=lead.seniority_level,
        company_id=lead.company_id,
        company_name=lead.company.name if lead.company else None,
        linkedin_url=lead.linkedin_url,
        twitter_url=lead.twitter_url,
        source=lead.source,
        status=lead.status,
        score=lead.score,
        notes=lead.notes,
        tags=lead.tags,
        last_contacted=lead.last_contacted.isoformat() if lead.last_contacted else None,
        next_follow_up=lead.next_follow_up.isoformat() if lead.next_follow_up else None,
        created_at=lead.created_at.isoformat(),
        updated_at=lead.updated_at.isoformat() if lead.updated_at else None
    )

@router.delete("/{lead_id}")
async def delete_lead(lead_id: int, db: Session = Depends(get_db)):
    """Remove um lead"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    
    db.delete(lead)
    db.commit()
    
    return {"message": "Lead removido com sucesso"}

@router.get("/{lead_id}/analyze")
async def analyze_lead(lead_id: int, db: Session = Depends(get_db)):
    """Analisa um lead usando IA"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    
    lead_data = {
        'first_name': lead.first_name,
        'last_name': lead.last_name,
        'job_title': lead.job_title,
        'company_name': lead.company.name if lead.company else None,
        'industry': lead.company.industry if lead.company else None,
        'company_size': lead.company.size if lead.company else None,
        'seniority_level': lead.seniority_level,
        'location': lead.company.location if lead.company else None
    }
    
    analysis = await ai_service.analyze_lead(lead_data)
    
    return {
        "lead_id": lead_id,
        "analysis": analysis,
        "current_score": lead.score
    }

@router.get("/{lead_id}/personalized-message")
async def get_personalized_message(lead_id: int, message_type: str = "email", db: Session = Depends(get_db)):
    """Gera mensagem personalizada para um lead"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    
    lead_data = {
        'first_name': lead.first_name,
        'last_name': lead.last_name,
        'job_title': lead.job_title,
        'company_name': lead.company.name if lead.company else None,
        'industry': lead.company.industry if lead.company else None
    }
    
    message = await ai_service.generate_personalized_message(lead_data, message_type)
    
    return {
        "lead_id": lead_id,
        "message_type": message_type,
        "message": message
    }