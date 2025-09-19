import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import re
from typing import Dict, List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class ProspectingService:
    def __init__(self):
        self.request_delay = int(os.getenv("REQUEST_DELAY", 2))
        self.headless = os.getenv("HEADLESS_BROWSER", "true").lower() == "true"
    
    def find_leads_by_company(self, company_name: str, industry: str = None) -> List[Dict]:
        """Encontra leads de uma empresa específica"""
        leads = []
        
        try:
            # Buscar no LinkedIn (simulação - em produção usaria API oficial)
            linkedin_leads = self._search_linkedin_employees(company_name)
            leads.extend(linkedin_leads)
            
            # Buscar no site da empresa
            website_leads = self._scrape_company_website(company_name)
            leads.extend(website_leads)
            
            # Buscar em diretórios de empresas
            directory_leads = self._search_business_directories(company_name, industry)
            leads.extend(directory_leads)
            
        except Exception as e:
            print(f"Erro ao buscar leads: {str(e)}")
        
        return leads
    
    def find_leads_by_criteria(self, criteria: Dict) -> List[Dict]:
        """Encontra leads baseado em critérios específicos"""
        leads = []
        
        try:
            # Critérios de busca
            job_titles = criteria.get('job_titles', [])
            industries = criteria.get('industries', [])
            locations = criteria.get('locations', [])
            company_sizes = criteria.get('company_sizes', [])
            
            # Buscar em múltiplas fontes
            for industry in industries:
                for job_title in job_titles:
                    search_results = self._search_professional_networks(
                        job_title, industry, locations
                    )
                    leads.extend(search_results)
            
            # Filtrar por tamanho de empresa se especificado
            if company_sizes:
                leads = [lead for lead in leads if lead.get('company_size') in company_sizes]
            
        except Exception as e:
            print(f"Erro na busca por critérios: {str(e)}")
        
        return leads
    
    def enrich_lead_data(self, lead_data: Dict) -> Dict:
        """Enriquece dados de um lead com informações adicionais"""
        enriched_data = lead_data.copy()
        
        try:
            # Enriquecer com dados do LinkedIn
            if lead_data.get('linkedin_url'):
                linkedin_data = self._scrape_linkedin_profile(lead_data['linkedin_url'])
                enriched_data.update(linkedin_data)
            
            # Enriquecer com dados da empresa
            if lead_data.get('company_name'):
                company_data = self._get_company_info(lead_data['company_name'])
                enriched_data.update(company_data)
            
            # Verificar email válido
            if lead_data.get('email'):
                email_validation = self._validate_email(lead_data['email'])
                enriched_data['email_valid'] = email_validation
            
            # Buscar informações de contato adicionais
            contact_info = self._find_additional_contact_info(lead_data)
            enriched_data.update(contact_info)
            
        except Exception as e:
            print(f"Erro ao enriquecer dados: {str(e)}")
        
        return enriched_data
    
    def _search_linkedin_employees(self, company_name: str) -> List[Dict]:
        """Busca funcionários de uma empresa no LinkedIn (simulação)"""
        # Em produção, usaria a LinkedIn API oficial
        # Aqui simulamos com dados de exemplo
        return [
            {
                'first_name': 'João',
                'last_name': 'Silva',
                'job_title': 'CEO',
                'company_name': company_name,
                'linkedin_url': f'https://linkedin.com/in/joao-silva-{company_name.lower()}',
                'source': 'linkedin'
            },
            {
                'first_name': 'Maria',
                'last_name': 'Santos',
                'job_title': 'CTO',
                'company_name': company_name,
                'linkedin_url': f'https://linkedin.com/in/maria-santos-{company_name.lower()}',
                'source': 'linkedin'
            }
        ]
    
    def _scrape_company_website(self, company_name: str) -> List[Dict]:
        """Extrai informações de contato do site da empresa"""
        leads = []
        
        try:
            # Buscar site da empresa
            search_url = f"https://www.google.com/search?q={company_name}+site:company.com"
            
            # Simular busca (em produção usaria web scraping real)
            # Aqui retornamos dados de exemplo
            leads.append({
                'first_name': 'Ana',
                'last_name': 'Costa',
                'job_title': 'Marketing Director',
                'company_name': company_name,
                'email': f'ana.costa@{company_name.lower().replace(" ", "")}.com',
                'source': 'website'
            })
            
        except Exception as e:
            print(f"Erro ao extrair do site: {str(e)}")
        
        return leads
    
    def _search_business_directories(self, company_name: str, industry: str = None) -> List[Dict]:
        """Busca em diretórios de empresas"""
        leads = []
        
        try:
            # Simular busca em diretórios como Yellow Pages, etc.
            # Em produção, integraria com APIs de diretórios
            leads.append({
                'first_name': 'Carlos',
                'last_name': 'Oliveira',
                'job_title': 'Sales Manager',
                'company_name': company_name,
                'phone': '+55 11 99999-9999',
                'source': 'directory'
            })
            
        except Exception as e:
            print(f"Erro na busca em diretórios: {str(e)}")
        
        return leads
    
    def _search_professional_networks(self, job_title: str, industry: str, locations: List[str]) -> List[Dict]:
        """Busca em redes profissionais"""
        leads = []
        
        try:
            # Simular busca em redes profissionais
            # Em produção, usaria APIs oficiais
            for location in locations:
                leads.append({
                    'first_name': 'Pedro',
                    'last_name': 'Ferreira',
                    'job_title': job_title,
                    'industry': industry,
                    'location': location,
                    'source': 'professional_network'
                })
            
        except Exception as e:
            print(f"Erro na busca em redes profissionais: {str(e)}")
        
        return leads
    
    def _scrape_linkedin_profile(self, linkedin_url: str) -> Dict:
        """Extrai dados de um perfil do LinkedIn"""
        try:
            # Em produção, usaria web scraping real ou API
            # Aqui simulamos com dados de exemplo
            return {
                'profile_picture': 'https://example.com/profile.jpg',
                'connections_count': 500,
                'experience_years': 8,
                'education': 'MBA em Gestão',
                'skills': ['Liderança', 'Vendas', 'Estratégia'],
                'recommendations': 15
            }
        except Exception as e:
            print(f"Erro ao extrair perfil LinkedIn: {str(e)}")
            return {}
    
    def _get_company_info(self, company_name: str) -> Dict:
        """Obtém informações sobre a empresa"""
        try:
            # Em produção, usaria APIs como Clearbit, ZoomInfo, etc.
            return {
                'company_size': 'Medium',
                'industry': 'Technology',
                'revenue': '$10M - $50M',
                'employee_count': 150,
                'founded_year': 2015,
                'technologies': ['Python', 'React', 'AWS'],
                'website': f'https://www.{company_name.lower().replace(" ", "")}.com'
            }
        except Exception as e:
            print(f"Erro ao obter dados da empresa: {str(e)}")
            return {}
    
    def _validate_email(self, email: str) -> bool:
        """Valida se o email é válido"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def _find_additional_contact_info(self, lead_data: Dict) -> Dict:
        """Busca informações de contato adicionais"""
        try:
            # Simular busca de informações adicionais
            return {
                'phone_verified': True,
                'social_media_links': {
                    'twitter': f'https://twitter.com/{lead_data.get("first_name", "").lower()}',
                    'instagram': f'https://instagram.com/{lead_data.get("first_name", "").lower()}'
                },
                'company_linkedin': f'https://linkedin.com/company/{lead_data.get("company_name", "").lower().replace(" ", "-")}'
            }
        except Exception as e:
            print(f"Erro ao buscar contatos adicionais: {str(e)}")
            return {}
    
    def setup_selenium_driver(self) -> webdriver.Chrome:
        """Configura driver do Selenium para web scraping"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument("--headless")
        
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        return webdriver.Chrome(options=chrome_options)
    
    def search_google(self, query: str, max_results: int = 10) -> List[Dict]:
        """Busca no Google e retorna resultados"""
        results = []
        
        try:
            driver = self.setup_selenium_driver()
            
            # Fazer busca no Google
            search_url = f"https://www.google.com/search?q={query}"
            driver.get(search_url)
            
            # Aguardar resultados carregarem
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.g"))
            )
            
            # Extrair resultados
            search_results = driver.find_elements(By.CSS_SELECTOR, "div.g")
            
            for i, result in enumerate(search_results[:max_results]):
                try:
                    title_element = result.find_element(By.CSS_SELECTOR, "h3")
                    link_element = result.find_element(By.CSS_SELECTOR, "a")
                    snippet_element = result.find_element(By.CSS_SELECTOR, "span")
                    
                    results.append({
                        'title': title_element.text,
                        'url': link_element.get_attribute('href'),
                        'snippet': snippet_element.text,
                        'position': i + 1
                    })
                except:
                    continue
            
            driver.quit()
            
        except Exception as e:
            print(f"Erro na busca do Google: {str(e)}")
        
        return results