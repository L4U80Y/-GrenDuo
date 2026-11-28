---
name: openclaw-agent-builder
description: Guia completo e padronizado para provisionar, configurar, integrar canais (Telegram) e diagnosticar agentes no ecossistema OpenClaw com modelos Google Gemini.
---

# 🤖 OpenClaw Agent Builder (Skill de Criação de Agentes)

Esta skill define o padrão de engenharia para criar, configurar, integrar a canais de mensageria (como Telegram) e diagnosticar agentes inteligentes na plataforma **OpenClaw** rodando sobre Windows.

---

## 🏛️ 1. Arquitetura do OpenClaw

O OpenClaw funciona através de um **Gateway Central** (processo daemon local) que gerencia canais, autenticação e despacho de turnos para agentes autônomos:
- **Porta padrão**: `18789` (loopback `127.0.0.1`).
- **Arquivo mestre de configuração**: `C:\Users\<USER>\.openclaw\openclaw.json`.
- **Armazenamento de credenciais**: Bancos SQLite locais por agente (`openclaw-agent.sqlite`) e variáveis de ambiente do sistema.
- **Espaço de Trabalho (Workspace)**: Diretório contendo as diretrizes de personalidade, ferramentas e contexto de cada agente.

```
[ Usuário (Telegram) ]
        │ (DM com Bot @andrea_ad_bot)
        ▼
[ OpenClaw Telegram Polling / Webhook ]
        │ (Ack imediato: reação ⚡)
        ▼
[ OpenClaw Gateway (Porta 18789) ]
        │
        ├── Roteamento (bindings -> agentId)
        ├── Validação de Pareamento (pairing dmPolicy)
        ▼
[ Agente OpenClaw (andrea-ceo) ]
        │
        ├── Contexto: IDENTITY.md + SOUL.md
        ▼
[ Provedor de Modelo (models.providers.google) ]
        │ (API direta: https://generativelanguage.googleapis.com)
        ▼
[ Google Gemini (gemini-3.8-flash) ] -> Retorno ao Usuário via Telegram
```

---

## 🛠️ 2. Guia Passo a Passo para Criar um Novo Agente

