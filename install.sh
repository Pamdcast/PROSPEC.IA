#!/bin/bash

echo "🚀 Instalando IA de Prospecção..."

# Verificar se Python 3 está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Por favor, instale Python 3.8+ primeiro."
    exit 1
fi

# Verificar se pip está instalado
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 não encontrado. Por favor, instale pip primeiro."
    exit 1
fi

# Criar ambiente virtual
echo "📦 Criando ambiente virtual..."
python3 -m venv venv

# Ativar ambiente virtual
echo "🔧 Ativando ambiente virtual..."
source venv/bin/activate

# Atualizar pip
echo "⬆️ Atualizando pip..."
pip install --upgrade pip

# Instalar dependências
echo "📚 Instalando dependências..."
pip install -r requirements.txt

# Configurar variáveis de ambiente
echo "⚙️ Configurando variáveis de ambiente..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "📝 Arquivo .env criado. Por favor, configure suas chaves de API."
fi

# Inicializar banco de dados
echo "🗄️ Inicializando banco de dados..."
python init_db.py

echo ""
echo "✅ Instalação concluída!"
echo ""
echo "Para iniciar o servidor:"
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""
echo "Para executar a demonstração:"
echo "  python examples/demo.py"
echo ""
echo "Dashboard disponível em: http://localhost:8000"
echo ""