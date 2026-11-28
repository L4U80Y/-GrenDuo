# 🛡️ Guia Completo de Segurança do OpenClaw Gateway
**Documentação Oficial:** [docs.openclaw.ai/gateway/security](https://docs.openclaw.ai/gateway/security)

---

## 1. Princípio Fundamental e Modelo de Confiança (*Trust Model*)

> **Uma fronteira de confiança por Gateway (*One trust boundary per gateway*).**

- **Cenário Suportado:** Um único operador ou uma equipe cujos membros confiam mutuamente entre si.
- **Não Suportado:** Compartilhar o mesmo Gateway ou o mesmo Agente entre usuários hostis, adversários ou desconhecidos.
- **Regra de Ouro:** Se múltiplos usuários ou organizações não confiam totalmente entre si, **deve-se rodar um Gateway isolado por inquilino (*tenant*)**, idealmente em usuários do sistema operacional ou hosts/VPS separados.
- **Autoridade Delegada:** Qualquer pessoa autorizada a enviar mensagens para um agente com ferramentas (*tools*) herda a autoridade delegada de execução daquele agente.

---

## 2. A Postura de Defesa em 3 Níveis (*Threat Model*)

O modelo de ameaças do OpenClaw parte do princípio de que a maioria dos incidentes não são exploits exóticos, mas sim o bot fazendo exatamente o que uma mensagem maliciosa ou manipuladora pediu. A defesa segue esta ordem estrita:

```mermaid
flowchart TD
    A["1. Identidade Primeiro (Identity First)"] -->|Quem pode falar com o bot?| B["2. Escopo em Seguida (Scope Next)"]
    B -->|Onde o bot pode agir? Quais ferramentas possui?| C["3. Modelo por Último (Model Last)"]
    C -->|Presuma que a IA pode sofrer prompt injection; limite o raio de impacto| D["Ambiente Protegido"]
```

1. **Identidade Primeiro:** Decidir rigidamente quem pode enviar mensagens (pareamento por código no primeiro contato, listas de permissão / *allowlists*).
2. **Escopo em Seguida:** Limitar onde o bot atua (em grupos, responder apenas se mencionado; restringir ferramentas; ativar *sandboxing* em Docker/Podman).
3. **Modelo por Último:** Assumir que o modelo de linguagem (LLM) pode ser manipulado (*prompt injection*); a arquitetura deve garantir que, mesmo manipulado, o raio de destruição (*blast radius*) seja contido pelas travas de sistema.

---

## 3. Padrões Seguros de Fábrica (*Safe Defaults*)

Ao instalar normalmente no host:
- **Rede Local Restrita:** O Gateway faz bind apenas em *loopback* (`127.0.0.1`), sem portas expostas externamente.
- **Pareamento em Mensagens Privadas (DM):** Um remetente desconhecido recebe um código de pareamento (*pairing code*) e o bot não processa nenhuma ação até que o operador aprove.
- **Grupos com Restrição de Menção:** Em grupos autorizados, o bot só processa interações caso seja explicitamente mencionado (`requireMention: true`).
- **Bloqueio de Ferramentas Críticas:** Usuários não-proprietários não podem invocar ferramentas como `cron` ou ferramentas de controle do `gateway`, independentemente da configuração.

---

## 4. O Comando de Auditoria: `openclaw security audit`

O OpenClaw inclui um motor nativo de auditoria de segurança da sua configuração:

```bash
# Executa a auditoria padrão
openclaw security audit

# Faz uma auditoria profunda (tenta probe ativo no Gateway)
openclaw security audit --deep

# Aplica correções seguras automaticamente
openclaw security audit --fix

# Saída estruturada em JSON (ideal para CI/CD)
openclaw security audit --json
```

### O que o `--fix` corrige com segurança:
- Transforma políticas de grupos "abertas" em *allowlists*.
- Restringe permissões de arquivos de configuração e chaves (`600` para arquivos, `700` para diretórios; no Windows, realiza redefinição de ACLs).

### Ordem de Prioridade na Correção de Descobertas (*Triaging*):
1. **Salas/DMs "Abertas" com ferramentas ativas:** Trancar primeiro os canais com *pairing* e listas de permissão.
2. **Exposição pública de rede:** Corrigir imediatamente binds em `0.0.0.0`, portas públicas ou túneis sem autenticação por token forte.
3. **Controle de navegador remoto:** Tratar sessões de navegador/CDP remoto com o mesmo rigor de acesso de operador.
4. **Permissões em disco:** Proteger arquivos de credenciais, logs e histórico de transcrições.
5. **Plugins e Skills:** Carregar apenas extensões verificadas e confiáveis.
6. **Escolha de Modelo:** Utilizar modelos recentes e instruídos contra injeção quando ferramentas do sistema estiverem ativas.

---

## 5. Configuração Básica Endurecida (*Hardened Baseline*)

Para uma instalação altamente segura e restrita, a documentação recomenda a seguinte estrutura de configuração (exemplo em `openclaw.json` / formato JSON5):

```json5
{
  gateway: {
    mode: "local",
    bind: "loopback",
    auth: { mode: "token", token: "SUBSTITUA_POR_UM_TOKEN_LONGO_E_ALEATORIO" },
  },
  session: {
    dmScope: "per-channel-peer", // Isola as sessões de cada usuário
  },
  tools: {
    profile: "messaging",
    deny: [
      "group:automation",
      "group:runtime",
      "group:fs",
      "sessions_spawn",
      "sessions_send"
    ],
    fs: { workspaceOnly: true },
    exec: { security: "deny", ask: "always" },
    elevated: { enabled: false },
    sessions: { visibility: "agent" },
    agentToAgent: { enabled: false },
  },
  channels: {
    whatsapp: {
      dmPolicy: "pairing",
      groups: { "*": { requireMention: true } }
    },
  },
}
```

---

## 6. Pilares Específicos de Segurança

### A. Controle de Acesso e Isolamento de DMs
- **Políticas de DM:** `pairing` (exige código de aprovação), `allowlist` (apenas contatos listados), `disabled` ou `open` (não recomendado se houver ferramentas ativas).
- **Isolamento de Sessão:** No modo multi-usuário (`dmScope: "per-channel-peer"`), o histórico e o contexto de um interlocutor nunca vazam para a conversa de outro.

### B. Injeção de Prompt (*Prompt Injection*)
- Conteúdos externos (páginas web, e-mails, arquivos recebidos) são envelopados como dados não-confiáveis (*untrusted-input wrapping*).
- O contexto de mensagens anteriores em grupos pode influenciar o modelo, motivo pelo qual a visibilidade do contexto deve ser controlada (`contextVisibility`).

### C. Permissões de Ferramentas e Sandboxing
- **Sandboxing:** Isolamento de execução de comandos em contêineres Docker, Podman, SSH ou Crabbox.
- **Exec Approvals:** Política de aprovação manual (*ask: always*) para comandos críticos de terminal (`system.run`).

### D. Riscos no Controle do Navegador (*Browser Control*)
- Navegadores com automação possuem alto risco de **SSRF (Server-Side Request Forgery)**.
- O OpenClaw aplica uma política rígida de SSRF por padrão, bloqueando requisições do navegador para endereços IP locais (metadados de cloud, IPs privados `10.x`, `192.168.x`, `127.0.0.1`).

### E. Resposta a Incidentes (*Incident Response*)
Em caso de suspeita de comprometimento:
1. **Conter (*Contain*):** Interromper o processo do Gateway e desparear nós remotos.
2. **Rotacionar (*Rotate*):** Revogar e trocar imediatamente tokens de API, chaves de provedores de IA e senhas de canais.
3. **Auditar (*Audit*):** Inspecionar logs de execução e transcrições de conversas.
4. **Coleta de Evidências:** Reunir diagnósticos estruturados antes de reiniciar o ambiente.
