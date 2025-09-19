from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict, Optional
from pydantic import BaseModel
from database import get_db
from models import Lead, Company, ProspectingCampaign
from services.prospecting_service import ProspectingService
from services.ai_service import AIService
from services.scoring_service import ScoringService
import asyncio

router = APIRouter()
prospecting_service = ProspectingService()
ai_service = AIService()
scoring_service = ScoringService()

class ProspectingSearchRequest(BaseModel):
    company_name: Optional[str] = None
    industry: Optional[str] = None
    job_titles: Optional[List[str]] = None
    locations: Optional[List[str]] = None
    company_sizes: Optional[List[str]] = None
    max_results: int = 50

class ProspectingCampaignCreate(BaseModel):
    name: str
    description: Optional[str] = None
    target_criteria: Dict
    start_date: Optional[str] = None
    end_date: Optional[str] = None

class ProspectingCampaignResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    target_criteria: Dict
    status: str
    start_date: Optional[str]
    end_date: Optional[str]
    total_leads: int
    contacted_leads: int
    qualified_leads: int
    conversion_rate: float
    created_at: str
    updated_at: Optional[str]

    class Config:
        from_attributes = True

@router.post("/search")
async def search_leads(
    search_request: ProspectingSearchRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Busca leads baseado em critérios específicos"""
    try:
        leads_found = []
        
        # Buscar por empresa específica
        if search_request.company_name:
            company_leads = prospecting_service.find_leads_by_company(
                search_request.company_name,
                search_request.industry
            )
            leads_found.extend(company_leads)
        
        # Buscar por critérios gerais
        if search_request.job_titles or search_request.industry or search_request.locations:
            criteria = {
                'job_titles': search_request.job_titles or [],
                'industries': [search_request.industry] if search_request.industry else [],
                'locations': search_request.locations or [],
                'company_sizes': search_request.company_sizes or []
            }
            
            criteria_leads = prospecting_service.find_leads_by_criteria(criteria)
            leads_found.extend(criteria_leads)
        
        # Limitar resultados
        leads_found = leads_found[:search_request.max_results]
        
        # Enriquecer dados dos leads
        enriched_leads = []
        for lead_data in leads_found:
            enriched_lead = prospecting_service.enrich_lead_data(lead_data)
            
            # Calcular score
            score = scoring_service.calculate_lead_score(enriched_lead)
            enriched_lead['score'] = score
            
            # Verificar se lead já existe
            existing_lead = db.query(Lead).filter(Lead.email == enriched_lead.get('email')).first()
            if not existing_lead:
                enriched_leads.append(enriched_lead)
        
        return {
            "total_found": len(leads_found),
            "new_leads": len(enriched_leads),
            "leads": enriched_leads[:20],  # Retornar apenas os primeiros 20
            "message": f"Encontrados {len(enriched_leads)} novos leads"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na busca: {str(e)}")

@router.post("/leads/bulk-import")
async def bulk_import_leads(
    leads_data: List[Dict],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Importa múltiplos leads em lote"""
    try:
        imported_count = 0
        errors = []
        
        for i, lead_data in enumerate(leads_data):
            try:
                # Verificar se lead já existe
                existing_lead = db.query(Lead).filter(Lead.email == lead_data.get('email')).first()
                if existing_lead:
                    continue
                
                # Criar ou encontrar empresa
                company_id = None
                if lead_data.get('company_name'):
                    company = db.query(Company).filter(Company.name == lead_data['company_name']).first()
                    if not company:
                        company = Company(name=lead_data['company_name'])
                        db.add(company)
                        db.commit()
                        db.refresh(company)
                    company_id = company.id
                
                # Calcular score
                score = scoring_service.calculate_lead_score(lead_data)
                
                # Criar lead
                lead = Lead(
                    first_name=lead_data.get('first_name', ''),
                    last_name=lead_data.get('last_name', ''),
                    email=lead_data.get('email', ''),
                    phone=lead_data.get('phone'),
                    job_title=lead_data.get('job_title'),
                    department=lead_data.get('department'),
                    seniority_level=lead_data.get('seniority_level'),
                    company_id=company_id,
                    linkedin_url=lead_data.get('linkedin_url'),
                    twitter_url=lead_data.get('twitter_url'),
                    source=lead_data.get('source', 'import'),
                    score=score,
                    notes=lead_data.get('notes'),
                    tags=lead_data.get('tags', [])
                )
                
                db.add(lead)
                imported_count += 1
                
            except Exception as e:
                errors.append(f"Linha {i+1}: {str(e)}")
        
        db.commit()
        
        return {
            "imported_count": imported_count,
            "total_processed": len(leads_data),
            "errors": errors[:10]  # Retornar apenas os primeiros 10 erros
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na importação: {str(e)}")

@router.post("/leads/{lead_id}/enrich")
async def enrich_lead(lead_id: int, db: Session = Depends(get_db)):
    """Enriquece dados de um lead específico"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    
    try:
        # Preparar dados do lead
        lead_data = {
            'first_name': lead.first_name,
            'last_name': lead.last_name,
            'email': lead.email,
            'job_title': lead.job_title,
            'company_name': lead.company.name if lead.company else None,
            'linkedin_url': lead.linkedin_url,
            'twitter_url': lead.twitter_url
        }
        
        # Enriquecer dados
        enriched_data = prospecting_service.enrich_lead_data(lead_data)
        
        # Atualizar lead com dados enriquecidos
        for key, value in enriched_data.items():
            if hasattr(lead, key) and value is not None:
                setattr(lead, key, value)
        
        # Recalcular score
        lead.score = scoring_service.calculate_lead_score(enriched_data)
        
        db.commit()
        db.refresh(lead)
        
        return {
            "lead_id": lead_id,
            "enriched_data": enriched_data,
            "new_score": lead.score
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao enriquecer lead: {str(e)}")

@router.get("/campaigns", response_model=List[ProspectingCampaignResponse])
async def get_campaigns(db: Session = Depends(get_db)):
    """Lista todas as campanhas de prospecção"""
    campaigns = db.query(ProspectingCampaign).all()
    
    campaign_responses = []
    for campaign in campaigns:
        campaign_data = ProspectingCampaignResponse(
            id=campaign.id,
            name=campaign.name,
            description=campaign.description,
            target_criteria=campaign.target_criteria,
            status=campaign.status,
            start_date=campaign.start_date.isoformat() if campaign.start_date else None,
            end_date=campaign.end_date.isoformat() if campaign.end_date else None,
            total_leads=campaign.total_leads,
            contacted_leads=campaign.contacted_leads,
            qualified_leads=campaign.qualified_leads,
            conversion_rate=campaign.conversion_rate,
            created_at=campaign.created_at.isoformat(),
            updated_at=campaign.updated_at.isoformat() if campaign.updated_at else None
        )
        campaign_responses.append(campaign_data)
    
    return campaign_responses

@router.post("/campaigns", response_model=ProspectingCampaignResponse)
async def create_campaign(
    campaign_data: ProspectingCampaignCreate,
    db: Session = Depends(get_db)
):
    """Cria uma nova campanha de prospecção"""
    from datetime import datetime
    
    campaign = ProspectingCampaign(
        name=campaign_data.name,
        description=campaign_data.description,
        target_criteria=campaign_data.target_criteria,
        start_date=datetime.fromisoformat(campaign_data.start_date) if campaign_data.start_date else None,
        end_date=datetime.fromisoformat(campaign_data.end_date) if campaign_data.end_date else None
    )
    
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    return ProspectingCampaignResponse(
        id=campaign.id,
        name=campaign.name,
        description=campaign.description,
        target_criteria=campaign.target_criteria,
        status=campaign.status,
        start_date=campaign.start_date.isoformat() if campaign.start_date else None,
        end_date=campaign.end_date.isoformat() if campaign.end_date else None,
        total_leads=campaign.total_leads,
        contacted_leads=campaign.contacted_leads,
        qualified_leads=campaign.qualified_leads,
        conversion_rate=campaign.conversion_rate,
        created_at=campaign.created_at.isoformat(),
        updated_at=campaign.updated_at.isoformat() if campaign.updated_at else None
    )

@router.post("/campaigns/{campaign_id}/execute")
async def execute_campaign(
    campaign_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Executa uma campanha de prospecção"""
    campaign = db.query(ProspectingCampaign).filter(ProspectingCampaign.id == campaign_id).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campanha não encontrada")
    
    if campaign.status != "draft":
        raise HTTPException(status_code=400, detail="Campanha já foi executada")
    
    # Marcar campanha como ativa
    campaign.status = "active"
    db.commit()
    
    # Executar busca em background
    background_tasks.add_task(execute_campaign_search, campaign_id, campaign.target_criteria)
    
    return {"message": "Campanha iniciada", "campaign_id": campaign_id}

async def execute_campaign_search(campaign_id: int, target_criteria: Dict):
    """Executa a busca de leads para uma campanha (função de background)"""
    # Esta função seria executada em background
    # Implementaria a lógica de busca e importação de leads
    pass

@router.get("/stats/dashboard")
async def get_prospecting_dashboard(db: Session = Depends(get_db)):
    """Retorna estatísticas para o dashboard de prospecção"""
    from datetime import datetime, timedelta
    
    # Estatísticas gerais
    total_leads = db.query(Lead).count()
    total_companies = db.query(Company).count()
    total_campaigns = db.query(ProspectingCampaign).count()
    
    # Leads por status
    status_stats = db.query(
        Lead.status,
        db.func.count(Lead.id).label('count')
    ).group_by(Lead.status).all()
    
    # Leads por fonte
    source_stats = db.query(
        Lead.source,
        db.func.count(Lead.id).label('count')
    ).group_by(Lead.source).all()
    
    # Leads recentes (últimos 30 dias)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_leads = db.query(Lead).filter(Lead.created_at >= thirty_days_ago).count()
    
    # Score médio
    avg_score = db.query(db.func.avg(Lead.score)).scalar() or 0
    
    # Top leads por score
    top_leads = db.query(Lead).order_by(Lead.score.desc()).limit(10).all()
    top_leads_data = []
    for lead in top_leads:
        top_leads_data.append({
            "id": lead.id,
            "name": f"{lead.first_name} {lead.last_name}",
            "company": lead.company.name if lead.company else "N/A",
            "score": lead.score,
            "status": lead.status
        })
    
    return {
        "total_leads": total_leads,
        "total_companies": total_companies,
        "total_campaigns": total_campaigns,
        "recent_leads_30_days": recent_leads,
        "average_score": round(avg_score, 2),
        "status_distribution": [{"status": stat.status, "count": stat.count} for stat in status_stats],
        "source_distribution": [{"source": stat.source, "count": stat.count} for stat in source_stats],
        "top_leads": top_leads_data
    }