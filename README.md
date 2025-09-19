# IA de Prospecção

Sistema inteligente para prospecção de leads e automação de vendas, desenvolvido com FastAPI e integração com IA.

## 🚀 Funcionalidades

### Core Features
- **Busca Inteligente de Leads**: Encontra leads baseado em critérios específicos
- **Scoring Automático**: Calcula score de 0-100 para cada lead
- **Análise com IA**: Usa OpenAI GPT-4 para análise e personalização
- **Enriquecimento de Dados**: Coleta informações adicionais de múltiplas fontes
- **Gestão de Campanhas**: Cria e executa campanhas de prospecção
- **Dashboard Interativo**: Interface web moderna e responsiva

### Recursos Avançados
- **Web Scraping**: Extrai dados de sites e redes sociais
- **Análise de Sentimento**: Analisa interações e conversas
- **Mensagens Personalizadas**: Gera conteúdo personalizado para cada lead
- **Automação de Follow-up**: Sugere próximos passos baseado em IA
- **Relatórios e Analytics**: Dashboard com métricas e visualizações

## 🛠️ Tecnologias

- **Backend**: FastAPI, SQLAlchemy, Alembic
- **IA**: OpenAI GPT-4, scikit-learn
- **Web Scraping**: Selenium, BeautifulSoup
- **Frontend**: HTML5, Tailwind CSS, Chart.js
- **Banco de Dados**: PostgreSQL (ou SQLite para desenvolvimento)
- **Deploy**: Docker, Uvicorn

## 📦 Instalação

### 1. Clone o repositório
```bash
git clone <repository-url>
cd prospecting-ai
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

### 3. Configure as variáveis de ambiente
```bash
cp .env.example .env
# Edite o arquivo .env com suas configurações
```

### 4. Configure o banco de dados
```bash
# Para PostgreSQL
createdb prospecting_ai

# Para SQLite (desenvolvimento)
# O banco será criado automaticamente
```

### 5. Execute as migrações
```bash
alembic upgrade head
```

### 6. Inicie o servidor
```bash
python main.py
```

O sistema estará disponível em `http://localhost:8000`

## 🔧 Configuração

### Variáveis de Ambiente Obrigatórias

```env
# OpenAI API Key (obrigatório)
OPENAI_API_KEY=your_openai_api_key_here

# Banco de Dados
DATABASE_URL=postgresql://user:password@localhost:5432/prospecting_ai

# Configurações de Web Scraping
HEADLESS_BROWSER=true
REQUEST_DELAY=2
```

### Variáveis Opcionais

```env
# Email (para automação)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password

# LinkedIn API (para integração oficial)
LINKEDIN_CLIENT_ID=your_linkedin_client_id
LINKEDIN_CLIENT_SECRET=your_linkedin_client_secret
```

## 📚 API Endpoints

### Leads
- `GET /api/leads/` - Lista todos os leads
- `POST /api/leads/` - Cria um novo lead
- `GET /api/leads/{id}` - Obtém um lead específico
- `PUT /api/leads/{id}` - Atualiza um lead
- `DELETE /api/leads/{id}` - Remove um lead
- `GET /api/leads/{id}/analyze` - Analisa lead com IA
- `GET /api/leads/{id}/personalized-message` - Gera mensagem personalizada

### Empresas
- `GET /api/companies/` - Lista todas as empresas
- `POST /api/companies/` - Cria uma nova empresa
- `GET /api/companies/{id}` - Obtém uma empresa específica
- `PUT /api/companies/{id}` - Atualiza uma empresa
- `DELETE /api/companies/{id}` - Remove uma empresa

### Interações
- `GET /api/interactions/` - Lista todas as interações
- `POST /api/interactions/` - Cria uma nova interação
- `GET /api/interactions/{id}` - Obtém uma interação específica
- `PUT /api/interactions/{id}` - Atualiza uma interação
- `DELETE /api/interactions/{id}` - Remove uma interação

