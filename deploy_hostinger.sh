#!/bin/bash
set -e

# ==============================================================================
# Script de Instalação e Preparação do OpenClaw em VPS Hostinger (Ubuntu Linux)
# ==============================================================================

echo "=================================================="
echo "🚀 1. Atualizando pacotes do sistema Ubuntu..."
echo "=================================================="
apt-get update && apt-get upgrade -y
apt-get install -y curl wget git build-essential ufw

echo "=================================================="
echo "📦 2. Instalando Node.js v24 LTS..."
echo "=================================================="
curl -fsSL https://deb.nodesource.com/setup_24.x | bash -
apt-get install -y nodejs

echo "Verificando versões instaladas:"
node -v
npm -v

echo "=================================================="
echo "🤖 3. Instalando OpenClaw CLI Globalmente..."
echo "=================================================="
npm install -g openclaw@latest

echo "Versão do OpenClaw:"
openclaw --version

echo "=================================================="
echo "🛡️ 4. Configurando Firewall básico (UFW)..."
echo "=================================================="
ufw allow OpenSSH
ufw --force enable

echo "=================================================="
echo "✅ Servidor preparado com sucesso!"
echo ""
echo "Próximos passos:"
echo "1. Exporte sua API Key da OpenAI:"
echo "   export OPENAI_API_KEY=\"sk-proj-...\""
echo ""
echo "2. Execute o onboarding:"
echo "   openclaw onboard --flow quickstart --mode local --openai-api-key \"\$OPENAI_API_KEY\""
echo ""
echo "3. Defina o modelo ChatGPT:"
echo "   openclaw models set openai/gpt-4o"
echo ""
echo "4. Ative o serviço 24/7:"
echo "   openclaw daemon install"
echo "   openclaw daemon start"
echo "=================================================="
