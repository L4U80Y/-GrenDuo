# 02 - Diagnóstico Completo da Configuração dos Agentes

**Data da Auditoria:** 20 de Setembro de 2026  
**Ambiente Local:** Windows 11 / Node.js 24 LTS  
**Versão do OpenClaw:** `2026.9.4 (3a9d69d)`  

---

## 🏛️ 1. Visão Geral da Arquitetura e Agentes Registrados

Atualmente, existem **3 agentes cadastrados no runtime local do OpenClaw**, além da especificação de arquitetura híbrida Nuvem/Local (**Andrea** 24/7 na Hostinger e **Nycia** local no Windows):

```mermaid
flowchart TD
    subgraph Nuvem_Hostinger["🌐 Nuvem Hostinger VPS (24/7)"]
        AndreaCloud["🎯 Andrea (CEO Global)\n- Modelo: ChatGPT (gpt-4o / gpt-5.6-terra)\n- Foco: Decisões C-Level, Estratégia 24/7\n- Ferramentas: Todoist & Outlook"]
    end

    subgraph Estacao_Windows["💻 Estação Windows Local (Horário Comercial)"]
        subgraph OpenClaw_Local["OpenClaw Gateway Local (:18789)"]
            MainAgent["🤖 main\n- Workspace: ~/.openclaw/workspace\n- Modelo: google/gemini-3.5-flash"]
            AndreaLocal["🎯 andrea-ceo\n- Workspace: ~/.openclaw/workspaces/andrea-ceo\n- Modelo: google/gemini-3.8-flash"]
            NyciaLocal["⚡ nycia-ceo\n- Workspace: ~/.openclaw/workspaces/nycia-ceo\n- Modelo: google/gemini-3.5-flash\n- Binding Ativo: Telegram Default"]
        end
    end

    TelegramBot["📱 Bot Telegram (@andrea_ad_bot)"] <--> NyciaLocal
    AndreaCloud -.->|"Protocolo OCP (WSS Túnel)"| OpenClaw_Local
```

---

## 📋 2. Detalhamento dos Agentes

| Agente | Papel / Função | Modelo Vinculado | Workspace Local | Canal / Binding Atual |
| :--- | :--- | :--- | :--- | :--- |
| **`nycia-ceo`** | **CEO de Operações & Inovação Local**<br>Execução rápida, testes, automação de dados e laboratório. | `google/gemini-3.5-flash` | `~\.openclaw\workspaces\nycia-ceo` | 🔗 **Telegram Default** (Rota ativa) |
| **`andrea-ceo`** | **CEO Global / Estratégica**<br>Liderança executiva, priorização e decisões corporativas. | `google/gemini-3.8-flash` | `~\.openclaw\workspaces\andrea-ceo` | *Sem binding direto no momento* (Rota local migrada para a Nycia) |
| **`main`** | **Agente do Sistema / Manutenção Padrão** | `google/gemini-3.5-flash` | `~\.openclaw\workspace` | Sem bindings (Interno) |

---

## 🧠 3. Configurações de Persona e Diretrizes Comportamentais

### 🔹 Andrea (`andrea-ceo`)
- **Missão:** Liderança executiva, foco em ROI, visão ampla (*big picture*), cobrança de prazos e validação estratégica.
- **Diretrizes em `USER.md` e `MEMORY.md`:**
  1. **Aprovação Obrigatória:** Qualquer gasto ou decisão estratégica deve ter aprovação prévia expressa de Nicolau Carboni.
  2. **Respeito ao Hardware:** A máquina física fica ligada apenas durante o expediente diurno de Nicolau; cargas pesadas em background são estritamente evitadas.
  3. **Anti-Silêncio:** Nunca emitir turnos em branco; sempre responder com objetividade após operações internas.

### 🔹 Nycia (`nycia-ceo`)
- **Missão:** Liderar o ambiente local com rigor de **Custo Zero** absoluto (via Google AI Studio Free Tier), apoiando diretamente Nicolau no fluxo operacional diário.
- **Superpoderes configurados:**
  - Google Calendar (consulta de agenda e compromissos).
  - Gmail (leitura/síntese de e-mails, rascunhos sem disparo automático).
  - Google Drive / Docs.
- **Alinhamento com a Andrea:** Andrea comanda a estratégia global na nuvem 24/7, enquanto Nycia responde pela execução local ágil no computador físico.

---

## 🔒 4. Governança, Custos e Segurança

1. **Custo Zero Local Garantido:**
   - Todos os agentes locais utilizam chaves do **Google AI Studio** (`gemini-3.8-flash` e `gemini-3.5-flash`), onde o teto de cota gera bloqueio (429) em vez de cobrança financeira.
2. **Canal de Mensageria (Telegram):**
   - Configurado com `dmPolicy: "pairing"`, permitindo respostas apenas a usuários autorizados (ID do proprietário Nicolau: `6468036131`).
3. **Estado Atual do Gateway Local:**
   - O daemon local do OpenClaw (`ws://127.0.0.1:18789`) está offline no momento (`ECONNREFUSED`), em conformidade com a política de que a estação só roda quando Nicolau a inicia ativamente para o trabalho.

---

## 🛠️ 5. Comandos Rápidos de Operação

- **Iniciar o Gateway do OpenClaw:**
  ```powershell
  openclaw gateway run
  ```
- **Auditar Canais em Tempo Real:**
  ```powershell
  openclaw channels status --probe
  ```
- **Conectar nó local à Hostinger (Protocolo OCP):**
  ```powershell
  openclaw connect "oc-pair://<SETUP_CODE>" --display-name "Nycia-Workstation"
  ```
