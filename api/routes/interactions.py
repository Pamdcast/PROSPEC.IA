from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from database import get_db
from models import Interaction, Lead
from services.ai_service import AIService

router = APIRouter()
ai_service = AIService()

class InteractionCreate(BaseModel):
    lead_id: int
    type: str  # email, call, meeting, linkedin, etc.
    direction: str  # inbound, outbound
    subject: Optional[str] = None
    content: str
    outcome: Optional[str] = None  # positive, negative, neutral, no_response

class InteractionUpdate(BaseModel):
    type: Optional[str] = None
    direction: Optional[str] = None
    subject: Optional[str] = None
    content: Optional[str] = None
    outcome: Optional[str] = None
    sentiment: Optional[str] = None

class InteractionResponse(BaseModel):
    id: int
    lead_id: int
    lead_name: str
    type: str
    direction: str
    subject: Optional[str]
    content: str
    outcome: Optional[str]
    sentiment: Optional[str]
    ai_analysis: Optional[dict]
    created_at: str

    class Config:
        from_attributes = True

@router.get("/", response_model=List[InteractionResponse])
async def get_interactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    lead_id: Optional[int] = None,
    type: Optional[str] = None,
    direction: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Lista todas as interações com filtros opcionais"""
    query = db.query(Interaction)
    
    if lead_id:
        query = query.filter(Interaction.lead_id == lead_id)
    
    if type:
        query = query.filter(Interaction.type == type)
    
    if direction:
        query = query.filter(Interaction.direction == direction)
    
    interactions = query.order_by(Interaction.created_at.desc()).offset(skip).limit(limit).all()
    
    # Converter para response model
    interaction_responses = []
    for interaction in interactions:
        lead = db.query(Lead).filter(Lead.id == interaction.lead_id).first()
        lead_name = f"{lead.first_name} {lead.last_name}" if lead else "Lead não encontrado"
        
        interaction_data = InteractionResponse(
            id=interaction.id,
            lead_id=interaction.lead_id,
            lead_name=lead_name,
            type=interaction.type,
            direction=interaction.direction,
            subject=interaction.subject,
            content=interaction.content,
            outcome=interaction.outcome,
            sentiment=interaction.sentiment,
            ai_analysis=interaction.ai_analysis,
            created_at=interaction.created_at.isoformat()
        )
        interaction_responses.append(interaction_data)
    
    return interaction_responses

@router.get("/{interaction_id}", response_model=InteractionResponse)
async def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Obtém uma interação específica"""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    
    if not interaction:
        raise HTTPException(status_code=404, detail="Interação não encontrada")
    
    lead = db.query(Lead).filter(Lead.id == interaction.lead_id).first()
    lead_name = f"{lead.first_name} {lead.last_name}" if lead else "Lead não encontrado"
    
    return InteractionResponse(
        id=interaction.id,
        lead_id=interaction.lead_id,
        lead_name=lead_name,
        type=interaction.type,
        direction=interaction.direction,
        subject=interaction.subject,
        content=interaction.content,
        outcome=interaction.outcome,
        sentiment=interaction.sentiment,
        ai_analysis=interaction.ai_analysis,
        created_at=interaction.created_at.isoformat()
    )