### Passo 2.1: Criar o Workspace do Agente
Cada agente deve ter um diretório de workspace dedicado em:
`C:\Users\<USER>\.openclaw\workspaces\<agent-id>\`
e opcionalmente replicado em um diretório versionável do projeto (ex: `d:\OpenClaw\agents\<agent-id>\`).

Arquivos essenciais:
1. **`IDENTITY.md`**: Define o nome, papel, tom de voz e propósito.
   ```markdown
   # Identity
   Name: Andrea
   Role: Chief Executive Officer (CEO)
   Language: Português (Brasil)
   Tone: Pragmática, executiva, direta, estratégica e orientada a resultados.
   ```
2. **`SOUL.md`**: Define a postura cognitiva, heurísticas de decisão e limites éticos.
   ```markdown
   # Soul & Heurísticas
   - Respostas objetivas sem introduções vazias.
   - Tom de liderança C-Level.
   - Foco em priorização, eficiência de recursos e clareza.
   ```

### Passo 2.2: Cadastrar o Agente no `openclaw.json`
Edite a seção `agents.entries`:
```json
{
  "agents": {
    "entries": {
      "<agent-id>": {
        "name": "<agent-id>",
        "workspace": "C:\\Users\\<USER>\\.openclaw\\workspaces\\<agent-id>",
        "agentDir": "C:\\Users\\<USER>\\.openclaw\\agents\\<agent-id>\\agent",
        "model": "google/gemini-3.8-flash",
        "identity": {
          "name": "<agent-id>"
        }
      }
    }
  }
}
```

---

## 📡 3. Integração com Canais (Exemplo: Telegram)

### Passo 3.1: Configurar o Canal em `openclaw.json`
```json
{
  "channels": {
    "telegram": {
      "enabled": true,
      "botToken": "<BOT_TOKEN_DO_BOTFATHER>",
      "dmPolicy": "pairing"
    }
  }
}
```

### Passo 3.2: Criar a Rota Exclusiva (Binding)
Para garantir que mensagens do Telegram vão direto para este agente específico:
```json
{
  "bindings": [
    {
      "type": "route",
      "agentId": "<agent-id>",
      "match": {
        "channel": "telegram"
      }
    }
  ]
}
```

### Passo 3.3: Pareamento de Segurança (Pairing)
Com `dmPolicy: "pairing"`, novos usuários recebem um código de autorização ao enviar a primeira mensagem no bot.
1. O usuário manda mensagem no bot (ex: `/start`).
2. O bot responde com um código (ex: `G4Y6DKH2`).
3. O administrador aprova via CLI:
   ```bash
   openclaw pairing approve telegram <CODIGO>
   ```
4. O OpenClaw grava o ID do Telegram em `commands.ownerAllowFrom` no `openclaw.json`.

---

## ⚡ 4. Homologação de Modelos Google (Gemini) e Controle de Custos

### Regra de Ouro do Free Tier:
- **Nunca usar modelos Preview não-isentos** (`gemini-3.1-pro-preview` retorna erro 429 quota 0 no Free Tier).
- **Nunca usar modelos descontinuados** (`gemini-2.5-flash` retorna erro 404 para novas contas de API).
- **Modelos recomendados**: `gemini-3.8-flash` ou `gemini-3.6-flash` (retornam HTTP 200 com altíssima velocidade e cota gratuita generosa).

### Registro Obrigatório no Catálogo Interno do OpenClaw:
Para que o OpenClaw reconheça o modelo sem lançar `Unknown model`, cadastre a seção `models.providers`:
```json
{
  "models": {
    "providers": {
      "google": {
        "api": "google-generative-ai",
        "models": [
          { "id": "gemini-3.8-flash", "name": "gemini-3.8-flash" },
          { "id": "gemini-3.6-flash", "name": "gemini-3.6-flash" }
        ]
      }
    }
  },
  "agents": {
    "defaults": {
      "model": {
        "primary": "google/gemini-3.8-flash"
      }
    }
  }
}
```

---

## 🔍 5. Matriz de Diagnóstico e Resolução Rápida

| Sintoma / Erro | Causa Raiz | Ação Corretiva |
| :--- | :--- | :--- |
| **❤️ Reação de Coração na mensagem** | Comportamento normal de confirmação (Ack). | Sinal de sucesso. O bot recebeu e enfileirou a mensagem. |
| **HTTP 429 (Quota exceeded / limit: 0)** | O modelo configurado (ex: Pro) não tem cota no Free Tier. | Trocar para `google/gemini-3.8-flash`. |
| **HTTP 404 (This model is no longer available)** | Modelo legado (ex: `gemini-2.5-flash`) desativado para contas novas. | Usar `gemini-3.8-flash` ou `gemini-3.6-flash`. |
| **`Unknown model: google/... but no matching models.providers`** | O OpenClaw exige registro do modelo no schema interno. | Adicionar `{ "id": "...", "name": "..." }` em `models.providers["google"].models[]`. |
| **`spawn gemini ENOENT`** | Tentativa de usar o provedor CLI `google-gemini-cli` sem o binário local. | Usar o provedor de API direta `google` com `GEMINI_API_KEY`. |
| **`Gateway lock owner identity could not be verified`** | Arquivo de lock residual após encerramento forçado do processo. | Remover `%USERPROFILE%\.openclaw\*.lock` e reiniciar o Gateway. |
| **ECONNREFUSED na porta 18789** | Gateway não está em execução. | Rodar `openclaw gateway run` em background. |

---

## 📋 6. Checklist de Inicialização Rápida

1. [ ] Definir Persona e criar diretório do workspace (`IDENTITY.md`, `SOUL.md`).
2. [ ] Declarar agente em `openclaw.json` com `model: "google/gemini-3.8-flash"`.
3. [ ] Garantir que `models.providers.google.models` contenha `gemini-3.8-flash`.
4. [ ] Criar Bot no Telegram via @BotFather e configurar em `channels.telegram`.
5. [ ] Configurar binding para direcionar Telegram -> novo agente.
6. [ ] Iniciar gateway: `openclaw gateway run`.
7. [ ] Testar no Telegram: enviar `/start`, aprovar pareamento (`openclaw pairing approve`), testar com `/new`.
