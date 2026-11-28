# 📘 Guia Passo a Passo: OpenClaw na Hostinger com ChatGPT (OpenAI)

Este guia orienta detalhadamente a instalação e configuração do ecossistema **OpenClaw** em um servidor **VPS da Hostinger**, integrado aos modelos **ChatGPT da OpenAI** (`gpt-4o`, `gpt-4o-mini`, etc.) para operação contínua 24/7 na nuvem.

---

## ⚠️ 1. Pré-Requisitos Fundamentais

Antes de iniciar os comandos no terminal, confirme estes 3 pontos essenciais:

### 1.1. Tipo de Servidor na Hostinger
> [!IMPORTANT]
> O OpenClaw é um daemon de alta performance que requer **Node.js >= 24.16.0 LTS**, sockets persistentes e serviços de sistema em segundo plano (`systemd`).
> - **Compatível:** **Hostinger VPS** (KVM 1, KVM 2, KVM 4, etc.) rodando **Ubuntu 22.04 LTS** ou **Ubuntu 24.04 LTS**.
> - **Incompatível:** Hospedagem Web Compartilhada tradicional (hPanel compartilhado), pois não oferece acesso root SSH nem suporte a daemons contínuos em Node 24.

### 1.2. Chave de API da OpenAI (ChatGPT)
> [!NOTE]
> A assinatura do *ChatGPT Plus* (web) é separada da *OpenAI API*.
> 1. Acesse o portal de desenvolvedores da OpenAI: [platform.openai.com/api-keys](https://platform.openai.com/api-keys).
> 2. Crie uma chave secreta no formato `sk-proj-...`
> 3. Garanta que sua conta possui créditos pré-pagos disponíveis (em *Billing / Add funds*).

### 1.3. Token do Telegram (Opcional, mas Recomendado)
Se você for conectar o agente ao Telegram:
- Tenha em mãos o token gerado pelo `@BotFather` (ex: o mesmo da Andrea ou um novo bot).

---

## 🚀 2. Instalação Automatizada (Script All-in-One)

Para facilitar, você pode transferir ou criar o script `deploy_hostinger.sh` diretamente no seu VPS da Hostinger:

```bash
cat << 'EOF' > deploy_hostinger.sh
#!/bin/bash
set -e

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
echo "Agora configure a API Key da OpenAI e execute:"
echo "openclaw onboard --flow quickstart --mode local --openai-api-key \"\$OPENAI_API_KEY\""
echo "=================================================="
EOF

chmod +x deploy_hostinger.sh
./deploy_hostinger.sh
```

---

## 🛠️ 3. Passo a Passo Manual e Detalhado

### Passo 3.1: Conectar ao VPS Hostinger via SSH
No terminal do seu computador (PowerShell no Windows ou Terminal):
```bash
ssh root@<IP_DO_SEU_VPS>
```

---

### Passo 3.2: Atualizar o Sistema e Instalar Node.js 24 LTS
```bash
apt update && apt upgrade -y
apt install -y curl wget git build-essential

# Instalação do Node.js 24 LTS
curl -fsSL https://deb.nodesource.com/setup_24.x | bash -
apt install -y nodejs

# Verificação (deve exibir v24.x.x)
node -v
```

---

### Passo 3.3: Instalar o OpenClaw CLI
```bash
npm install -g openclaw@latest
openclaw --version
```

---

### Passo 3.4: Configurar a Chave da OpenAI no Sistema
Grave a sua chave no `~/.bashrc`:
```bash
echo 'export OPENAI_API_KEY="sk-proj-SUA_CHAVE_AQUI"' >> ~/.bashrc
source ~/.bashrc
```

---

### Passo 3.5: Inicializar o OpenClaw com ChatGPT
Execute a configuração inicial informando a chave da OpenAI:
```bash
openclaw onboard --flow quickstart --mode local --openai-api-key "$OPENAI_API_KEY"
```

Defina o modelo ChatGPT padrão:
```bash
# Para a melhor qualidade cognitiva e executiva:
openclaw models set openai/gpt-4o

# OU para máxima economia de custos:
# openclaw models set openai/gpt-4o-mini
```

---

### Passo 3.6: Configurar o Canal Telegram e o Agente
Edite a configuração do OpenClaw:
```bash
nano ~/.openclaw/openclaw.json
```

Certifique-se de que a estrutura esteja similar a:
```json
{
  "models": {
    "providers": {
      "openai": {
        "api": "openai-responses",
        "models": [
          { "id": "gpt-4o", "name": "gpt-4o" },
          { "id": "gpt-4o-mini", "name": "gpt-4o-mini" }
        ]
      }
    }
  },
  "agents": {
    "defaults": {
      "model": {
        "primary": "openai/gpt-4o"
      }
    },
    "entries": {
      "andrea-ceo": {
        "name": "andrea-ceo",
        "workspace": "/root/.openclaw/workspaces/andrea-ceo",
        "agentDir": "/root/.openclaw/agents/andrea-ceo/agent",
        "model": "openai/gpt-4o",
        "identity": { "name": "andrea-ceo" }
      }
    }
  },
  "channels": {
    "telegram": {
      "enabled": true,
      "botToken": "SEU_BOT_TOKEN_DO_TELEGRAM",
      "dmPolicy": "pairing"
    }
  },
  "bindings": [
    {
      "type": "route",
      "agentId": "andrea-ceo",
      "match": {
        "channel": "telegram"
      }
    }
  ]
}
```

Crie o workspace do agente e adicione a identidade:
```bash
mkdir -p /root/.openclaw/workspaces/andrea-ceo
```

---

### Passo 3.7: Ativar o OpenClaw como Serviço de Sistema (24/7)
```bash
openclaw daemon install
openclaw daemon status
openclaw daemon start
```

Verifique se o serviço está ativo e saudável:
```bash
openclaw doctor
```

---

### Passo 3.8: Pareamento de Segurança no Telegram
1. Envie `/start` para o seu bot no Telegram.
2. Copie o código de pareamento que o bot enviar (ex: `M8Y4J2W9`).
3. No terminal do VPS, execute:
   ```bash
   openclaw pairing approve telegram <CODIGO>
   ```
4. Envie `/new` e inicie suas conversas com o ChatGPT no Telegram!
