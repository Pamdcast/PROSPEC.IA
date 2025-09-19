#!/usr/bin/env python3
"""
Script de demonstração da IA de Prospecção
"""
import requests
import json
import time
from typing import Dict, List

# Configuração
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api"

class ProspectingAIDemo:
    def __init__(self, base_url: str = API_BASE):
        self.base_url = base_url
        self.session = requests.Session()
    
    def search_leads(self, criteria: Dict) -> Dict:
        """Busca leads baseado em critérios"""
        print(f"🔍 Buscando leads com critérios: {criteria}")
        
        response = self.session.post(f"{self.base_url}/prospecting/search", json=criteria)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Encontrados {data['new_leads']} novos leads")
            return data
        else:
            print(f"❌ Erro na busca: {response.text}")
            return {}
    
    def get_lead_analysis(self, lead_id: int) -> Dict:
        """Obtém análise de um lead"""
        print(f"🤖 Analisando lead {lead_id} com IA...")
        
        response = self.session.get(f"{self.base_url}/leads/{lead_id}/analyze")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Análise concluída - Score: {data['current_score']}")
            return data
        else:
            print(f"❌ Erro na análise: {response.text}")
            return {}
    
    def generate_personalized_message(self, lead_id: int, message_type: str = "email") -> str:
        """Gera mensagem personalizada"""
        print(f"✉️ Gerando {message_type} personalizado para lead {lead_id}...")
        
        response = self.session.get(f"{self.base_url}/leads/{lead_id}/personalized-message?message_type={message_type}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Mensagem gerada com sucesso")
            return data['message']
        else:
            print(f"❌ Erro ao gerar mensagem: {response.text}")
            return ""
    
    def get_dashboard_stats(self) -> Dict:
        """Obtém estatísticas do dashboard"""
        print("📊 Obtendo estatísticas do dashboard...")
        
        response = self.session.get(f"{self.base_url}/prospecting/stats/dashboard")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Estatísticas obtidas - {data['total_leads']} leads, {data['total_companies']} empresas")
            return data
        else:
            print(f"❌ Erro ao obter estatísticas: {response.text}")
            return {}
    
    def create_campaign(self, campaign_data: Dict) -> Dict:
        """Cria uma nova campanha"""
        print(f"📢 Criando campanha: {campaign_data['name']}")
        
        response = self.session.post(f"{self.base_url}/prospecting/campaigns/", json=campaign_data)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Campanha criada com ID: {data['id']}")
            return data
        else:
            print(f"❌ Erro ao criar campanha: {response.text}")
            return {}
    
    def list_leads(self, limit: int = 10) -> List[Dict]:
        """Lista leads"""
        print(f"📋 Listando {limit} leads...")
        
        response = self.session.get(f"{self.base_url}/leads/?limit={limit}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ {len(data)} leads encontrados")
            return data
        else:
            print(f"❌ Erro ao listar leads: {response.text}")
            return []

def main():
    """Função principal de demonstração"""
    print("🚀 Iniciando demonstração da IA de Prospecção")
    print("=" * 50)
    
    # Inicializar cliente
    demo = ProspectingAIDemo()
    
    # 1. Verificar estatísticas iniciais
    print("\n1️⃣ Verificando estatísticas iniciais...")
    stats = demo.get_dashboard_stats()
    if stats:
        print(f"   - Total de leads: {stats['total_leads']}")
        print(f"   - Total de empresas: {stats['total_companies']}")
        print(f"   - Score médio: {stats['average_score']}")
    
    # 2. Listar leads existentes
    print("\n2️⃣ Listando leads existentes...")
    leads = demo.list_leads(5)
    if leads:
        for lead in leads:
            print(f"   - {lead['first_name']} {lead['last_name']} ({lead['company_name']}) - Score: {lead['score']}")
    
    # 3. Analisar um lead com IA
    if leads:
        print("\n3️⃣ Analisando lead com IA...")
        lead_id = leads[0]['id']
        analysis = demo.get_lead_analysis(lead_id)
        if analysis:
            print(f"   - Análise: {analysis['analysis'][:100]}...")
    
    # 4. Gerar mensagem personalizada
    if leads:
        print("\n4️⃣ Gerando mensagem personalizada...")
        lead_id = leads[0]['id']
        message = demo.generate_personalized_message(lead_id, "email")
        if message:
            print(f"   - Mensagem: {message[:200]}...")
    
    # 5. Buscar novos leads
    print("\n5️⃣ Buscando novos leads...")
    search_criteria = {
        "company_name": "Empresa Exemplo",
        "industry": "technology",
        "job_titles": ["CEO", "CTO"],
        "max_results": 10
    }
    search_results = demo.search_leads(search_criteria)
    
    # 6. Criar campanha de prospecção
    print("\n6️⃣ Criando campanha de prospecção...")
    campaign_data = {
        "name": "Campanha Demo Q1 2024",
        "description": "Demonstração do sistema de prospecção",
        "target_criteria": {
            "industries": ["technology", "finance"],
            "job_titles": ["CEO", "CTO", "Diretor"],
            "locations": ["São Paulo", "Rio de Janeiro"],
            "company_sizes": ["medium", "large"]
        }
    }
    campaign = demo.create_campaign(campaign_data)
    
    # 7. Verificar estatísticas finais
    print("\n7️⃣ Verificando estatísticas finais...")
    final_stats = demo.get_dashboard_stats()
    if final_stats:
        print(f"   - Total de leads: {final_stats['total_leads']}")
        print(f"   - Total de empresas: {final_stats['total_companies']}")
        print(f"   - Score médio: {final_stats['average_score']}")
    
    print("\n🎉 Demonstração concluída!")
    print("   Acesse o dashboard em: http://localhost:8000")

if __name__ == "__main__":
    main()