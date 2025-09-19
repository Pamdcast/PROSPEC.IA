from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from database import get_db
from models import Company, Lead

router = APIRouter()

class CompanyCreate(BaseModel):
    name: str
    domain: Optional[str] = None
    industry: Optional[str] = None
    size: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    linkedin_url: Optional[str] = None
    revenue: Optional[str] = None
    employee_count: Optional[int] = None
    founded_year: Optional[int] = None
    technologies: Optional[List[str]] = None
    social_media: Optional[dict] = None
    contact_info: Optional[dict] = None

class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    domain: Optional[str] = None
    industry: Optional[str] = None
    size: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    linkedin_url: Optional[str] = None
    revenue: Optional[str] = None
    employee_count: Optional[int] = None
    founded_year: Optional[int] = None
    technologies: Optional[List[str]] = None
    social_media: Optional[dict] = None
    contact_info: Optional[dict] = None

class CompanyResponse(BaseModel):
    id: int
    name: str
    domain: Optional[str]
    industry: Optional[str]
    size: Optional[str]
    location: Optional[str]
    description: Optional[str]
    website: Optional[str]
    linkedin_url: Optional[str]
    revenue: Optional[str]
    employee_count: Optional[int]
    founded_year: Optional[int]
    technologies: Optional[List[str]]
    social_media: Optional[dict]
    contact_info: Optional[dict]
    leads_count: int
    created_at: str
    updated_at: Optional[str]

    class Config:
        from_attributes = True

