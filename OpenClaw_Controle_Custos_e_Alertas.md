# 🛡️ Guia de Blindagem Financeira e Alertas de Cobrança

Este guia explica exatamente como garantir que você nunca receba cobranças surpresa e como ser alertado antecipadamente por e-mail sobre qualquer consumo.

---

## 1. A Regra Fundamental do Google AI Studio (Risco Zero por Padrão)

No Google AI Studio existem duas modalidades de projeto:
1. **Plano Gratuito (Free of Charge):**
   - Se o projeto onde você gerou a chave **NÃO** tem uma conta de faturamento (*Billing Account*) associada com cartão de crédito, **é impossível haver cobrança**.
   - Ao atingir o limite da cota gratuita diária (ex: 15 requisições por minuto no Flash), as chamadas simplesmente retornam o erro `429 Quota Exceeded` e são bloqueadas até o dia seguinte. O Google não cobra centavo algum.
2. **Plano Pay-as-you-go (Pago conforme o uso):**
   - Ativado apenas se você vinculou deliberadamente uma conta de faturamento do Google Cloud ao projeto.

---

## 2. Passo a Passo para Verificar se há Cartão/Faturamento Vinculado

1. Acesse o console do **Google AI Studio**:
   👉 [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)
2. Veja a tabela de chaves. Na coluna **"Plan"** (Plano):
   - Se estiver escrito **"Free tier"** (Plano gratuito), **não há cobrança configurada**.
   - Se estiver com **"Pay-as-you-go"**, o projeto está associado a uma conta de cobrança.

---

## 3. Como Criar um Alerta de Orçamento no Google Cloud (Alertas por E-mail)

Caso você possua uma conta de faturamento no Google Cloud e queira ser avisado no primeiro centavo consumido:

1. Acesse o **Google Cloud Console Billing**:
   👉 [console.cloud.google.com/billing](https://console.cloud.google.com/billing)
2. No menu lateral esquerdo, clique em **"Budgets & alerts"** (Orçamentos e alertas).
3. Clique em **"Create Budget"** (Criar orçamento):
   - **Nome:** Ex: `Alerta Gemini Tokens`
   - **Projetos:** Selecione o projeto onde a chave foi criada (ou todos).
   - **Serviços:** Pode deixar todos ou selecionar `Generative Language API`.
4. **Valor do Orçamento (*Target amount*):**
   - Defina um valor simbólico baixo (ex: **R\$ 5,00** ou **US\$ 1.00**).
5. **Configurar os Limites de Alerta (*Trigger threshold*):**
   - Alerta a **50%** do valor (ex: R\$ 2,50).
   - Alerta a **90%** do valor (ex: R\$ 4,50).
   - Alerta a **100%** do valor (ex: R\$ 5,00).
   - Marque a opção de enviar e-mails aos administradores da conta de cobrança.

---

## 4. Como Limitar a Cota Máxima Diária (Teto Rígido)

Para impedir tecnicamente que mais de um determinado número de tokens/requisições seja feito por dia:

1. Acesse a página de cotas da API no Google Cloud:
   👉 [console.cloud.google.com/apis/api/generativelanguage.googleapis.com/quotas](https://console.cloud.google.com/apis/api/generativelanguage.googleapis.com/quotas)
2. Localize a cota:
   - `GenerateContent requests per day` (Requisições por dia)
   - `GenerateContent requests per minute` (Requisições por minuto)
3. Clique em **"Edit Quota"** (Editar Cota) e defina um limite máximo (ex: 500 requisições/dia).
4. Ao atingir essa quantidade, qualquer requisição subsequente será pausada até a meia-noite (fuso UTC).

---

## 5. Limites no Próprio OpenClaw

No OpenClaw, você também pode limitar o comportamento do agente para que ele não consuma tokens em loops indesejados:
- **No arquivo `openclaw.json`:**
  - Manter canais restritos por pareamento (`dmPolicy: "pairing"`).
  - Exigir menção em grupos (`requireMention: true`).
  - Definir modelos mais econômicos como padrão (ex: `gemini-3.8-flash`).
