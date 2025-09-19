from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Company(Base):
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    domain = Column(String(255), unique=True, index=True)
    industry = Column(String(100))
    size = Column(String(50))  # small, medium, large, enterprise
    location = Column(String(255))
    description = Column(Text)
    website = Column(String(255))
    linkedin_url = Column(String(255))
    revenue = Column(String(50))
    employee_count = Column(Integer)
    founded_year = Column(Integer)
    technologies = Column(JSON)  # Lista de tecnologias usadas
    social_media = Column(JSON)  # Links para redes sociais
    contact_info = Column(JSON)  # Informações de contato
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relacionamentos
    leads = relationship("Lead", back_populates="company")

class Lead(Base):
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True)
    phone = Column(String(20))
    job_title = Column(String(100))
    department = Column(String(100))
    seniority_level = Column(String(50))  # junior, mid, senior, executive
    company_id = Column(Integer, ForeignKey("companies.id"))
    linkedin_url = Column(String(255))
    twitter_url = Column(String(255))
    source = Column(String(100))  # linkedin, website, referral, etc.
    status = Column(String(50), default="new")  # new, contacted, qualified, converted, lost
    score = Column(Float, default=0.0)  # Score de 0-100
    notes = Column(Text)
    tags = Column(JSON)  # Tags personalizadas
    last_contacted = Column(DateTime(timezone=True))
    next_follow_up = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relacionamentos
    company = relationship("Company", back_populates="leads")
    interactions = relationship("Interaction", back_populates="lead")

class Interaction(Base):
    __tablename__ = "interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    type = Column(String(50), nullable=False)  # email, call, meeting, linkedin, etc.
    direction = Column(String(20), nullable=False)  # inbound, outbound
    subject = Column(String(255))
    content = Column(Text)
    outcome = Column(String(50))  # positive, negative, neutral, no_response
    sentiment = Column(String(20))  # positive, negative, neutral
    ai_analysis = Column(JSON)  # Análise da IA sobre a interação
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relacionamentos
    lead = relationship("Lead", back_populates="interactions")

class ProspectingCampaign(Base):
    __tablename__ = "prospecting_campaigns"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    target_criteria = Column(JSON)  # Critérios de segmentação
    status = Column(String(50), default="draft")  # draft, active, paused, completed
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    total_leads = Column(Integer, default=0)
    contacted_leads = Column(Integer, default=0)
    qualified_leads = Column(Integer, default=0)
    conversion_rate = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())