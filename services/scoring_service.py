from typing import Dict, List
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import pandas as pd

class ScoringService:
    def __init__(self):
        self.model = None
        self.label_encoders = {}
        self.feature_importance = {}
    
    def calculate_lead_score(self, lead_data: Dict) -> float:
        """Calcula score de 0-100 para um lead baseado em múltiplos fatores"""
        score = 0.0
        
        # Fatores de scoring
        factors = {
            'job_title': self._score_job_title(lead_data.get('job_title', '')),
            'company_size': self._score_company_size(lead_data.get('company_size', '')),
            'industry': self._score_industry(lead_data.get('industry', '')),
            'seniority': self._score_seniority(lead_data.get('seniority_level', '')),
            'contact_quality': self._score_contact_quality(lead_data),
            'company_growth': self._score_company_growth(lead_data),
            'technology_match': self._score_technology_match(lead_data),
            'geographic': self._score_geographic(lead_data.get('location', '')),
            'social_presence': self._score_social_presence(lead_data),
            'email_domain': self._score_email_domain(lead_data.get('email', ''))
        }
        
        # Pesos para cada fator
        weights = {
            'job_title': 0.15,
            'company_size': 0.12,
            'industry': 0.10,
            'seniority': 0.12,
            'contact_quality': 0.10,
            'company_growth': 0.08,
            'technology_match': 0.08,
            'geographic': 0.05,
            'social_presence': 0.10,
            'email_domain': 0.10
        }
        
        # Calcular score ponderado
        for factor, weight in weights.items():
            score += factors[factor] * weight
        
        return min(100.0, max(0.0, score))
    
    def _score_job_title(self, job_title: str) -> float:
        """Score baseado no cargo"""
        if not job_title:
            return 0.0
        
        job_title = job_title.lower()
        
        # Cargos de alta prioridade
        high_priority = ['ceo', 'cto', 'cfo', 'cmo', 'vp', 'vice president', 'director', 'head of']
        # Cargos de média prioridade
        medium_priority = ['manager', 'senior', 'lead', 'principal', 'architect']
        # Cargos de baixa prioridade
        low_priority = ['analyst', 'coordinator', 'assistant', 'intern', 'junior']
        
        if any(title in job_title for title in high_priority):
            return 90.0
        elif any(title in job_title for title in medium_priority):
            return 70.0
        elif any(title in job_title for title in low_priority):
            return 40.0
        else:
            return 60.0
    
    def _score_company_size(self, company_size: str) -> float:
        """Score baseado no tamanho da empresa"""
        if not company_size:
            return 50.0
        
        size_lower = company_size.lower()
        
        if 'enterprise' in size_lower or 'large' in size_lower:
            return 85.0
        elif 'medium' in size_lower:
            return 70.0
        elif 'small' in size_lower or 'startup' in size_lower:
            return 60.0
        else:
            return 50.0
    
    def _score_industry(self, industry: str) -> float:
        """Score baseado no setor da empresa"""
        if not industry:
            return 50.0
        
        industry_lower = industry.lower()
        
        # Setores de alta prioridade
        high_priority = ['technology', 'software', 'fintech', 'healthcare', 'e-commerce']
        # Setores de média prioridade
        medium_priority = ['finance', 'consulting', 'manufacturing', 'retail']
        # Setores de baixa prioridade
        low_priority = ['non-profit', 'government', 'education']
        
        if any(ind in industry_lower for ind in high_priority):
            return 85.0
        elif any(ind in industry_lower for ind in medium_priority):
            return 70.0
        elif any(ind in industry_lower for ind in low_priority):
            return 40.0
        else:
            return 60.0
    
    def _score_seniority(self, seniority: str) -> float:
        """Score baseado no nível de senioridade"""
        if not seniority:
            return 50.0
        
        seniority_lower = seniority.lower()
        
        if seniority_lower in ['executive', 'c-level']:
            return 95.0
        elif seniority_lower in ['senior', 'principal', 'lead']:
            return 80.0
        elif seniority_lower in ['mid', 'intermediate']:
            return 65.0
        elif seniority_lower in ['junior', 'entry']:
            return 45.0
        else:
            return 60.0
    
    def _score_contact_quality(self, lead_data: Dict) -> float:
        """Score baseado na qualidade das informações de contato"""
        score = 0.0
        
        # Email válido
        if lead_data.get('email') and '@' in lead_data.get('email', ''):
            score += 30.0
        
        # Telefone
        if lead_data.get('phone'):
            score += 20.0
        
        # LinkedIn
        if lead_data.get('linkedin_url'):
            score += 25.0
        
        # Informações completas
        required_fields = ['first_name', 'last_name', 'job_title', 'company_name']
        completed_fields = sum(1 for field in required_fields if lead_data.get(field))
        score += (completed_fields / len(required_fields)) * 25.0
        
        return score
    
    def _score_company_growth(self, lead_data: Dict) -> float:
        """Score baseado em indicadores de crescimento da empresa"""
        # Esta seria implementada com dados reais de crescimento
        # Por enquanto, retorna score baseado em heurísticas
        return 60.0
    
    def _score_technology_match(self, lead_data: Dict) -> float:
        """Score baseado no match tecnológico"""
        # Esta seria implementada com análise de tecnologias usadas
        return 50.0
    
    def _score_geographic(self, location: str) -> float:
        """Score baseado na localização geográfica"""
        if not location:
            return 50.0
        
        # Priorizar mercados específicos
        high_priority_locations = ['são paulo', 'rio de janeiro', 'brasília', 'belo horizonte']
        location_lower = location.lower()
        
        if any(loc in location_lower for loc in high_priority_locations):
            return 80.0
        else:
            return 60.0
    
    def _score_social_presence(self, lead_data: Dict) -> float:
        """Score baseado na presença social do lead"""
        score = 0.0
        
        if lead_data.get('linkedin_url'):
            score += 40.0
        
        if lead_data.get('twitter_url'):
            score += 20.0
        
        # Verificar se tem foto de perfil (seria implementado com análise real)
        score += 20.0
        
        return min(100.0, score)
    
    def _score_email_domain(self, email: str) -> float:
        """Score baseado no domínio do email"""
        if not email or '@' not in email:
            return 0.0
        
        domain = email.split('@')[1].lower()
        
        # Domínios corporativos têm maior score
        if domain in ['gmail.com', 'yahoo.com', 'hotmail.com']:
            return 30.0
        else:
            return 80.0
    
    def train_model(self, training_data: List[Dict]) -> None:
        """Treina modelo de ML para scoring mais preciso"""
        if not training_data:
            return
        
        # Converter dados para DataFrame
        df = pd.DataFrame(training_data)
        
        # Preparar features
        features = ['job_title', 'company_size', 'industry', 'seniority_level']
        X = df[features].fillna('')
        
        # Preparar target (assumindo que temos dados históricos de conversão)
        y = df['converted'].astype(int) if 'converted' in df.columns else np.random.randint(0, 2, len(df))
        
        # Codificar variáveis categóricas
        for feature in features:
            if feature not in self.label_encoders:
                self.label_encoders[feature] = LabelEncoder()
            X[feature] = self.label_encoders[feature].fit_transform(X[feature].astype(str))
        
        # Treinar modelo
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X, y)
        
        # Salvar importância das features
        self.feature_importance = dict(zip(features, self.model.feature_importances_))
    
    def predict_conversion_probability(self, lead_data: Dict) -> float:
        """Prediz probabilidade de conversão usando modelo treinado"""
        if not self.model:
            return self.calculate_lead_score(lead_data) / 100.0
        
        # Preparar features do lead
        features = ['job_title', 'company_size', 'industry', 'seniority_level']
        X = []
        
        for feature in features:
            value = str(lead_data.get(feature, ''))
            if feature in self.label_encoders:
                try:
                    encoded_value = self.label_encoders[feature].transform([value])[0]
                except ValueError:
                    encoded_value = 0  # Valor não visto no treinamento
            else:
                encoded_value = 0
            X.append(encoded_value)
        
        # Fazer predição
        probability = self.model.predict_proba([X])[0][1]
        return float(probability)