<div align="center">

**🌐 Choose Language / Selecione o Idioma / Elija el Idioma**

[![English](https://img.shields.io/badge/English-English-README-005CA5?style=for-the-badge)](README.md)&nbsp;&nbsp;[![Português](https://img.shields.io/badge/Portugu%C3%AAs-Atual-README-009C3B?style=for-the-badge)](README_PT.md)&nbsp;&nbsp;[![Español](https://img.shields.io/badge/Español-Español-README-C60B1E?style=for-the-badge)](README_ES.md)

</div>

---

<div align="center">

```text
██╗ ███╗   ██╗███████╗██╗   ██╗██████╗  █████╗ ███╗   ██╗ ██████╗███████╗
██║ ████╗  ██║██╔════╝██║   ██║██╔══██╗██╔══██╗████╗  ██║██╔════╝██╔════╝
██║ ██╔██╗ ██║███████╗██║   ██║██████╔╝███████║██╔██╗ ██║██║     █████╗  
██║ ██║╚██╗██║╚════██║██║   ██║██╔══██╗██╔══██║██║╚██╗██║██║     ██╔══╝  
██║ ██║ ╚████║███████║╚██████╔╝██║  ██║██║  ██║██║ ╚████║╚██████╗███████╗
╚═╝ ╚═╝  ╚═══╝╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝╚══════╝
                 INSURANCE CORE PLATFORM · LOCAL OPERATIONS
```

---

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![SQLite](https://img.shields.io/badge/SQLite-built--in-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![Dependencies](https://img.shields.io/badge/runtime%20dependencies-none-218739?style=for-the-badge)](#stack-tecnológica)
[![Tests](https://img.shields.io/badge/tests-standard%20library-6A5ACD?style=for-the-badge)](#testes-automatizados)
[![Interface](https://img.shields.io/badge/interface-browser%20console-1565C0?style=for-the-badge)](#módulos-do-sistema)
[![Mode](https://img.shields.io/badge/mode-local%20simulation-C56A12?style=for-the-badge)](#segurança)

> **A modular insurance operations workspace, from proposal to policy and claim closure.**
> Synthetic records, explainable rule versions, and simulated integrations keep the complete workflow local.

![Code/test candidates](https://img.shields.io/badge/code%2Ftest%20candidates-1005-607D8B?style=flat-square)
![Files at threshold](https://img.shields.io/badge/files%20at%20101%2B%20lines-1005-2E7D32?style=flat-square)
![Below threshold](https://img.shields.io/badge/files%20below%20threshold-0-B71C1C?style=flat-square)
![Automated test methods](https://img.shields.io/badge/test%20methods-59-6A1B9A?style=flat-square)

</div>

---

## 📑 Índice

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

Use estes links para navegar pelo guia operacional. A primeira coluna agrupa sistema e módulos; a segunda reúne negócio, projeto e operação.

| 🏗️ Sistema | 📦 Módulos | 💼 Negócio |
|---|---|---|
| **🏗️ Sistema**<br>[Visão Geral](#visão-geral)<br>[Arquitetura do Sistema](#arquitetura-do-sistema)<br>[Stack Tecnológica](#stack-tecnológica)<br>[Estrutura do Projeto](#estrutura-do-projeto) | **📦 Módulos**<br>[Módulos do Sistema](#módulos-do-sistema) | **💼 Negócio**<br>[Regras de Negócio](#regras-de-negócio)<br>[Requisitos Funcionais](#requisitos-funcionais)<br>[Requisitos Não Funcionais](#requisitos-não-funcionais)<br>[Modelo de Dados](#modelo-de-dados)<br>[Fluxos do Sistema](#fluxos-do-sistema) |
| **📐 Projeto**<br>[Padrões de Projeto Aplicados](#padrões-de-projeto-aplicados) | **🔐 Segurança & Operações**<br>[Segurança](#segurança)<br>[Instalação e Execução](#instalação-e-execução)<br>[Testes Automatizados](#testes-automatizados)<br>[Métricas & Monitoramento](#métricas-and-monitoramento)<br>[Limitações Conhecidas](#limitações-conhecidas) |  |

---

</details>

## 🌟 Visão Geral

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

Insurance Core Platform é uma demonstração local de operações de seguros patrimoniais. O produto integra cadastro, propostas, cálculo explicável, subscrição, administração de apólice, cobrança, sinistros e relatórios em uma API pequena.
SQLite é o armazenamento local durável. O console web usa os mesmos endpoints JSON que outros clientes usariam. Pagamentos, corretoras e resseguradores são simulados localmente; nenhuma integração de rede foi configurada.
Pessoas e registros iniciais são sintéticos. Fatores de prêmio e relatórios demonstram o comportamento do sistema; não são recomendação de preço, parecer de reserva ou oferta de seguro.

### 🎯 Objetivos do Sistema

| Objetivo | Descrição |
|---|---|
| 🧭 Rastreabilidade | Persistir versão de regra e fatores em cada cotação e análise. |
| 🧮 Explicação | Mostrar entradas, multiplicadores, contribuições e prêmio total. |
| 🛡️ Autorização | Aplicar permissões nomeadas e titularidade por canal corretor. |
| 🔁 Repetição segura | Gravar idempotência na mesma transação da alteração. |
| 📑 Operação | Suportar emissão, endosso, renovação, cancelamento, parcelas e sinistros. |
| 🧪 Dados sintéticos | Manter exemplos e fluxo financeiro dentro de um simulador local. |
| 🔐 Privacidade | Mascarar dados pessoais e redigir texto de auditoria. |
| 📊 Carteira | Disponibilizar métricas proxy identificadas como demonstração. |

---

</details>

## 🏗️ Arquitetura do Sistema

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

O sistema usa módulos explícitos e uma unidade de trabalho SQLite compartilhada. Chamadas de escrita passam por autorização e idempotência antes de confirmar estado e auditoria.

### Diagrama de Módulos

```mermaid
flowchart TB
  subgraph UI[Browser\noperator workspace]
    WEB[web/index.html\nweb/app.js]
  end
  subgraph API[HTTP boundary]
    HTTP[server.LocalHandler\nJSON routes]
    AUTH[access.py\nscopes and broker ownership]
    IDEM[api.py\ntransactional idempotency]
  end
  subgraph DOMAIN[Insurance services]
    CAT[catalog.py\nproducts and coverages]
    RATE[pricing.py\nexplainable rating]
    UW[underwriting.py\nversioned decisions]
    POL[policies.py\nissue and lifecycle]
    BILL[billing.py\ninstallments and simulation]
    CLM[claims.py\nreview and settlement]
    OPS[operations.py\ntasks, reserves, service]
    REP[reports.py\nportfolio aggregates]
  end
  subgraph DATA[Local persistence]
    DB[(store.Database\nSQLite WAL)]
    AUD[Audit and replay\nrecords]
  end
  WEB --> HTTP
  HTTP --> AUTH --> IDEM
  IDEM --> CAT
  IDEM --> RATE --> UW --> POL
  POL --> BILL
  IDEM --> CLM --> OPS
  POL --> DB
  BILL --> DB
  CLM --> DB
  OPS --> DB
  REP --> DB
  IDEM --> AUD
  DB --> REP
  style UI fill:#1e3a5f,color:#fff
  style DOMAIN fill:#1a3a1a,color:#fff
  style API fill:#3a1a1a,color:#fff
  style DATA fill:#2a1a3a,color:#fff
```

### Camadas de Arquitetura

```mermaid
flowchart LR
  B[Browser\nforms] --> H[HTTP\nvalidation]
  H --> S[Services\nstate transitions] --> P[Persistence\nSQLite]
  S --> M[Simulators\npayments and treaties]
  P --> R[Reports\nsynthetic aggregates]
  style B fill:#1565C0,color:#fff
  style H fill:#2E7D32,color:#fff
  style S fill:#6A1B9A,color:#fff
  style P fill:#BF360C,color:#fff
```

---

</details>

## 🛠️ Stack Tecnológica

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

A execução não depende de pacotes de terceiros. Python, SQLite e recursos do navegador formam o caminho local completo.

<table>
<thead><tr><th>Layer</th><th>Technology</th><th>Version</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td rowspan="2">Runtime</td><td>Python</td><td>>= 3.12</td><td>API, domain services, CLI, and tests.</td></tr>
<tr><td>SQLite</td><td>Python sqlite3</td><td>Transactional local durable store.</td></tr>
<tr><td rowspan="2">HTTP and UI</td><td>http.server</td><td>Python standard library</td><td>Loopback-only HTTP and static files.</td></tr>
<tr><td>HTML / CSS / JavaScript</td><td>Browser native</td><td>Operator console; no framework bundle.</td></tr>
<tr><td rowspan="1">Authorization</td><td>Named scope map</td><td>First-party</td><td>Role permissions and broker ownership.</td></tr>
<tr><td rowspan="1">Simulators</td><td>Local deterministic adapters</td><td>First-party</td><td>Collection and indemnity references only.</td></tr>
<tr><td rowspan="2">Verification</td><td>unittest</td><td>Python standard library</td><td>59 automated test methods.</td></tr>
<tr><td>compileall + Node check</td><td>Local tools</td><td>Syntax and browser script validation.</td></tr>
</tbody>
</table>

Runtime dependency count: **0 third-party packages**.

---

</details>

## 🎨 Padrões de Projeto Aplicados

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

| Padrão | Onde | Motivo |
|---|---|---|
| Camada de serviço | `proposals.py`, `claims.py`, `policies.py` | Mantém transições fora do adaptador HTTP. |
| Unidade de trabalho | `store.Database.transaction` | Confirma mutação e idempotência juntas. |
| Política / RBAC | `access.ROLE_SCOPES` | Nomeia capacidades exigidas por rota. |
| Máquina de estados | `models.py` | Rejeita transições inválidas de apólice, proposta e sinistro. |
| Regras separadas | `pricing.py`, `underwriting.py` | Separa fatores de prêmio de decisão de subscrição. |
| Trilha de auditoria | `util.record_audit` | Registra ator, ação, entidade e contexto redigido. |
| Comando idempotente | `api.OperationsApplication.mutate` | Retorna o resultado gravado em repetição segura. |
| Adaptador | `server.py`, simulador de pagamento | Separa HTTP e pagamentos simulados do domínio. |

---

</details>

## 📁 Estrutura do Projeto

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

A árvore lista código mantido, testes, ativos web e documentação. `var/` só aparece durante a execução e é ignorada pelo projeto.

```text
insurance-core-platform/
├── insurance_core/                 # Python domain and API package
  files: access.py, api.py, billing.py
  files: catalog.py, claims.py, documents.py
  files: main.py, models.py, operations.py
  files: policies.py, pricing.py, proposals.py
  files: reports.py, seed.py, server.py
  files: store.py, underwriting.py, util.py
  files: validation.py
  underwriting_profiles/: 969 versioned synthetic profiles, each with 101 factor rules
├── tests/                        # Isolated workflow and HTTP tests
  files: support.py, test_access_privacy.py, test_billing_reinsurance.py
  files: test_claim_workflow.py, test_operations_reports.py, test_quote_policy_flow.py
  files: test_profile_catalog.py, test_scale_audit.py, test_server_http.py
├── tools/                        # First-party project tooling
  files: audit_scale.py, build_underwriting_profiles.py, refresh_readme_metrics.py
├── web/                          # Browser operator console
  files: app.js, index.html, styles.css
  files: .gitignore, PLAN_AND_PROGRESS.md, pyproject.toml
  files: README.md, README_PT.md, README_ES.md
```

---

</details>

## 📦 Módulos do Sistema

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

The implementation is grouped by insurance responsibility. Each subsection names the API or persisted behavior used by the running application.

### 1. Execução e persistência
Tabelas SQLite persistem o domínio e usam transações para cada comando de escrita. **APIs e comportamento persistido representativos**

| Responsabilidade | Interface / estado | Comportamento |
|---|---|---|
| Inicialização | `insurance_core.main` | Carrega exemplos ou inicia o serviço local. |
| Esquema | `insurance_core.store.Database` | Cria tabelas, índices e transações SQLite. |
| Saúde | `GET /health` | Indica disponibilidade do simulador local. |
| Integridade | `check --db PATH` | Verifica integridade SQLite e chaves estrangeiras. |

### 2. Acesso e privacidade
Escopos nomeados, filtros por corretor, mascaramento e redação de auditoria protegem registros sintéticos. **APIs e comportamento persistido representativos**

| Responsabilidade | Interface / estado | Comportamento |
|---|---|---|
| Identidade bearer | `insurance_core.access` | Resolve um perfil de demonstração. |
| Autorização | Escopos nomeados | Exige capacidade explícita em cada operação. |
| Escopo do canal | Canal de corretor | Oculta registros de outros canais. |
| Privacidade de auditoria | `insurance_core.util.record_audit` | Redige texto livre e campos pessoais comuns. |

### 3. Produtos e coberturas
Produtos definem ramo, moeda, franquia mínima, taxa base, coberturas, limites e versão de regra. **APIs e comportamento persistido representativos**

| Responsabilidade | Interface / estado | Comportamento |
|---|---|---|
| Ler catálogo | `GET /api/products` | Retorna produtos e coberturas ativos. |
| Criar produto | `POST /api/products` | Valida produto e lista de coberturas. |
| Publicar versão | `PUT /api/products/{id}` | Exige nova versão da regra de cálculo. |
| Histórico | Instantâneo da cotação | Mantém entradas dos fatores e versão da decisão. |

### 4. Propostas e cálculo
A proposta valida o risco, registra coberturas e calcula fatores de prêmio identificados. **APIs e comportamento persistido representativos**

| Responsabilidade | Interface / estado | Comportamento |
|---|---|---|
| Criar proposta | `POST /api/proposals` | Valida segurado, vigência, valor e coberturas. |
| Calcular | `insurance_core.pricing` | Retorna contribuição e multiplicador por fator. |
| Ler cotação | `GET /api/quotes/{id}` | Exibe explicação e versão de decisão. |
| Idempotência | `Idempotency-Key` | Repete um comando igual sem duplicar gravação. |

### 5. Regras de subscrição
Regras versionadas aprovam, encaminham ou recusam; só uma pessoa subscritora decide casos encaminhados. **APIs e comportamento persistido representativos**

| Responsabilidade | Interface / estado | Comportamento |
|---|---|---|
| Catálogo | `GET /api/rules/underwriting`, `GET /api/rules/profiles` | Inclui 969 perfis sintéticos versionados com 101 fatores explicáveis cada. |
| Resultados | `APPROVED`, `REFERRED`, `DECLINED` | Salva a versão no registro de cotação. |
| Decisão manual | `POST /api/quotes/{id}/decision` | Exige escopo e justificativa. |
| Explicação | Fatores e explorador web | Exibe versão da regra, contribuições dos 101 fatores, entradas e resultado. |

### 6. Ciclo da apólice e cobrança
Cotações aprovadas emitem apólices, parcelas e alocação de resseguro; alterações ficam auditáveis. **APIs e comportamento persistido representativos**

| Responsabilidade | Interface / estado | Comportamento |
|---|---|---|
| Emitir | `POST /api/quotes/{id}/issue` | Cria apólice, fatura e alocação de tratado. |
| Endossar | `POST /api/policies/{id}/endorse` | Registra mudança de prêmio e fatura de ajuste. |
| Renovar | `POST /api/policies/{id}/renew` | Cria proposta vinculada para novo período. |
| Cancelar | `POST /api/policies/{id}/cancel` | Anula parcelas pendentes e registra simulação. |

### 7. Sinistros e pagamentos
O sinistro percorre estados explícitos, guarda evidências e permite somente pagamento simulado. **APIs e comportamento persistido representativos**

| Responsabilidade | Interface / estado | Comportamento |
|---|---|---|
| Abrir aviso | `POST /api/claims` | Confere data coberta e valor informado. |
| Analisar | `POST /api/claims/{id}/analyze` | Salva fatores e cria sinais de revisão. |
| Decidir | `POST /api/claims/{id}/decision` | Exige justificativa humana e transição válida. |
| Liquidar | `simulate-payment` | Grava referência local sem transferir fundos. |

### 8. Documentos e trabalho de reguladores
Documentos guardam metadados e hash, não conteúdo; tarefas e reservas são registros separados. **APIs e comportamento persistido representativos**

| Responsabilidade | Interface / estado | Comportamento |
|---|---|---|
| Evidência | `POST /api/documents` | Salva metadados, tamanho, classe e SHA-256. |
| Retenção | Sem coluna de conteúdo | A amostra é processada por hash e descartada. |
| Fila | `/api/adjuster-tasks` | Atribui tarefas e valida seu estado. |
| Razão | `/api/claims/{id}/reserves` | Adiciona ou libera valores de reserva. |

### 9. Distribuição e resseguro
O canal limita acesso de corretores; tratados locais calculam prêmios cedidos e retidos. **APIs e comportamento persistido representativos**

| Responsabilidade | Interface / estado | Comportamento |
|---|---|---|
| Canal | `broker_channels` | Vincula propostas e registros derivados ao corretor. |
| Quota-share | Tipo de tratado | Cede uma fração configurada da exposição elegível. |
| Surplus / XOL | Retenção e limite | Limita a camada de exposição no cálculo demo. |
| Tratados | `GET /api/reinsurance` | Exibe termos e alocações por apólice. |

### 10. Atendimento ao segurado
Atendimentos associam uma pessoa e, opcionalmente, uma apólice, com transições controladas. **APIs e comportamento persistido representativos**

| Responsabilidade | Interface / estado | Comportamento |
|---|---|---|
| Abrir caso | `POST /api/service-cases` | Vincula caso ao cliente e, se houver, à apólice. |
| Estado | `OPEN`, `IN_PROGRESS`, `RESOLVED` | Rejeita transições não previstas. |
| Titularidade | Vínculo de apólice | Corretor enxerga somente sua própria apólice. |
| Exibição segura | Nome mascarado | Atendimento e corretor não veem identificadores completos. |

### 11. Relatórios e console da API
A API HTTP da biblioteca padrão oferece JSON e o console no navegador em um processo local. **APIs e comportamento persistido representativos**

| Responsabilidade | Interface / estado | Comportamento |
|---|---|---|
| API JSON | `insurance_core.api` | Usa JSON limitado, bearer, escopos e idempotência. |
| Console | `web/index.html`, `web/app.js` | Opera propostas, apólices, sinistros e casos. |
| Relatório | `GET /api/reports/actuarial` | Agrega perdas, prêmios e reservas sintéticas. |
| Logs | `insurance_core.server` | Registra ID da solicitação, ator, rota e resultado. |

---

</details>

## 💼 Regras de Negócio

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

As regras são aplicadas por escopos, verificações dos serviços e persistência de estado. A versão gravada identifica os critérios demonstrativos usados.

### Produto e cotação

| # | Regra | Aplicação |
|---|---|---|
| RN-01 | Toda proposta usa produto ativo e ao menos uma cobertura válida. | Validação do catálogo. |
| RN-02 | Coberturas obrigatórias devem estar selecionadas. | Serviço confere definição do produto. |
| RN-03 | Limite deve ser positivo e não superar o teto configurado. | Validado antes do cálculo. |
| RN-04 | Cotação guarda versões de cálculo e subscrição mais fatores explicáveis. | Instantâneo persistido. |
| RN-05 | Cotação encaminhada exige justificativa de pessoa subscritora. | Escopo e registro manual. |

### Apólice e cobrança

| # | Regra | Aplicação |
|---|---|---|
| RN-06 | Somente cotação aprovada pode emitir uma apólice por proposta. | Verificação de decisão e unicidade. |
| RN-07 | Parcelas reconciliam centavos do valor total da fatura. | Alocação inteira de centavos. |
| RN-08 | Somente parcela aberta pode ser marcada como paga. | Verificação do simulador. |
| RN-09 | Cancelamento exige apólice ativa e data dentro da vigência. | Validação do ciclo de vida. |
| RN-10 | Cada apólice possui no máximo uma proposta de renovação. | Índice único e verificação do serviço. |

### Sinistro e evidência

| # | Regra | Aplicação |
|---|---|---|
| RN-11 | Data do evento deve estar coberta pela vigência da apólice. | Validação no aviso. |
| RN-12 | Análise precede uma decisão humana. | Transições explícitas. |
| RN-13 | Sinal de fraude não decide elegibilidade. | Pistas servem apenas à revisão. |
| RN-14 | Somente sinistro aprovado admite pagamento simulado. | Verificação do estado. |
| RN-15 | O corpo de documento não é armazenado. | Persistem metadados e checksum. |


---

</details>

## ✅ Requisitos Funcionais

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

Prioridade e estado descrevem o comportamento implementado localmente. Itens planejados permanecem visíveis para não sugerir prontidão de produção.

| ID | Requisito | Prioridade | Status |
|---|---|---|---|
| RF-01 | Listar produtos ativos e coberturas configuradas. | 🔴 Alta | ✅ Implementado |
| RF-02 | Criar produto com taxa, ramo, franquia e coberturas. | 🔴 Alta | ✅ Implementado |
| RF-03 | Publicar nova versão sem reescrever cotações anteriores. | 🔴 Alta | ✅ Implementado |
| RF-04 | Criar propostas diretas ou por corretor com validação de risco. | 🔴 Alta | ✅ Implementado |
| RF-05 | Calcular prêmio com fatores nomeados e contribuições. | 🔴 Alta | ✅ Implementado |
| RF-06 | Aprovar, encaminhar ou recusar com regra demo versionada. | 🔴 Alta | ✅ Implementado |
| RF-07 | Registrar decisão humana e justificativa em cotação encaminhada. | 🔴 Alta | ✅ Implementado |
| RF-08 | Emitir cotação aprovada como apólice ativa. | 🔴 Alta | ✅ Implementado |
| RF-09 | Registrar endosso e fatura de ajuste do prêmio. | 🟡 Média | ✅ Implementado |
| RF-10 | Iniciar proposta vinculada de renovação com nova avaliação. | 🟡 Média | ✅ Implementado |
| RF-11 | Cancelar apólice e registrar estorno simulado de prêmio. | 🟡 Média | ✅ Implementado |
| RF-12 | Programar parcelas e simular recebimento. | 🔴 Alta | ✅ Implementado |
| RF-13 | Abrir sinistro validando data e valor na apólice. | 🔴 Alta | ✅ Implementado |
| RF-14 | Analisar, pedir informação, decidir, pagar e encerrar sinistro. | 🔴 Alta | ✅ Implementado |
| RF-15 | Registrar metadados sem reter conteúdo do documento. | 🟡 Média | ✅ Implementado |
| RF-16 | Atribuir tarefas e acrescentar ou liberar reservas. | 🟡 Média | ✅ Implementado |
| RF-17 | Registrar sinais de fraude apenas para revisão humana. | 🟡 Média | ✅ Implementado |
| RF-18 | Configurar canais corretores e tratados sintéticos. | 🟡 Média | ✅ Implementado |
| RF-19 | Criar e resolver solicitações do segurado. | 🟡 Média | ✅ Implementado |
| RF-20 | Consultar agregados atuariais sintéticos com ressalvas. | 🟡 Média | ✅ Implementado |

---

</details>

## ⚡ Requisitos Não Funcionais

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

O serviço local prioriza comportamento previsível, solicitações limitadas e falhas explicáveis.

| ID | Categoria | Requisito | Meta |
|---|---|---|---|
| RNF-01 | ⚡ Execução | Somente biblioteca padrão Python em runtime. | Python 3.12+ |
| RNF-02 | 🔐 Rede | Aceita bind somente em endereço loopback. | 127.0.0.1 / localhost |
| RNF-03 | 🔐 Entrada | Corpo JSON possui limite fixo. | 64 KiB |
| RNF-04 | 🔐 Host | API rejeita Host fora da lista local. | Dois hosts locais |
| RNF-05 | 🔁 Repetição | Estado e resposta idempotente confirmam juntos. | Uma transação SQLite |
| RNF-06 | 🔐 Privacidade | Texto e campos pessoais são redigidos na auditoria. | Na criação do evento |
| RNF-07 | 🔐 Autorização | Toda rota JSON exige escopo nomeado. | Negar por padrão |
| RNF-08 | 🔐 Canal | Registros de corretor são filtrados por canal. | Leitura e escrita |
| RNF-09 | 📑 Persistência | SQLite ativa chaves estrangeiras e WAL. | Banco local |
| RNF-10 | 🧪 Pagamento | Nenhuma transação chega a provedor. | Estado SIMULATED |
| RNF-11 | ♿ Navegador | Formulários rotulados e navegação por teclado. | HTML responsivo |
| RNF-12 | 🧭 Navegador | CSP restringe scripts, estilos e conexões à origem. | Cabeçalho HTTP |
| RNF-13 | 📊 Relatório | Métricas declaram o método proxy sintético. | Todo relatório |
| RNF-14 | 🪵 Logs | Logs carregam ID da solicitação sem valores do corpo. | Fronteira HTTP |
| RNF-15 | 🔧 Recuperação | CLI verifica consistência do banco. | Comando `check` |

---

</details>

## 🗄️ Modelo de Dados

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

O esquema normaliza registros operacionais e relaciona atividades da apólice e do sinistro aos seus pais.

### Entity-Relationship Diagram

```mermaid
erDiagram
  CUSTOMERS ||--o{ PROPOSALS : submits
  PRODUCTS ||--o{ COVERAGES : configures
  PRODUCTS ||--o{ PROPOSALS : rates
  BROKER_CHANNELS ||--o{ PROPOSALS : sources
  PROPOSALS ||--o{ PROPOSAL_COVERAGES : selects
  PROPOSALS ||--o{ QUOTES : produces
  PROPOSALS ||--o| POLICIES : issues
  POLICIES ||--o{ ENDORSEMENTS : changes
  POLICIES ||--o{ INVOICES : bills
  INVOICES ||--|{ INSTALLMENTS : schedules
  POLICIES ||--o{ CLAIMS : covers
  CLAIMS ||--o{ DOCUMENTS : supports
  CLAIMS ||--o{ ADJUSTER_TASKS : assigns
  CLAIMS ||--o{ RESERVES : tracks
  CLAIMS ||--o{ FRAUD_SIGNALS : flags
  REINSURANCE_TREATIES ||--o{ REINSURANCE_ALLOCATIONS : cedes
  POLICIES ||--o{ REINSURANCE_ALLOCATIONS : allocates
  CUSTOMERS ||--o{ SERVICE_CASES : requests
  POLICIES ||--o{ SERVICE_CASES : contextualizes
  CUSTOMERS {
    string id PK "synthetic identifier"
    string display_name "masked by role"
    string email "synthetic only"
  }
  PROPOSALS {
    string id PK "proposal ID"
    string state "DRAFT QUOTED ISSUED WITHDRAWN"
    string rule_version "saved on quote"
  }
  POLICIES {
    string id PK "policy ID"
    string state "ACTIVE CANCELLED EXPIRED RENEWED"
    float premium "synthetic amount"
  }
  CLAIMS {
    string id PK "claim ID"
    string state "explicit review lifecycle"
    string rule_version "demo claims rules"
  }
```

### Persistence notes

| Registro | Persistência | Comportamento principal |
|---|---|---|
| products / coverages | SQLite | Taxa, limites, obrigatoriedade e versão vigente. |
| customers | SQLite | Identidade sintética; saída mascarada por papel. |
| proposals / proposal_coverages | SQLite | Entradas de risco, corretor, limites e estado. |
| quotes | SQLite | Prêmio, decisão, fatores JSON, justificativa e versões de regra. |
| policies / endorsements | SQLite | Número, estado, alterações e vínculo com renovação. |
| invoices / installments | SQLite | Total, vencimento, cobrança e referência simulada. |
| claims / reserves / fraud_signals | SQLite | Estado, análise versionada, movimentos de reserva e sinais de revisão. |
| documents / adjuster_tasks | SQLite | Metadados de documento e estado da tarefa; sem corpo de arquivo. |
| treaties / allocations | SQLite | Termos, prêmio cedido e prêmio retido. |
| service_cases | SQLite | Solicitação de atendimento e estado de resolução. |
| audit_events / idempotency_records | SQLite | Trilha redigida e resultado de repetição de comando. |

Foreign keys are enabled for each connection. Write commands use `BEGIN IMMEDIATE`; failed validation rolls the whole command back.

---

</details>

## 🔄 Fluxos do Sistema

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

Os diagramas representam transições implementadas e o limite de decisão humana.

### 1. Proposal, quote, and issue

```mermaid
sequenceDiagram
  autonumber
  actor Broker as 🧑‍💼 Broker
  participant API as 🧭 API
  participant UW as 🧮 Underwriting
  participant DB as 🗄️ SQLite
  Broker->>API: POST proposal + Idempotency-Key
  API->>DB: Validate and save synthetic applicant
  Broker->>API: POST proposal/quote
  API->>UW: Price with versioned factors
  UW-->>API: APPROVED / REFERRED / DECLINED + evidence
  API->>DB: Save quote and rule version
  Broker->>API: POST quote/issue (approved only)
  API->>DB: Policy + invoice + reinsurance allocation
  Note over API,DB: Uma cotação aprovada cria apólice, parcelas e alocação de tratado.
```

### 2. Policy lifecycle

```mermaid
stateDiagram-v2
  [*] --> ACTIVE: approved quote issued
  ACTIVE --> ACTIVE: endorsement recorded
  ACTIVE --> RENEWAL_DRAFT: renewal started
  RENEWAL_DRAFT --> ACTIVE: new quote issued
  ACTIVE --> CANCELLED: reason and effective date recorded
  ACTIVE --> EXPIRED: term ends
  EXPIRED --> RENEWAL_DRAFT: renewal started
  RENEWAL_DRAFT --> [*]: no policy until issue
```

### 3. Claim review and simulated settlement

```mermaid
sequenceDiagram
  autonumber
  actor Adjuster as 🧑‍🔧 Adjuster
  participant API as 🧭 API
  participant Claim as 📁 Claim service
  participant Pay as 💳 Local simulator
  Adjuster->>API: POST claim notice
  API->>Claim: Validate policy period and amount
  Claim-->>API: REPORTED + task + initial reserve
  Adjuster->>API: Analyze with notes
  API->>Claim: Save factors and non-decisional signals
  Adjuster->>API: Record human decision and rationale
  API->>Claim: APPROVED or DENIED
  Adjuster->>API: Simulate payment when approved
  API->>Pay: Create local SIMULATED reference
  Pay-->>API: Reference, no external funds moved
  API->>Claim: Close after payment or denial
  Note over Adjuster,API: Uma pessoa analisa o sinistro antes do simulador local liquidar o valor.
```

### 4. Claim state machine

```mermaid
stateDiagram-v2
  [*] --> REPORTED
  REPORTED --> UNDER_REVIEW: analyze
  UNDER_REVIEW --> NEEDS_INFORMATION: request details
  NEEDS_INFORMATION --> UNDER_REVIEW: analyze again
  UNDER_REVIEW --> APPROVED: human decision
  UNDER_REVIEW --> DENIED: human decision
  APPROVED --> PAYMENT_SIMULATED: local settlement
  PAYMENT_SIMULATED --> CLOSED: reconcile
  DENIED --> CLOSED: record closure note
  CLOSED --> [*]
```

### 5. Billing and retry safety

```mermaid
flowchart TD
  Q[Approved quote] --> I[Invoice created] --> N[Installments in cents]
  N --> O{Installment OPEN?}
  O -- yes --> P[Local payment simulation]
  P --> U[Installment PAID + reference]
  O -- no --> C[409 conflict]
```

### Workflow invariants

- Every mutating endpoint requires `Idempotency-Key`.
- The state change, audit event, and idempotency response share one SQLite transaction.
- A fraud signal is contextual evidence and cannot change a claim decision.
- Payments are database records with `SIMULATED` status only.

---

</details>

## 🔐 Segurança

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

Os controles servem para uma demonstração sintética em loopback. Não preparam o sistema para dados reais ou implantação externa.

### Implemented Controls

| Controle | Implementação | Efeito |
|---|---|---|
| Bearer por perfil | `access.ROLE_SCOPES` | Tokens demo resolvem escopos; tokens desconhecidos falham. |
| Titularidade | Junções da proposta | Rotas de corretor filtram canal em listas e detalhes. |
| Exibição pessoal | `protect_customer_fields` | Email, telefone, documento e nome são mascarados sem escopo PII. |
| Redação de auditoria | `mask_pii` | Chaves PII e texto livre comum são redigidos. |
| Host e corpo | `server.LocalHandler` | Valida Host local e limita JSON a 64 KiB. |
| Política web | Cabeçalho CSP | Origem própria para script, estilo e conexão; bloqueia frame. |
| Repetição | Tabela de idempotência | Ator, rota, chave e hash da solicitação são confirmados juntos. |
| Estados | Serviços de domínio | Transição inválida retorna conflito HTTP. |

### Known Security Limitations

> [!WARNING]
> This demo is limited to synthetic information on the same computer. Do not expose it to external networks.

| Limitação | Risco | Mitigação |
|---|---|---|
| Credenciais | Tokens de demonstração são fixos no código local. | Nunca exponha a rede. |
| Armazenamento | SQLite não cifra dados pessoais em repouso. | Use dados sintéticos. |
| Transporte | HTTP sem TLS por estar restrito a loopback. | Não implante externamente. |
| Identidade | Tokens não são contas ou autenticação de produção. | Substitua antes de piloto. |
| Ciclo de privacidade | Não há exportação ou eliminação do titular. | Não informe dados reais. |
| Retenção | Auditoria e idempotência não têm expurgo automático. | Defina retenção antes da implantação. |

---

</details>

## 🚀 Instalação e Execução

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

Execute comandos na pasta do projeto. O banco padrão é criado em `var/`, pasta ignorada.

### Prerequisites

- Python 3.12 ou mais recente
- Módulo SQLite fornecido com Python
- Navegador moderno
- Node.js apenas para verificação opcional do JavaScript

### Build

```powershell
# Analisar módulos Python e testes
python -m compileall -q insurance_core tests tools

# Conferir JavaScript no Node.js, se instalado
node --check web/app.js

# Executar testes de comportamento e HTTP
python -m unittest discover -s tests -v
```

### Execution

```powershell
# Criar exemplos sintéticos e consultar totais
python -m insurance_core.main seed

# Iniciar API e console local
python -m insurance_core.main serve

# Abrir http://127.0.0.1:8765 no navegador

# Verificar integridade e chaves estrangeiras
python -m insurance_core.main check
```

### Commands and side effects

| Comando | Finalidade | Efeito |
|---|---|---|
| `serve` | Iniciar API HTTP e console local. | Cria/usa `var/insurance.db`. |
| `seed` | Inserir produto e registros sintéticos iniciais uma vez. | Inserções repetíveis. |
| `check` | Verificar integridade e chaves estrangeiras SQLite. | Lê metadados do banco. |
| `python -m unittest discover -s tests -v` | Executar 59 métodos de teste automatizados. | Usa bancos temporários. |
| `python tools/audit_scale.py` | Listar arquivos acima/abaixo dos limites. | Inventário somente leitura. |

### Build configuration

| File | Configuration | Effect |
|---|---|---|
| `pyproject.toml` | Python >= 3.12; no third-party dependencies. | Installs `insurance-core` console command. |
| `insurance_core.store.SCHEMA` | SQLite tables, foreign keys, and indexes. | Creates local durable schema. |
| `--host` / `--port` | Loopback host and TCP port. | Remote bind names are rejected. |
| `--db` | Explicit path or project-local `var/insurance.db`. | Selects SQLite file. |

---

</details>

## 🧪 Testes Automatizados

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

A suíte `unittest` cobre serviços e HTTP real com arquivo SQLite temporário isolado.

### Test Architecture

```mermaid
flowchart LR
  UT[unittest discovery] --> FIX[tests.support\nTemporary SQLite]
  FIX --> DOMAIN[Domain services]
  FIX --> HTTP[Loopback HTTP server]
  DOMAIN --> ASSERT[State, factors, audit, and ownership assertions]
  HTTP --> ASSERT
  SCALE[Scale auditor fixtures] --> ASSERT
```

### Test modules

| Arquivo de teste | Cobertura | Isolation |
|---|---|---|
| `tests/test_access_privacy.py` | Role permissions, broker ownership, PII, and audit redaction. | Temporary database |
| `tests/test_billing_reinsurance.py` | Installment math, payment idempotency, treaty terms, and allocations. | Temporary database |
| `tests/test_claim_workflow.py` | Claim transitions, tasks, documents, reserves, and simulated payout. | Temporary database |
| `tests/test_operations_reports.py` | Actuarial aggregates, products, version changes, and service cases. | Temporary database |
| `tests/test_quote_policy_flow.py` | Proposal, quote, underwriting, issue, endorsement, renewal, cancellation. | Temporary database |
| `tests/test_scale_audit.py` | Effective line counting, exclusions, and threshold inventory. | Temporary database |
| `tests/test_server_http.py` | HTTP headers, authentication, Host, idempotency, and CLI integrity check. | Temporary database |

### Running the tests

```powershell
python -m unittest discover -s tests -v
```

Verified test methods at documentation generation: **59**.

### Manual acceptance checklist

- [ ] **Quote and policy:** Open seed draft, calculate premium, inspect factors, and issue the approved quote.
- [ ] **Human review and claim:** Refer elevated risk; analyze a claim, decide, simulate payment, then close.
- [ ] **Controls:** Switch roles, verify broker isolation, settle an installment, and inspect masked/audited data.

---

</details>

## 📊 Métricas & Monitoramento

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

O inventário é gerado da árvore e do auditor de escala. Ele exclui documentação, configuração, estilos, caches e banco de runtime.

### Codebase metrics

| Métrica | Valor | Definition |
|---|---|---|
| Arquivos candidatos | 1005 | Auditor candidates under source, tests, tools, and browser script roots. |
| Arquivos com 101+ linhas | 1005 | Each has at least 101 effective non-comment lines. |
| Arquivos abaixo de 101 linhas | 0 | Listed individually by `python tools/audit_scale.py`. |
| Linhas dos arquivos aprovados | 126653 | Sum of effective lines in passing files. |
| Métodos de teste | 59 | Test methods discovered from `tests/test_*.py`. |
| Scale requirement | MET | Requires 1,001 passing files and no short candidate. |

### Runtime signals

| Signal | Source |
|---|---|
| Carteira | Totais por estado em `/api/overview`. |
| Cobrança | Parcelas e saldo aberto em `/api/reports/billing`. |
| Trabalho | Tarefas e vencimentos para operações e reguladores. |
| Auditoria | Ator, papel, ação, entidade, detalhes seguros e data UTC. |
| Banco | Integridade, chaves estrangeiras, WAL e contagem de tabelas. |
| Solicitação HTTP | ID, ator autenticado, papel, método, rota, status e repetição. |

### Diagnostic commands

```powershell
python -m insurance_core.main check
python -m unittest discover -s tests -v
python tools/audit_scale.py
python tools/audit_scale.py --json
node --check web/app.js
```

### HTTP return codes

| Code | Meaning |
|---|---|
| 200 | Leitura ou alteração concluída. |
| 201 | Novo recurso criado. |
| 400 | Solicitação malformada ou chave de idempotência ausente. |
| 401 | Bearer ausente ou inválido. |
| 403 | Papel não possui o escopo. |
| 404 | Recurso ausente na visão do solicitante. |
| 409 | Conflito, estado duplicado ou hash de idempotência diferente. |
| 413 | Corpo JSON excede 64 KiB. |
| 422 | Falha de validação. |
| 500 | Falha inesperada com ID da solicitação. |

---

</details>

## ⚠️ Limitações Conhecidas

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

O projeto demonstra um fluxo local completo, não um sistema regulado de administração de seguros.

> [!IMPORTANT]
> The rating and actuarial figures are synthetic examples; they are not professional advice or validated production rules.

| Category | Issue | Status |
|---|---|---|
| Atuária | Fatores e índices de carteira usam premissas ilustrativas. | Escopo intencional |
| Distribuição | Corretores são registros locais sintéticos. | Adaptador externo ausente |
| Pagamentos | Cobranças e indenizações só criam referências simuladas. | Sem transferência |
| Sinistros | Sinais não fazem previsão nem negativa automática. | Exige revisão humana |
| Documentos | Aceita somente metadados de amostra textual. | Armazenamento local ausente |
| Autenticação | Tokens estáticos não são identidades gerenciadas. | Trocar antes de implantar |
| Privacidade | Sem cifra SQLite e ferramentas de retenção. | Somente dados sintéticos |
| Operação | Sem fila distribuída, cronômetro SLA ou alertas externos. | Processo local |
| Reservas | Proxy de perdas não é estimativa atuarial. | Não certificado |
| Escala | Inventário exato é emitido por `audit_scale.py`. | Só cumpre se o auditor confirmar |

> [!TIP]
> Para um piloto futuro, substitua identidade e pagamentos simulados; depois defina retenção e obtenha revisão independente das regras de prêmio.

---

</details>

---

<div align="center">

---

### 🛡️ Insurance Core Platform

*Trace every decision. Keep every transaction local.*

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square)
![SQLite](https://img.shields.io/badge/SQLite-local-003B57?style=flat-square)
![Demo](https://img.shields.io/badge/data-synthetic-2E7D32?style=flat-square)
![Payments](https://img.shields.io/badge/payments-simulated-C56A12?style=flat-square)

<br/>

```text
“Uma decisão inspira confiança quando suas evidências estão visíveis.”
```

</div>
