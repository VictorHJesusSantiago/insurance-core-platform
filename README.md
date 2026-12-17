<div align="center">

**🌐 Choose Language / Selecione o Idioma / Elija el Idioma**

[![English](https://img.shields.io/badge/English-Current-README-005CA5?style=for-the-badge)](README.md)&nbsp;&nbsp;[![Português](https://img.shields.io/badge/Português-Português-README-009C3B?style=for-the-badge)](README_PT.md)&nbsp;&nbsp;[![Español](https://img.shields.io/badge/Español-Español-README-C60B1E?style=for-the-badge)](README_ES.md)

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
[![Dependencies](https://img.shields.io/badge/runtime%20dependencies-none-218739?style=for-the-badge)](#technology-stack)
[![Tests](https://img.shields.io/badge/tests-standard%20library-6A5ACD?style=for-the-badge)](#automated-tests)
[![Interface](https://img.shields.io/badge/interface-browser%20console-1565C0?style=for-the-badge)](#system-modules)
[![Mode](https://img.shields.io/badge/mode-local%20simulation-C56A12?style=for-the-badge)](#security)

> **A modular insurance operations workspace, from proposal to policy and claim closure.**
> Synthetic records, explainable rule versions, and simulated integrations keep the complete workflow local.

![Code/test candidates](https://img.shields.io/badge/code%2Ftest%20candidates-1005-607D8B?style=flat-square)
![Files at threshold](https://img.shields.io/badge/files%20at%20101%2B%20lines-1005-2E7D32?style=flat-square)
![Below threshold](https://img.shields.io/badge/files%20below%20threshold-0-B71C1C?style=flat-square)
![Automated test methods](https://img.shields.io/badge/test%20methods-59-6A1B9A?style=flat-square)

</div>

---

## 📑 Table of Contents

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

Use these links to move through the operator guide. The first column groups system behavior and modules; the second groups business, design, and operations topics.

| 🏗️ System | 📦 Modules | 💼 Business |
|---|---|---|
| **🏗️ System**<br>[Overview](#overview)<br>[System Architecture](#system-architecture)<br>[Technology Stack](#technology-stack)<br>[Project Structure](#project-structure) | **📦 Modules**<br>[System Modules](#system-modules) | **💼 Business**<br>[Business Rules](#business-rules)<br>[Functional Requirements](#functional-requirements)<br>[Non-Functional Requirements](#non-functional-requirements)<br>[Data Model](#data-model)<br>[System Flows](#system-flows) |
| **📐 Design**<br>[Design Patterns Applied](#design-patterns-applied) | **🔐 Security & Ops**<br>[Security](#security)<br>[Installation and Execution](#installation-and-execution)<br>[Automated Tests](#automated-tests)<br>[Metrics & Monitoring](#metrics-and-monitoring)<br>[Known Limitations](#known-limitations) |  |

---

</details>

## 🌟 Overview

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

Insurance Core Platform is a local operations demonstration for property insurance. It joins product setup, proposal intake, explainable rating, underwriting, policy servicing, billing, claims, and portfolio reporting behind one small API.
SQLite is the durable local store. The browser console uses the same JSON endpoints as external callers would. Payment providers, broker integrations, and reinsurers are represented by deterministic local behavior; no network integration is configured.
All seeded people and records are synthetic. Premium factors and actuarial summaries demonstrate system behavior only; they are not a pricing recommendation, reserve opinion, or insurance offer.

### 🎯 System Objectives

| Objective | Description |
|---|---|
| 🧭 Traceability | Persist a rule version and decision factors for each quote and claim review. |
| 🧮 Explanation | Show premium factor inputs, multipliers, contributions, and total. |
| 🛡️ Authorization | Apply named permissions and broker-level record ownership. |
| 🔁 Safe retries | Commit an idempotency record in the same transaction as each command. |
| 📑 Operations | Support issue, endorsement, renewal, cancellation, installment, and claim work. |
| 🧪 Synthetic mode | Keep examples and money movement inside a local simulator. |
| 🔐 Privacy | Mask personal fields by default and redact audit free text. |
| 📊 Portfolio view | Offer clearly labeled proxy metrics over the local database. |

---

</details>

## 🏗️ System Architecture

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

The system uses explicit modules with one shared SQLite unit of work. Mutating HTTP calls pass through authorization and idempotency before committing domain state and an audit event.

### Module Diagram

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

### Architecture Layers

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

## 🛠️ Technology Stack

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

The runtime has no third-party package dependency. Python, SQLite, and browser APIs provide the complete local execution path.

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

## 🎨 Design Patterns Applied

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

| Pattern | Where | Rationale |
|---|---|---|
| Service layer | `proposals.py`, `claims.py`, `policies.py` | Keeps domain transitions out of the HTTP adapter. |
| Unit of work | `store.Database.transaction` | Commits a mutation and idempotency result together. |
| Policy / RBAC | `access.ROLE_SCOPES` | Names the capabilities required by each route. |
| State machine | `models.py` | Rejects invalid policy, proposal, and claim transitions. |
| Strategy-like rules | `pricing.py`, `underwriting.py` | Separates rating factors from underwriting outcomes. |
| Audit trail | `util.record_audit` | Records actor, action, entity, and redacted context. |
| Idempotent command | `api.OperationsApplication.mutate` | Returns the stored result for a safe retry. |
| Adapter | `server.py`, simulated payment rows | Separates HTTP and payment simulation from domain rules. |

---

</details>

## 📁 Project Structure

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

This tree lists maintained first-party source, tests, local web assets, and project documentation. `var/` appears only at runtime and is ignored.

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

## 📦 System Modules

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

The implementation is grouped by insurance responsibility. Each subsection names the API or persisted behavior used by the running application.

### 1. Runtime and persistence
SQLite tables persist domain state and use transaction boundaries for each write command. **Representative API and stored behavior**

| Responsibility | Interface / state | Behavior |
|---|---|---|
| Startup | `insurance_core.main` | Seeds synthetic data or starts local service. |
| Schema | `insurance_core.store.Database` | Creates tables, indexes, and SQLite transactions. |
| Health | `GET /health` | Reports local simulator availability. |
| Integrity | `check --db PATH` | Checks SQLite integrity and foreign keys. |

### 2. Access and privacy
Named scopes, broker ownership filters, response masking, and audit redaction protect local synthetic records. **Representative API and stored behavior**

| Responsibility | Interface / state | Behavior |
|---|---|---|
| Bearer identity | `insurance_core.access` | Resolves one of the published demo roles. |
| Authorization | Named scopes | Enforces each operation at the API boundary. |
| Tenant scope | Broker channel | Hides records owned by other broker channels. |
| Audit privacy | `insurance_core.util.record_audit` | Redacts free text and common personal fields. |

### 3. Products and coverages
Product definitions include line, currency, deductible floor, base rate, coverages, limits, and a rule version. **Representative API and stored behavior**

| Responsibility | Interface / state | Behavior |
|---|---|---|
| Read catalog | `GET /api/products` | Returns active products and coverages. |
| Create product | `POST /api/products` | Validates a product and its coverage list. |
| Publish version | `PUT /api/products/{id}` | Requires a new rating rule version. |
| Rule history | Quote snapshot | Retains factor inputs and version used for a decision. |

### 4. Proposals and pricing
Proposal intake validates the risk, records selected coverages, and calculates named premium factors. **Representative API and stored behavior**

| Responsibility | Interface / state | Behavior |
|---|---|---|
| Create proposal | `POST /api/proposals` | Validates insured, period, amount, and coverage. |
| Calculate | `insurance_core.pricing` | Returns contribution and multiplier by factor. |
| Read quote | `GET /api/quotes/{id}` | Shows premium explanation and decision version. |
| Idempotency | `Idempotency-Key` | Replays an identical committed command safely. |

### 5. Underwriting rules
Versioned rules approve, refer, or decline a quote; only a human underwriter decides a referred case. **Representative API and stored behavior**

| Responsibility | Interface / state | Behavior |
|---|---|---|
| Rule catalog | `GET /api/rules/underwriting`, `GET /api/rules/profiles` | Includes 969 synthetic versioned profiles with 101 explainable factors each. |
| Automatic outcomes | `APPROVED`, `REFERRED`, `DECLINED` | Saves the rule bundle on each quote. |
| Manual decision | `POST /api/quotes/{id}/decision` | Requires role scope and rationale. |
| Explainability | Quote factors, browser profile explorer | Shows rule version, 101 factor contributions, risk inputs, and result. |

### 6. Policy lifecycle and billing
Approved quotes issue policies, installment invoices, and a reinsurance allocation; changes remain auditable. **Representative API and stored behavior**

| Responsibility | Interface / state | Behavior |
|---|---|---|
| Issue | `POST /api/quotes/{id}/issue` | Creates policy, invoice, and treaty allocation. |
| Endorse | `POST /api/policies/{id}/endorse` | Records a premium change and adjustment bill. |
| Renew | `POST /api/policies/{id}/renew` | Creates a linked proposal for a new term. |
| Cancel | `POST /api/policies/{id}/cancel` | Voids unpaid items and logs refund simulation. |

### 7. Claims and payments
A claim moves through explicit states, records decision evidence, and can only use a simulated payout. **Representative API and stored behavior**

| Responsibility | Interface / state | Behavior |
|---|---|---|
| Open notice | `POST /api/claims` | Checks the covered period and reported amount. |
| Analyze | `POST /api/claims/{id}/analyze` | Stores factors and creates review signals. |
| Decide | `POST /api/claims/{id}/decision` | Requires human rationale and allowed transition. |
| Settle | `simulate-payment` | Writes a local simulation reference, never transfers funds. |

### 8. Documents and adjuster work
Document registration keeps metadata and a checksum, not content; tasks and reserves remain separate records. **Representative API and stored behavior**

| Responsibility | Interface / state | Behavior |
|---|---|---|
| Evidence | `POST /api/documents` | Stores metadata, size, classification, and SHA-256. |
| Retention | No document body column | Sample content is hashed and discarded. |
| Work queue | `/api/adjuster-tasks` | Assigns tasks and validates their state. |
| Reserve ledger | `/api/claims/{id}/reserves` | Adds or releases claim reserve amounts. |

### 9. Distribution and reinsurance
Broker channel ownership scopes records; local treaties calculate retained and ceded premium shares. **Representative API and stored behavior**

| Responsibility | Interface / state | Behavior |
|---|---|---|
| Broker channel | `broker_channels` | Associates proposals and derived records with a broker. |
| Quota share | Treaty type | Cedes a configured fraction of eligible exposure. |
| Surplus / XOL | Attachment and limit | Limits the exposure layer used by the demo allocation. |
| Treaty view | `GET /api/reinsurance` | Shows treaty terms and policy allocations. |

### 10. Policyholder service
Support cases connect to a customer and optionally to a policy, with controlled status transitions. **Representative API and stored behavior**

| Responsibility | Interface / state | Behavior |
|---|---|---|
| Open case | `POST /api/service-cases` | Links the case to customer and optional policy. |
| Status | `OPEN`, `IN_PROGRESS`, `RESOLVED` | Rejects unsupported case transitions. |
| Ownership | Broker policy link | Broker views are restricted to their own policy. |
| Safe display | Masked customer name | Support and broker screens avoid full identifiers. |

### 11. Reporting and API console
The standard-library HTTP API serves JSON and the browser operations workspace from one loopback process. **Representative API and stored behavior**

| Responsibility | Interface / state | Behavior |
|---|---|---|
| JSON API | `insurance_core.api` | Uses JSON, bounded bodies, bearer auth, and idempotency. |
| Browser console | `web/index.html`, `web/app.js` | Runs proposal, policy, claim, and service workflows. |
| Portfolio report | `GET /api/reports/actuarial` | Aggregates synthetic losses, premium, and reserves. |
| Operational logs | `insurance_core.server` | Logs request ID, actor, method, path, and status. |

---

</details>

## 💼 Business Rules

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

These rules are implemented in route scopes, service checks, and persisted state. Rule versions stored on quote and claim records identify the exact demonstration criteria used.

### Product and quote rules

| # | Rule | Enforcement |
|---|---|---|
| BR-01 | Every proposal references an active product and at least one valid coverage. | Catalog validation before persistence. |
| BR-02 | Coverage selection must include all required coverages. | Proposal service checks the product definition. |
| BR-03 | A coverage limit must be positive and no higher than the configured maximum. | Validated before rating. |
| BR-04 | A quote records rating and underwriting versions plus explainable factors. | Immutable quote snapshot fields. |
| BR-05 | A referred quote requires a rationale from an underwriter or operator. | Role scope and manual decision record. |

### Policy and billing rules

| # | Rule | Enforcement |
|---|---|---|
| BR-06 | Only an approved quote can issue one policy for a proposal. | Issue command validates decision and unique policy. |
| BR-07 | Installment amounts reconcile exactly to invoice cents. | Integer-cent allocation in billing service. |
| BR-08 | Only an open installment can be marked paid. | Payment simulator state guard. |
| BR-09 | A cancellation is valid only for an active policy and in-term date. | Policy lifecycle validation. |
| BR-10 | A policy can have at most one renewal proposal. | Unique partial index and service check. |

### Claim and evidence rules

| # | Rule | Enforcement |
|---|---|---|
| BR-11 | A reported loss date must fall within the policy term. | Claim intake date check. |
| BR-12 | A claim must be analyzed before a human decision. | Explicit claim state transitions. |
| BR-13 | Fraud indicators never decide claim eligibility. | Signals are visible as review-only evidence. |
| BR-14 | Only an approved claim can create a simulated indemnity payment. | Payment simulator checks claim state. |
| BR-15 | Document bodies are not stored by this demonstration. | Only metadata, size, and checksum persist. |


---

</details>

## ✅ Functional Requirements

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

Priority and status reflect the implemented local product behavior. Planned items remain visible to avoid implying production readiness.

| ID | Requirement | Priority | Status |
|---|---|---|---|
| RF-01 | List active products and their configured coverages. | 🔴 High | ✅ Implemented |
| RF-02 | Create a product with rate, line, deductible floor, and coverages. | 🔴 High | ✅ Implemented |
| RF-03 | Publish a new product rule version without rewriting existing quotes. | 🔴 High | ✅ Implemented |
| RF-04 | Create broker/direct proposals with validated customer and risk fields. | 🔴 High | ✅ Implemented |
| RF-05 | Calculate a premium with labeled factors and contribution values. | 🔴 High | ✅ Implemented |
| RF-06 | Approve, refer, or decline using versioned sample underwriting rules. | 🔴 High | ✅ Implemented |
| RF-07 | Record a human decision and rationale on referred quotes. | 🔴 High | ✅ Implemented |
| RF-08 | Issue an approved quote as one active policy. | 🔴 High | ✅ Implemented |
| RF-09 | Create policy endorsements and premium adjustment invoices. | 🟡 Medium | ✅ Implemented |
| RF-10 | Start a linked renewal proposal with a new rule evaluation. | 🟡 Medium | ✅ Implemented |
| RF-11 | Cancel a policy and record a simulated unearned-premium refund. | 🟡 Medium | ✅ Implemented |
| RF-12 | Schedule and simulate installment premium collection. | 🔴 High | ✅ Implemented |
| RF-13 | Open a claim and check its date and amount against the policy. | 🔴 High | ✅ Implemented |
| RF-14 | Analyze, refer for information, approve, deny, pay, and close claims. | 🔴 High | ✅ Implemented |
| RF-15 | Register document metadata without retaining the sample body. | 🟡 Medium | ✅ Implemented |
| RF-16 | Assign adjuster tasks and add or release claim reserves. | 🟡 Medium | ✅ Implemented |
| RF-17 | Record non-decisional fraud signals for human review. | 🟡 Medium | ✅ Implemented |
| RF-18 | Configure broker channels and synthetic reinsurance treaties. | 🟡 Medium | ✅ Implemented |
| RF-19 | Create and resolve policyholder support cases. | 🟡 Medium | ✅ Implemented |
| RF-20 | View synthetic actuarial and billing aggregates with explicit caveats. | 🟡 Medium | ✅ Implemented |

---

</details>

## ⚡ Non-Functional Requirements

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

The local service prioritizes predictable demonstration behavior, bounded requests, and explainable failures.

| ID | Category | Requirement | Target |
|---|---|---|---|
| RNF-01 | ⚡ Runtime | Python standard library only at runtime. | Python 3.12+ |
| RNF-02 | 🔐 Network | Listener accepts loopback bind targets only. | 127.0.0.1 / localhost |
| RNF-03 | 🔐 Input | JSON request body has a fixed maximum size. | 64 KiB |
| RNF-04 | 🔐 Host | API rejects non-loopback Host headers. | Two local host names |
| RNF-05 | 🔁 Retry | Mutation state and idempotency response commit atomically. | One SQLite transaction |
| RNF-06 | 🔐 Privacy | Audit text fields and personal identifiers are redacted. | At event creation |
| RNF-07 | 🔐 Authorization | Every JSON route checks an explicit named scope. | Default deny |
| RNF-08 | 🔐 Tenant scope | Broker records are filtered by broker channel. | Read and write paths |
| RNF-09 | 📑 Persistence | SQLite enables foreign keys and WAL mode. | Local database |
| RNF-10 | 🧪 Payments | No transaction is sent to a provider. | SIMULATED status |
| RNF-11 | ♿ Browser | Forms have labels and interface has keyboard navigation. | Responsive HTML |
| RNF-12 | 🧭 Browser | CSP restricts scripts, styles, and network calls to self. | Response header |
| RNF-13 | 📊 Reporting | Actuarial outputs disclose the synthetic proxy method. | Every report |
| RNF-14 | 🪵 Logging | Logs carry request ID and route outcome, not body values. | HTTP boundary |
| RNF-15 | 🔧 Recovery | CLI integrity command checks database consistency. | `check` command |

---

</details>

## 🗄️ Data Model

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

The schema keeps operational records normalized and associates policy and claim activity with their parent entities.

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

| Record | Persistence | Key behavior |
|---|---|---|
| products / coverages | SQLite | Product rate, limits, required flags, current rule version. |
| customers | SQLite | Synthetic identity fields; output masked by role. |
| proposals / proposal_coverages | SQLite | Risk input, broker ownership, selected limits, explicit state. |
| quotes | SQLite | Premium, decision, factor JSON, rationale, rating + underwriting versions. |
| policies / endorsements | SQLite | Policy number, lifecycle state, change records, source renewal. |
| invoices / installments | SQLite | Schedule totals, due date, collection state, simulation reference. |
| claims / reserves / fraud_signals | SQLite | Claim state, versioned analysis, signed reserve movements, review-only signals. |
| documents / adjuster_tasks | SQLite | Document metadata and task state; no stored file body. |
| treaties / allocations | SQLite | Terms, ceded premium, and retained premium. |
| service_cases | SQLite | Customer support request and resolution state. |
| audit_events / idempotency_records | SQLite | Redacted action trail and command replay result. |

Foreign keys are enabled for each connection. Write commands use `BEGIN IMMEDIATE`; failed validation rolls the whole command back.

---

</details>

## 🔄 System Flows

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

These diagrams describe the currently implemented state transitions and the human review boundary.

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
  Note over API,DB: An approved quote creates a policy, installment schedule, and treaty allocation.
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
  Note over Adjuster,API: A claim is reviewed by a person before the local payment simulator can settle it.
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

## 🔐 Security

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

These controls are suitable for a loopback synthetic demonstration. They do not prepare this app for real customer data or external deployment.

### Implemented Controls

| Control | Implementation | Effect |
|---|---|---|
| Bearer role map | `access.ROLE_SCOPES` | Demo tokens resolve to named scopes; unknown tokens fail closed. |
| Broker ownership | Proposal joins | Broker list and detail routes filter by channel. |
| Personal data display | `protect_customer_fields` | Email, phone, tax ID, and name are masked without PII scope. |
| Audit redaction | `mask_pii` | Common PII keys and free-text explanation keys are redacted. |
| Host / body limits | `server.LocalHandler` | Loopback Host validation and 64 KiB JSON bound. |
| Browser policy | CSP response header | Self-only scripts, styles, and connect; framing denied. |
| Mutation replay | Idempotency table | Key, actor, route, and request fingerprint are stored atomically. |
| State checks | Domain services | Invalid policy and claim transitions return conflict. |

### Known Security Limitations

> [!WARNING]
> This demo is limited to synthetic information on the same computer. Do not expose it to external networks.

| Limitation | Risk | Mitigation path |
|---|---|---|
| Credentials | Demo bearer values are fixed in local source. | Never expose the loopback app to a network. |
| Storage | SQLite does not encrypt personal fields at rest. | Use synthetic records only. |
| Transport | HTTP has no TLS because the bind is local. | Do not deploy externally. |
| Identity | Tokens are not user accounts, sessions, or production authentication. | Replace before any real pilot. |
| Privacy lifecycle | No data-subject export or erasure workflow is provided. | Do not enter real personal data. |
| Audit retention | Audit and idempotency retention is unbounded in this demo. | Add a reviewed retention policy before deployment. |

---

</details>

## 🚀 Installation and Execution

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

Run commands from the project folder. The default database is created under ignored `var/`.

### Prerequisites

- Python 3.12 or newer
- SQLite module supplied by Python
- A modern browser
- Node.js only for the optional JavaScript syntax check

### Build

```powershell
# Parse all Python modules and tests
python -m compileall -q insurance_core tests tools

# Check the browser JavaScript syntax when Node.js is installed
node --check web/app.js

# Run automated behavior and HTTP tests
python -m unittest discover -s tests -v
```

### Execution

```powershell
# Seed synthetic examples and inspect persisted counts
python -m insurance_core.main seed

# Start the API and operator console on loopback
python -m insurance_core.main serve

# Open http://127.0.0.1:8765 in a browser

# Run the SQLite integrity and foreign-key check
python -m insurance_core.main check
```

### Commands and side effects

| Command | Purpose | Side effect |
|---|---|---|
| `serve` | Start local HTTP API and console. | Creates/uses `var/insurance.db`. |
| `seed` | Insert synthetic product and starter records once. | Repeatable inserts. |
| `check` | Check SQLite integrity and foreign keys. | Reads database metadata. |
| `python -m unittest discover -s tests -v` | Run 59 automated test methods. | Creates temporary databases only. |
| `python tools/audit_scale.py` | List files passing/under the scale limits. | Read-only inventory. |

### Build configuration

| File | Configuration | Effect |
|---|---|---|
| `pyproject.toml` | Python >= 3.12; no third-party dependencies. | Installs `insurance-core` console command. |
| `insurance_core.store.SCHEMA` | SQLite tables, foreign keys, and indexes. | Creates local durable schema. |
| `--host` / `--port` | Loopback host and TCP port. | Remote bind names are rejected. |
| `--db` | Explicit path or project-local `var/insurance.db`. | Selects SQLite file. |

---

</details>

## 🧪 Automated Tests

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

The standard-library `unittest` suite covers direct service outcomes and actual HTTP handling with an isolated temporary SQLite file.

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

| Test file | Coverage | Isolation |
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

## 📊 Metrics & Monitoring

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

The following inventory is generated from the source tree and the scale auditor. It excludes documentation, configuration, web styles, caches, and runtime database files.

### Codebase metrics

| Metric | Value | Definition |
|---|---|---|
| Code/test candidates | 1005 | Auditor candidates under source, tests, tools, and browser script roots. |
| Files at 101+ lines | 1005 | Each has at least 101 effective non-comment lines. |
| Files below 101 lines | 0 | Listed individually by `python tools/audit_scale.py`. |
| Lines in passing files | 126653 | Sum of effective lines in passing files. |
| Automated test methods | 59 | Test methods discovered from `tests/test_*.py`. |
| Scale requirement | MET | Requires 1,001 passing files and no short candidate. |

### Runtime signals

| Signal | Source |
|---|---|
| Portfolio state | Counts by policy and claim state from `/api/overview`. |
| Billing exposure | Open installment count and balance from `/api/reports/billing`. |
| Claim work | Task counts and due-date summary for operator and adjuster. |
| Audit events | Actor, role, action, entity, safe details, and UTC timestamp. |
| Database health | SQLite integrity, foreign-key violations, WAL mode, table counts. |
| Request logs | Request ID, authenticated actor, role, method, path, status, replay flag. |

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
| 200 | Read or mutation succeeded. |
| 201 | A new resource was created. |
| 400 | Malformed request or missing idempotency key. |
| 401 | Bearer token missing or invalid. |
| 403 | Role lacks the required scope. |
| 404 | Resource does not exist in the caller's view. |
| 409 | Conflict, duplicate state change, or idempotency mismatch. |
| 413 | JSON body exceeds 64 KiB. |
| 422 | Input validation failed. |
| 500 | Unexpected internal failure with a request ID. |

---

</details>

## ⚠️ Known Limitations

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

The project is a complete local workflow demonstration, not a regulated insurance administration system.

> [!IMPORTANT]
> The rating and actuarial figures are synthetic examples; they are not professional advice or validated production rules.

| Category | Issue | Status |
|---|---|---|
| Actuarial | Premium factors and portfolio ratios use illustrative assumptions. | Intentional demo scope |
| Distribution | Broker channel records are seeded local examples. | External adapter not configured |
| Payments | Collections and indemnities create simulation references only. | No funds move |
| Claims | Fraud indicators do not perform predictive scoring or automatic denial. | Human review required |
| Documents | Only text sample metadata is accepted; binary storage is absent. | Local metadata only |
| Authentication | Static demo tokens are not managed identities. | Replace before deployment |
| Privacy | SQLite values are not encrypted and retention tools are absent. | Synthetic data only |
| Operations | No distributed queue, SLA timer, or external alerting is configured. | Local process |
| Reserving | Reported loss and reserve proxy are not actuarial estimates. | Not certified |
| Scale request | Current file inventory is reported exactly by `audit_scale.py`. | Threshold not met unless audit says so |

> [!TIP]
> For any future pilot, replace demo identity and payment adapters first, then define privacy retention and independently review rating rules.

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
“A decision is easier to trust when its evidence is visible.”
```

</div>