@router.post("/", response_model=InteractionResponse)
async def create_interaction(interaction_data: InteractionCreate, db: Session = Depends(get_db)):
    """Cria uma nova interação"""
    # Verificar se o lead existe
    lead = db.query(Lead).filter(Lead.id == interaction_data.lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    
    # Criar interação
    interaction = Interaction(
        lead_id=interaction_data.lead_id,
        type=interaction_data.type,
        direction=interaction_data.direction,
        subject=interaction_data.subject,
        content=interaction_data.content,
        outcome=interaction_data.outcome
    )
    
    # Analisar sentimento usando IA
    if interaction_data.content:
        sentiment_analysis = await ai_service.analyze_interaction_sentiment(interaction_data.content)
        interaction.sentiment = sentiment_analysis.get('sentiment')
        interaction.ai_analysis = sentiment_analysis
    
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    
    # Atualizar last_contacted do lead
    lead.last_contacted = datetime.utcnow()
    db.commit()
    
    lead_name = f"{lead.first_name} {lead.last_name}"
    
    return InteractionResponse(
        id=interaction.id,
        lead_id=interaction.lead_id,
        lead_name=lead_name,
        type=interaction.type,
        direction=interaction.direction,
        subject=interaction.subject,
        content=interaction.content,
        outcome=interaction.outcome,
        sentiment=interaction.sentiment,
        ai_analysis=interaction.ai_analysis,
        created_at=interaction.created_at.isoformat()
    )

@router.put("/{interaction_id}", response_model=InteractionResponse)
async def update_interaction(interaction_id: int, interaction_data: InteractionUpdate, db: Session = Depends(get_db)):
    """Atualiza uma interação existente"""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    
    if not interaction:
        raise HTTPException(status_code=404, detail="Interação não encontrada")
    
    # Atualizar campos fornecidos
    update_data = interaction_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(interaction, field, value)
    
    # Re-analisar sentimento se o conteúdo foi alterado
    if 'content' in update_data and interaction.content:
        sentiment_analysis = await ai_service.analyze_interaction_sentiment(interaction.content)
        interaction.sentiment = sentiment_analysis.get('sentiment')
        interaction.ai_analysis = sentiment_analysis
    
    db.commit()
    db.refresh(interaction)
    
    lead = db.query(Lead).filter(Lead.id == interaction.lead_id).first()
    lead_name = f"{lead.first_name} {lead.last_name}" if lead else "Lead não encontrado"
    
    return InteractionResponse(
        id=interaction.id,
        lead_id=interaction.lead_id,
        lead_name=lead_name,
        type=interaction.type,
        direction=interaction.direction,
        subject=interaction.subject,
        content=interaction.content,
        outcome=interaction.outcome,
        sentiment=interaction.sentiment,
        ai_analysis=interaction.ai_analysis,
        created_at=interaction.created_at.isoformat()
    )

@router.delete("/{interaction_id}")
async def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Remove uma interação"""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    
    if not interaction:
        raise HTTPException(status_code=404, detail="Interação não encontrada")
    
    db.delete(interaction)
    db.commit()
    
    return {"message": "Interação removida com sucesso"}

@router.get("/{interaction_id}/analyze")
async def analyze_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Analisa uma interação usando IA"""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    
    if not interaction:
        raise HTTPException(status_code=404, detail="Interação não encontrada")
    
    # Analisar sentimento e interesse
    analysis = await ai_service.analyze_interaction_sentiment(interaction.content)
    
    # Atualizar análise na interação
    interaction.ai_analysis = analysis
    interaction.sentiment = analysis.get('sentiment')
    db.commit()
    
    return {
        "interaction_id": interaction_id,
        "analysis": analysis
    }

@router.get("/lead/{lead_id}/history")
async def get_lead_interaction_history(lead_id: int, db: Session = Depends(get_db)):
    """Retorna histórico de interações de um lead"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    
    interactions = db.query(Interaction).filter(Interaction.lead_id == lead_id).order_by(Interaction.created_at.desc()).all()
    
    history = []
    for interaction in interactions:
        history.append({
            "id": interaction.id,
            "type": interaction.type,
            "direction": interaction.direction,
            "subject": interaction.subject,
            "outcome": interaction.outcome,
            "sentiment": interaction.sentiment,
            "created_at": interaction.created_at.isoformat()
        })
    
    return {
        "lead_id": lead_id,
        "lead_name": f"{lead.first_name} {lead.last_name}",
        "total_interactions": len(interactions),
        "interactions": history
    }

@router.get("/stats/overview")
async def get_interactions_stats(db: Session = Depends(get_db)):
    """Retorna estatísticas gerais das interações"""
    total_interactions = db.query(Interaction).count()
    
    # Estatísticas por tipo
    type_stats = db.query(
        Interaction.type,
        db.func.count(Interaction.id).label('count')
    ).group_by(Interaction.type).all()
    
    # Estatísticas por direção
    direction_stats = db.query(
        Interaction.direction,
        db.func.count(Interaction.id).label('count')
    ).group_by(Interaction.direction).all()
    
    # Estatísticas por sentimento
    sentiment_stats = db.query(
        Interaction.sentiment,
        db.func.count(Interaction.id).label('count')
    ).group_by(Interaction.sentiment).all()
    
    # Interações recentes (últimos 30 dias)
    from datetime import datetime, timedelta
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_interactions = db.query(Interaction).filter(
        Interaction.created_at >= thirty_days_ago
    ).count()
    
    return {
        "total_interactions": total_interactions,
        "recent_interactions_30_days": recent_interactions,
        "type_distribution": [{"type": stat.type, "count": stat.count} for stat in type_stats],
        "direction_distribution": [{"direction": stat.direction, "count": stat.count} for stat in direction_stats],
        "sentiment_distribution": [{"sentiment": stat.sentiment, "count": stat.count} for stat in sentiment_stats]
    }