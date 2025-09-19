#!/usr/bin/env python3
"""
Script para inicializar o banco de dados
"""
import os
import sys
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import init_db, engine
from models import Base
from sqlalchemy import text

def create_initial_data():
    """Cria dados iniciais para demonstração"""
    from sqlalchemy.orm import sessionmaker
    from models import Company, Lead
    
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Verificar se já existem dados
        if session.query(Company).count() > 0:
            print("Dados iniciais já existem.")
            return
        
        # Criar empresas de exemplo
        companies = [
            Company(
                name="TechCorp Solutions",
                domain="techcorp.com",
                industry="Technology",
                size="Medium",
                location="São Paulo, SP",
                description="Empresa de tecnologia focada em soluções inovadoras",
                website="https://www.techcorp.com",
                employee_count=150,
                founded_year=2015,
                technologies=["Python", "React", "AWS", "Docker"]
            ),
            Company(
                name="FinTech Innovations",
                domain="fintech-innovations.com",
                industry="Finance",
                size="Large",
                location="Rio de Janeiro, RJ",
                description="Soluções financeiras inovadoras",
                website="https://www.fintech-innovations.com",
                employee_count=300,
                founded_year=2018,
                technologies=["Java", "Spring", "Kubernetes", "PostgreSQL"]
            ),
            Company(
                name="HealthTech Brasil",
                domain="healthtech.com.br",
                industry="Healthcare",
                size="Small",
                location="Belo Horizonte, MG",
                description="Tecnologia para área da saúde",
                website="https://www.healthtech.com.br",
                employee_count=50,
                founded_year=2020,
                technologies=["Node.js", "MongoDB", "React Native"]
            )
        ]
        
        for company in companies:
            session.add(company)
        
        session.commit()
        
        # Criar leads de exemplo
        leads = [
            Lead(
                first_name="João",
                last_name="Silva",
                email="joao.silva@techcorp.com",
                phone="+55 11 99999-0001",
                job_title="CEO",
                seniority_level="executive",
                company_id=1,
                linkedin_url="https://linkedin.com/in/joao-silva-techcorp",
                source="linkedin",
                score=95.0,
                status="new",
                notes="Interessado em soluções de IA"
            ),
            Lead(
                first_name="Maria",
                last_name="Santos",
                email="maria.santos@fintech-innovations.com",
                phone="+55 21 99999-0002",
                job_title="CTO",
                seniority_level="executive",
                company_id=2,
                linkedin_url="https://linkedin.com/in/maria-santos-fintech",
                source="website",
                score=88.0,
                status="contacted",
                notes="Já teve contato inicial"
            ),
            Lead(
                first_name="Carlos",
                last_name="Oliveira",
                email="carlos.oliveira@healthtech.com.br",
                phone="+55 31 99999-0003",
                job_title="Diretor de Tecnologia",
                seniority_level="senior",
                company_id=3,
                linkedin_url="https://linkedin.com/in/carlos-oliveira-healthtech",
                source="referral",
                score=75.0,
                status="qualified",
                notes="Qualificado para próxima etapa"
            ),
            Lead(
                first_name="Ana",
                last_name="Costa",
                email="ana.costa@techcorp.com",
                phone="+55 11 99999-0004",
                job_title="Gerente de Vendas",
                seniority_level="mid",
                company_id=1,
                linkedin_url="https://linkedin.com/in/ana-costa-techcorp",
                source="linkedin",
                score=65.0,
                status="new",
                notes="Potencial cliente interno"
            ),
            Lead(
                first_name="Pedro",
                last_name="Ferreira",
                email="pedro.ferreira@fintech-innovations.com",
                phone="+55 21 99999-0005",
                job_title="Analista de Negócios",
                seniority_level="junior",
                company_id=2,
                linkedin_url="https://linkedin.com/in/pedro-ferreira-fintech",
                source="website",
                score=45.0,
                status="new",
                notes="Lead inicial, precisa de mais qualificação"
            )
        ]
        
        for lead in leads:
            session.add(lead)
        
        session.commit()
        
        print("✅ Dados iniciais criados com sucesso!")
        print(f"   - {len(companies)} empresas")
        print(f"   - {len(leads)} leads")
        
    except Exception as e:
        print(f"❌ Erro ao criar dados iniciais: {e}")
        session.rollback()
    finally:
        session.close()

def main():
    """Função principal"""
    print("🚀 Inicializando banco de dados...")
    
    try:
        # Criar todas as tabelas
        init_db()
        print("✅ Tabelas criadas com sucesso!")
        
        # Criar dados iniciais
        create_initial_data()
        
        print("\n🎉 Banco de dados inicializado com sucesso!")
        print("   Acesse: http://localhost:8000")
        
    except Exception as e:
        print(f"❌ Erro na inicialização: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()