# 07 - Especificação Técnica e Executiva: Protocolo OCP (Andrea ⇄ Nycia)

> **Objetivo:** Estabelecer a ponte inter-agentes segura e padronizada entre a Andrea (Hostinger Cloud) e a Nycia (Windows Local).
> **Data:** 2026-09-17 14:03

---

## 🏛️ 1. Desenho de Comunicação (Topologia Andrea–Nycia)

A comunicação adota a arquitetura **Hub-and-Spoke com Túnel Reverso (Outbound-Only)**:
- A **Hostinger (Andrea)** atua como Gateway Central estável (IP público, 24/7).
- A **Estação Windows (Nycia)** inicia a conexão de saída (WebSocket TLS na porta 18789) em direção à Hostinger. 
- **Vantagem:** Não requer abertura de portas nem exposição de IP da sua máquina física (NAT-friendly).

```mermaid
sequenceDiagram
    autonumber
    participant Andrea as 🌐 Andrea (Hostinger VPS 24/7)
    participant HostGW as 🛰️ OpenClaw Gateway (Hostinger :18789)
    participant WinGW as 💻 OpenClaw Node (Windows Local)
    participant Nycia as 🤖 Nycia (CEO Local - Custo Zero)

    Note over WinGW,HostGW: Conexão Outbound WSS iniciada pelo Windows
    WinGW->>HostGW: Handshake OCP (oc-pair:// com Token Bearer)
    HostGW-->>WinGW: Pareamento Validado (Nó Autorizado: "Nycia-Workstation")
    
    rect rgb(240, 248, 255)
    Note over Andrea,Nycia: Fluxo Operacional Normal
    Andrea->>HostGW: Despacho de Tarefa Local (task.dispatch)
    HostGW->>WinGW: Entrega via Socket Persistente
    WinGW->>Nycia: Execução da tarefa no ambiente local (Gemini Flash)
    Nycia-->>WinGW: Conclusão & Artefatos locais
    WinGW-->>HostGW: Retorno de Relatório (sync.report)
    HostGW-->>Andrea: Atualização de Status & Memória Global
    end
```

---

## 🛡️ 2. Escopo Mínimo de Permissões (Princípio do Menor Privilégio)

Para garantir segurança total da sua máquina local:

| Direção | O que é Permitido (Whitelist) | O que é Estritamente Bloqueado (Blacklist) |
| :--- | :--- | :--- |
| **Andrea ➔ Nycia** | • Solicitação de status do nó (`status.query`)<br>• Envio de tarefas de desenvolvimento (`task.request`)<br>• Consulta de artefatos em `d:\OpenClaw` | ❌ Execução arbitrária de comandos de sistema fora da sandbox<br>❌ Modificação de arquivos fora de `d:\OpenClaw`<br>❌ Escrita em registros ou credenciais locais |
| **Nycia ➔ Andrea** | • Envio de relatórios consolidados (`sync.report`)<br>• Escalação para decisão estratégica C-Level (`escalate.decision`)<br>• Atualização de tarefas corporativas (Todoist/Outlook) | ❌ Alteração de configurações globais da Hostinger<br>❌ Modificação dos prompts mestres da Andrea |

---

## ⚡ 3. Protocolo do Piloto OCP (OpenClaw Peering Protocol)

1. **Camada de Transporte:** WebSocket Seguro (WSS) com criptografia TLS de ponta a ponta.
2. **Formato das Mensagens (JSON-RPC padronizado):**
   ```json
   {
     "ocp": "1.0",
     "id": "req-20260917-001",
     "from": "andrea-ceo@hostinger",
     "to": "nycia-ceo@local",
     "action": "task.dispatch",
     "payload": {
       "task_id": "lab-test-42",
       "scope": "local_automation",
       "constraints": { "budget": 0.00, "max_cpu_percent": 30 }
     }
   }
   ```
3. **Resiliência Offline (Offline Buffer):**
   - Quando a máquina de Nicolau for desligada no final do expediente, a Hostinger retém as mensagens em fila (`spool`).
   - Assim que o Windows liga de manhã e a Nycia sobe, ela drena o backlog pendente de forma ordenada.

---

## 🔑 4. Lista Exata da Única Ação Local Necessária para o Pareamento

Para concluir o pareamento entre Andrea (Hostinger) e Nycia (Local):

1. **Ação Prévia no Gateway (Hostinger / Andrea):**
   A Hostinger emite uma URL de integração de uso único:
   ```bash
   openclaw devices join-code
   # Retorna: oc-pair://<SETUP_CODE> ou https://<GATEWAY_URL>/j/<CODE>
   ```

2. **A ÚNICA ação necessária na máquina local (Windows):**
   Nicolau (ou nós no terminal) executa um único comando no PowerShell:
   ```powershell
   openclaw connect "oc-pair://<SETUP_CODE>" --display-name "Nycia-Workstation"
   ```

O OpenClaw local estabelecerá o túnel persistente de saída (outbound-only), concluirá a troca criptográfica de chaves e deixará a Nycia conectada e operando como nó local sob a orquestração da Andrea.