@router.get("/", response_model=List[CompanyResponse])
async def get_companies(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    industry: Optional[str] = None,
    size: Optional[str] = None,
    location: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Lista todas as empresas com filtros opcionais"""
    query = db.query(Company)
    
    if industry:
        query = query.filter(Company.industry == industry)
    
    if size:
        query = query.filter(Company.size == size)
    
    if location:
        query = query.filter(Company.location.ilike(f"%{location}%"))
    
    companies = query.offset(skip).limit(limit).all()
    
    # Converter para response model
    company_responses = []
    for company in companies:
        leads_count = db.query(Lead).filter(Lead.company_id == company.id).count()
        
        company_data = CompanyResponse(
            id=company.id,
            name=company.name,
            domain=company.domain,
            industry=company.industry,
            size=company.size,
            location=company.location,
            description=company.description,
            website=company.website,
            linkedin_url=company.linkedin_url,
            revenue=company.revenue,
            employee_count=company.employee_count,
            founded_year=company.founded_year,
            technologies=company.technologies,
            social_media=company.social_media,
            contact_info=company.contact_info,
            leads_count=leads_count,
            created_at=company.created_at.isoformat(),
            updated_at=company.updated_at.isoformat() if company.updated_at else None
        )
        company_responses.append(company_data)
    
    return company_responses

@router.get("/{company_id}", response_model=CompanyResponse)
async def get_company(company_id: int, db: Session = Depends(get_db)):
    """Obtém uma empresa específica"""
    company = db.query(Company).filter(Company.id == company_id).first()
    
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    leads_count = db.query(Lead).filter(Lead.company_id == company.id).count()
    
    return CompanyResponse(
        id=company.id,
        name=company.name,
        domain=company.domain,
        industry=company.industry,
        size=company.size,
        location=company.location,
        description=company.description,
        website=company.website,
        linkedin_url=company.linkedin_url,
        revenue=company.revenue,
        employee_count=company.employee_count,
        founded_year=company.founded_year,
        technologies=company.technologies,
        social_media=company.social_media,
        contact_info=company.contact_info,
        leads_count=leads_count,
        created_at=company.created_at.isoformat(),
        updated_at=company.updated_at.isoformat() if company.updated_at else None
    )

@router.post("/", response_model=CompanyResponse)
async def create_company(company_data: CompanyCreate, db: Session = Depends(get_db)):
    """Cria uma nova empresa"""
    # Verificar se empresa já existe
    existing_company = db.query(Company).filter(Company.name == company_data.name).first()
    if existing_company:
        raise HTTPException(status_code=400, detail="Empresa já cadastrada")
    
    # Criar empresa
    company = Company(
        name=company_data.name,
        domain=company_data.domain,
        industry=company_data.industry,
        size=company_data.size,
        location=company_data.location,
        description=company_data.description,
        website=company_data.website,
        linkedin_url=company_data.linkedin_url,
        revenue=company_data.revenue,
        employee_count=company_data.employee_count,
        founded_year=company_data.founded_year,
        technologies=company_data.technologies or [],
        social_media=company_data.social_media or {},
        contact_info=company_data.contact_info or {}
    )
    
    db.add(company)
    db.commit()
    db.refresh(company)
    
    return CompanyResponse(
        id=company.id,
        name=company.name,
        domain=company.domain,
        industry=company.industry,
        size=company.size,
        location=company.location,
        description=company.description,
        website=company.website,
        linkedin_url=company.linkedin_url,
        revenue=company.revenue,
        employee_count=company.employee_count,
        founded_year=company.founded_year,
        technologies=company.technologies,
        social_media=company.social_media,
        contact_info=company.contact_info,
        leads_count=0,
        created_at=company.created_at.isoformat(),
        updated_at=company.updated_at.isoformat() if company.updated_at else None
    )

@router.put("/{company_id}", response_model=CompanyResponse)
async def update_company(company_id: int, company_data: CompanyUpdate, db: Session = Depends(get_db)):
    """Atualiza uma empresa existente"""
    company = db.query(Company).filter(Company.id == company_id).first()
    
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    # Atualizar campos fornecidos
    update_data = company_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(company, field, value)
    
    db.commit()
    db.refresh(company)
    
    leads_count = db.query(Lead).filter(Lead.company_id == company.id).count()
    
    return CompanyResponse(
        id=company.id,
        name=company.name,
        domain=company.domain,
        industry=company.industry,
        size=company.size,
        location=company.location,
        description=company.description,
        website=company.website,
        linkedin_url=company.linkedin_url,
        revenue=company.revenue,
        employee_count=company.employee_count,
        founded_year=company.founded_year,
        technologies=company.technologies,
        social_media=company.social_media,
        contact_info=company.contact_info,
        leads_count=leads_count,
        created_at=company.created_at.isoformat(),
        updated_at=company.updated_at.isoformat() if company.updated_at else None
    )

@router.delete("/{company_id}")
async def delete_company(company_id: int, db: Session = Depends(get_db)):
    """Remove uma empresa"""
    company = db.query(Company).filter(Company.id == company_id).first()
    
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    # Verificar se há leads associados
    leads_count = db.query(Lead).filter(Lead.company_id == company_id).count()
    if leads_count > 0:
        raise HTTPException(
            status_code=400, 
            detail=f"Não é possível remover empresa com {leads_count} leads associados"
        )
    
    db.delete(company)
    db.commit()
    
    return {"message": "Empresa removida com sucesso"}

@router.get("/{company_id}/leads", response_model=List[dict])
async def get_company_leads(company_id: int, db: Session = Depends(get_db)):
    """Lista todos os leads de uma empresa"""
    company = db.query(Company).filter(Company.id == company_id).first()
    
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    leads = db.query(Lead).filter(Lead.company_id == company_id).all()
    
    leads_data = []
    for lead in leads:
        leads_data.append({
            "id": lead.id,
            "name": f"{lead.first_name} {lead.last_name}",
            "email": lead.email,
            "job_title": lead.job_title,
            "status": lead.status,
            "score": lead.score,
            "created_at": lead.created_at.isoformat()
        })
    
    return leads_data

@router.get("/stats/overview")
async def get_companies_stats(db: Session = Depends(get_db)):
    """Retorna estatísticas gerais das empresas"""
    total_companies = db.query(Company).count()
    
    # Estatísticas por setor
    industry_stats = db.query(
        Company.industry, 
        db.func.count(Company.id).label('count')
    ).group_by(Company.industry).all()
    
    # Estatísticas por tamanho
    size_stats = db.query(
        Company.size,
        db.func.count(Company.id).label('count')
    ).group_by(Company.size).all()
    
    # Empresas com mais leads
    top_companies = db.query(
        Company.name,
        db.func.count(Lead.id).label('leads_count')
    ).join(Lead, Company.id == Lead.company_id).group_by(Company.id, Company.name).order_by(
        db.func.count(Lead.id).desc()
    ).limit(10).all()
    
    return {
        "total_companies": total_companies,
        "industry_distribution": [{"industry": stat.industry, "count": stat.count} for stat in industry_stats],
        "size_distribution": [{"size": stat.size, "count": stat.count} for stat in size_stats],
        "top_companies_by_leads": [{"name": company.name, "leads_count": company.leads_count} for company in top_companies]
    }