### Prospecção
- `POST /api/prospecting/search` - Busca novos leads
- `POST /api/prospecting/leads/bulk-import` - Importa leads em lote
- `POST /api/prospecting/leads/{id}/enrich` - Enriquece dados de um lead
- `GET /api/prospecting/campaigns/` - Lista campanhas
- `POST /api/prospecting/campaigns/` - Cria nova campanha
- `GET /api/prospecting/stats/dashboard` - Estatísticas do dashboard

## 🎯 Como Usar

### 1. Buscar Novos Leads
```python
import requests

# Buscar por empresa
response = requests.post('http://localhost:8000/api/prospecting/search', json={
    "company_name": "Empresa Exemplo",
    "industry": "technology",
    "max_results": 50
})

# Buscar por critérios
response = requests.post('http://localhost:8000/api/prospecting/search', json={
    "job_titles": ["CEO", "CTO", "Diretor"],
    "industries": ["technology", "fintech"],
    "locations": ["São Paulo", "Rio de Janeiro"],
    "company_sizes": ["medium", "large"],
    "max_results": 100
})
```

### 2. Analisar Lead com IA
```python
# Analisar um lead específico
response = requests.get('http://localhost:8000/api/leads/1/analyze')
analysis = response.json()

# Gerar mensagem personalizada
response = requests.get('http://localhost:8000/api/leads/1/personalized-message?message_type=email')
message = response.json()
```

### 3. Criar Campanha de Prospecção
```python
campaign_data = {
    "name": "Campanha Q1 2024",
    "description": "Foco em empresas de tecnologia",
    "target_criteria": {
        "industries": ["technology"],
        "job_titles": ["CEO", "CTO"],
        "locations": ["São Paulo"],
        "company_sizes": ["medium", "large"]
    }
}

response = requests.post('http://localhost:8000/api/prospecting/campaigns/', json=campaign_data)
```

## 🤖 Sistema de Scoring

O sistema calcula automaticamente um score de 0-100 para cada lead baseado em:

- **Cargo** (15%): CEO, CTO, Diretor = alta prioridade
- **Tamanho da Empresa** (12%): Enterprise, Large = maior score
- **Setor** (10%): Tecnologia, Fintech = alta prioridade
- **Senioridade** (12%): Executive, Senior = maior score
- **Qualidade do Contato** (10%): Email, telefone, LinkedIn
- **Crescimento da Empresa** (8%): Indicadores de crescimento
- **Match Tecnológico** (8%): Tecnologias relevantes
- **Localização** (5%): Mercados prioritários
- **Presença Social** (10%): LinkedIn, Twitter
- **Domínio do Email** (10%): Corporativo vs pessoal

## 📊 Dashboard

O dashboard fornece:
- Estatísticas gerais (total de leads, empresas, score médio)
- Gráficos de distribuição por status e fonte
- Top leads por score
- Ações rápidas (buscar, importar, criar campanhas)

## 🔒 Segurança

- Validação de dados com Pydantic
- Sanitização de inputs
- Rate limiting para APIs externas
- Logs de auditoria
- Criptografia de dados sensíveis

## 🚀 Deploy

### Docker
```bash
# Build da imagem
docker build -t prospecting-ai .

# Executar container
docker run -p 8000:8000 --env-file .env prospecting-ai
```

### Produção
```bash
# Instalar dependências
pip install -r requirements.txt

# Configurar banco de dados
alembic upgrade head

# Executar com Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🆘 Suporte

Para suporte, abra uma issue no GitHub ou entre em contato através do email: suporte@prospecting-ai.com

## 🔮 Roadmap

- [ ] Integração com CRM (Salesforce, HubSpot)
- [ ] Automação de email marketing
- [ ] Análise preditiva de conversão
- [ ] Integração com LinkedIn Sales Navigator
- [ ] Mobile app
- [ ] API de webhooks
- [ ] Relatórios avançados
- [ ] Integração com calendário
- [ ] Chatbot para qualificação
- [ ] Análise de competidores