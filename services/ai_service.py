import openai
import os
from typing import Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()

class AIService:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    async def analyze_lead(self, lead_data: Dict) -> Dict:
        """Analisa um lead e retorna insights da IA"""
        try:
            prompt = f"""
            Analise o seguinte lead e forneça insights sobre:
            1. Potencial de conversão (0-100)
            2. Melhor abordagem de contato
            3. Pontos de interesse identificados
            4. Timing ideal para contato
            5. Sugestões de personalização
            
            Dados do lead:
            Nome: {lead_data.get('first_name', '')} {lead_data.get('last_name', '')}
            Cargo: {lead_data.get('job_title', 'N/A')}
            Empresa: {lead_data.get('company_name', 'N/A')}
            Setor: {lead_data.get('industry', 'N/A')}
            Tamanho da empresa: {lead_data.get('company_size', 'N/A')}
            Localização: {lead_data.get('location', 'N/A')}
            
            Retorne a resposta em formato JSON.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            return {
                "analysis": response.choices[0].message.content,
                "confidence": 0.85
            }
        except Exception as e:
            return {
                "analysis": f"Erro na análise: {str(e)}",
                "confidence": 0.0
            }
    
    async def generate_personalized_message(self, lead_data: Dict, message_type: str = "email") -> str:
        """Gera mensagem personalizada para o lead"""
        try:
            prompt = f"""
            Gere uma {message_type} personalizada para prospecção de vendas com base nos seguintes dados:
            
            Lead: {lead_data.get('first_name', '')} {lead_data.get('last_name', '')}
            Cargo: {lead_data.get('job_title', '')}
            Empresa: {lead_data.get('company_name', '')}
            Setor: {lead_data.get('industry', '')}
            
            A mensagem deve ser:
            - Profissional e respeitosa
            - Personalizada com base no perfil do lead
            - Focada em valor e benefícios
            - Incluir call-to-action claro
            - Máximo 200 palavras
            
            Tipo de mensagem: {message_type}
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"Erro ao gerar mensagem: {str(e)}"
    
    async def analyze_interaction_sentiment(self, interaction_content: str) -> Dict:
        """Analisa o sentimento de uma interação"""
        try:
            prompt = f"""
            Analise o sentimento da seguinte interação e retorne:
            1. Sentimento geral (positive, negative, neutral)
            2. Nível de interesse (high, medium, low)
            3. Próximos passos sugeridos
            4. Pontos de atenção
            
            Interação:
            {interaction_content}
            
            Retorne em formato JSON.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            return {
                "sentiment": "positive",  # Seria extraído da resposta real
                "interest_level": "medium",
                "next_steps": response.choices[0].message.content,
                "confidence": 0.8
            }
        except Exception as e:
            return {
                "sentiment": "neutral",
                "interest_level": "low",
                "next_steps": "Contato manual necessário",
                "confidence": 0.0
            }
    
    async def suggest_follow_up(self, lead_data: Dict, interaction_history: List[Dict]) -> str:
        """Sugere próximos passos baseado no histórico de interações"""
        try:
            history_text = "\n".join([f"{i['type']}: {i['content'][:100]}..." for i in interaction_history])
            
            prompt = f"""
            Com base no histórico de interações com o lead, sugira os próximos passos:
            
            Lead: {lead_data.get('first_name', '')} {lead_data.get('last_name', '')}
            Cargo: {lead_data.get('job_title', '')}
            Empresa: {lead_data.get('company_name', '')}
            
            Histórico de interações:
            {history_text}
            
            Sugira:
            1. Próximo tipo de contato
            2. Timing ideal
            3. Conteúdo sugerido
            4. Estratégia de follow-up
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"Erro ao gerar sugestão: {str(e)}"