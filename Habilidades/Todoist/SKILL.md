---
name: openclaw-todoist
description: Integração e automação de tarefas no Todoist para os agentes OpenClaw (Andrea Cloud e Nycia Local) via Todoist REST API v2. Permite listar tarefas ativas, filtrar por prazos, criar novas tarefas com linguagem natural, concluir pendências e gerenciar projetos.
---

# 📋 OpenClaw Todoist Skill

Esta habilidade habilita os agentes inteligentes do ecossistema OpenClaw (**Andrea CEO** na Hostinger e **Nycia CEO** local) a ler, criar, priorizar e concluir tarefas no **Todoist** de forma determinística e segura.

---

## 🏛️ 1. Arquitetura da Integração

- **Camada de Transporte:** HTTPS direto na [Todoist REST API v2](https://developer.todoist.com/rest/v2/).
- **Engine de Execução:** `scripts/todoist_cli.py` (Python 3 padrão, utilizando `urllib.request` nativo sem bibliotecas de terceiros).
- **Escopo de Agentes:** Compartilhada globalmente entre:
  - 🌐 **Andrea (Hostinger VPS 24/7):** Triagem estratégica de pendências, delegações e cobrança de prazos.
  - 💻 **Nycia (Estação Windows):** Registro ágil de tarefas operacionais, listas do dia e lembretes imediatos.

---

## 🔑 2. Configuração de Credenciais

A autenticação é realizada através de um **Personal API Token** do Todoist:

1. Acesse o Todoist na web: **Configurações (Settings) -> Integrações -> Desenvolvedor**.
2. Copie o seu **Token da API**.
3. Defina a variável de ambiente:
   - **No Windows (PowerShell):**
     ```powershell
     [System.Environment]::SetEnvironmentVariable("TODOIST_API_TOKEN", "SEU_TOKEN_AQUI", "User")
     ```
   - **No arquivo `.env` da habilidade (`Habilidades/Todoist/.env`):**
     ```env
     TODOIST_API_TOKEN=seu_token_aqui
     ```

---

## 🛠️ 3. Comandos Disponíveis via CLI

O script utilitário fica localizado em `d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py`.

### 3.1 Testar Conexão
Valida o token e verifica o status da comunicação:
```bash
python d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py test
```

### 3.2 Listar Tarefas
```bash
# Listar todas as tarefas ativas
python d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py list-tasks

# Filtrar tarefas para hoje
python d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py list-tasks --filter "today"

# Filtrar tarefas atrasadas ou para os próximos 7 dias
python d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py list-tasks --filter "overdue | 7 days"

# Filtrar por projeto específico
python d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py list-tasks --project-id "<PROJECT_ID>"
```

### 3.3 Criar Nova Tarefa
```bash
# Tarefa simples
python d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py add-task --content "Revisar relatório financeiro"

# Tarefa com data de vencimento e prioridade alta (P1/Urgente = prioridade 4 no Todoist)
python d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py add-task --content "Aprovar folha de pagamento" --due-string "today at 17:00" --priority 4

# Tarefa com descrição detalhada
python d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py add-task --content "Contatar fornecedor de cloud" --description "Solicitar cotação de IP dedicado" --due-string "tomorrow"
```

### 3.4 Concluir ou Reabrir Tarefa
```bash
# Marcar tarefa como concluída
python d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py close-task <TASK_ID>

# Reabrir tarefa concluída por engano
python d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py reopen-task <TASK_ID>
```

### 3.5 Listar Projetos
```bash
python d:\OpenClaw\Habilidades\Todoist\scripts\todoist_cli.py list-projects
```

---

## 🧠 4. Diretrizes Cognitivas e Heurísticas para Agentes

Ao operar tarefas no Todoist em conversas com o usuário:

1. **Confirmação Visual:** Ao criar ou fechar uma tarefa, confirme sempre o nome, prazo atribuído e status ao usuário.
2. **Prevenção de Perda de Dados:** Nunca invoque o comando `delete-task` a menos que o usuário utilize verbos explícitos de destruição ("apague", "delete", "remova permanentemente"). Para tarefas finalizadas, use sempre `close-task`.
3. **Mapeamento de Prioridades:**
   - Todoist API usa números inversos à interface:
     - `priority: 4` -> **P1** (Vermelho / Mais urgente)
     - `priority: 3` -> **P2** (Laranja / Alta)
     - `priority: 2` -> **P3** (Azul / Média)
     - `priority: 1` -> **P4** (Cinza / Normal)
4. **Interpretação Temporal em Português:** Quando o usuário disser *"lembre-me amanhã cedo"*, mapeie deterministamente para `--due-string "tomorrow at 09:00"`.
