<div align="center">

**🌐 Choose Language / Selecione o Idioma / Elija el Idioma**

[![English](https://img.shields.io/badge/English-English-README-005CA5?style=for-the-badge)](README.md)&nbsp;&nbsp;[![Português](https://img.shields.io/badge/Português-Português-README-009C3B?style=for-the-badge)](README_PT.md)&nbsp;&nbsp;[![Español](https://img.shields.io/badge/Espa%C3%B1ol-Actual-README-C60B1E?style=for-the-badge)](README_ES.md)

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
[![Dependencies](https://img.shields.io/badge/runtime%20dependencies-none-218739?style=for-the-badge)](#stack-tecnológico)
[![Tests](https://img.shields.io/badge/tests-standard%20library-6A5ACD?style=for-the-badge)](#pruebas-automatizadas)
[![Interface](https://img.shields.io/badge/interface-browser%20console-1565C0?style=for-the-badge)](#módulos-del-sistema)
[![Mode](https://img.shields.io/badge/mode-local%20simulation-C56A12?style=for-the-badge)](#seguridad)

> **A modular insurance operations workspace, from proposal to policy and claim closure.**
> Synthetic records, explainable rule versions, and simulated integrations keep the complete workflow local.

![Code/test candidates](https://img.shields.io/badge/code%2Ftest%20candidates-1005-607D8B?style=flat-square)
![Files at threshold](https://img.shields.io/badge/files%20at%20101%2B%20lines-1005-2E7D32?style=flat-square)
![Below threshold](https://img.shields.io/badge/files%20below%20threshold-0-B71C1C?style=flat-square)
![Automated test methods](https://img.shields.io/badge/test%20methods-59-6A1B9A?style=flat-square)

</div>

---

## 📑 Tabla de Contenidos

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

Use estos enlaces para recorrer la guía operativa. La primera columna agrupa sistema y módulos; la segunda reúne negocio, diseño y operación.

| 🏗️ Sistema | 📦 Módulos | 💼 Negocio |
|---|---|---|
| **🏗️ Sistema**<br>[Visión General](#visión-general)<br>[Arquitectura del Sistema](#arquitectura-del-sistema)<br>[Stack Tecnológico](#stack-tecnológico)<br>[Estructura del Proyecto](#estructura-del-proyecto) | **📦 Módulos**<br>[Módulos del Sistema](#módulos-del-sistema) | **💼 Negocio**<br>[Reglas de Negocio](#reglas-de-negocio)<br>[Requisitos Funcionales](#requisitos-funcionales)<br>[Requisitos No Funcionales](#requisitos-no-funcionales)<br>[Modelo de Datos](#modelo-de-datos)<br>[Flujos del Sistema](#flujos-del-sistema) |
| **📐 Diseño**<br>[Patrones de Diseño Aplicados](#patrones-de-diseño-aplicados) | **🔐 Seguridad & Operaciones**<br>[Seguridad](#seguridad)<br>[Instalación y Ejecución](#instalación-y-ejecución)<br>[Pruebas Automatizadas](#pruebas-automatizadas)<br>[Métricas & Monitoreo](#métricas-and-monitoreo)<br>[Limitaciones Conocidas](#limitaciones-conocidas) |  |

---

</details>

## 🌟 Visión General

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

Insurance Core Platform es una demostración local de operaciones de seguros patrimoniales. Reúne configuración, propuestas, tarificación explicable, suscripción, administración de pólizas, cobro, siniestros e informes en una API pequeña.
SQLite es el almacenamiento local persistente. La consola web usa los mismos endpoints JSON que usaría otro cliente. Pagos, corredores y reaseguradores son simulaciones locales; no hay integración de red configurada.
Las personas y registros iniciales son sintéticos. Los factores de prima e informes demuestran el comportamiento del sistema; no son recomendación de precio, opinión de reservas ni oferta de seguro.

### 🎯 Objetivos del Sistema

| Objetivo | Descripción |
|---|---|
| 🧭 Trazabilidad | Persistir versión de regla y factores para cada cotización y análisis. |
| 🧮 Explicación | Mostrar entradas, multiplicadores, contribuciones y prima total. |
| 🛡️ Autorización | Aplicar permisos y titularidad por canal de corredor. |
| 🔁 Reintento seguro | Guardar idempotencia en la misma transacción de escritura. |
| 📑 Operaciones | Soportar emisión, endoso, renovación, cancelación, cuotas y siniestros. |
| 🧪 Datos sintéticos | Mantener ejemplos y movimientos monetarios en un simulador local. |
| 🔐 Privacidad | Enmascarar campos personales y redactar texto de auditoría. |
| 📊 Cartera | Ofrecer métricas proxy claramente identificadas. |

---

</details>

## 🏗️ Arquitectura del Sistema

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

El sistema usa módulos explícitos y una unidad SQLite compartida. Las escrituras HTTP pasan por autorización e idempotencia antes de confirmar dominio y auditoría.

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

### Capas de Arquitectura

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

## 🛠️ Stack Tecnológico

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

La ejecución no requiere paquetes de terceros. Python, SQLite y APIs del navegador completan el recorrido local.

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

## 🎨 Patrones de Diseño Aplicados

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

| Patrón | Dónde | Motivo |
|---|---|---|
| Capa de servicio | `proposals.py`, `claims.py`, `policies.py` | Mantiene las transiciones fuera del adaptador HTTP. |
| Unidad de trabajo | `store.Database.transaction` | Confirma mutación y resultado idempotente juntos. |
| Política / RBAC | `access.ROLE_SCOPES` | Nombra capacidades exigidas por ruta. |
| Máquina de estados | `models.py` | Rechaza transiciones inválidas de pólizas, propuestas y siniestros. |
| Reglas separadas | `pricing.py`, `underwriting.py` | Separa factores de prima de resultados de suscripción. |
| Auditoría | `util.record_audit` | Registra actor, acción, entidad y contexto redactado. |
| Comando idempotente | `api.OperationsApplication.mutate` | Devuelve resultado guardado al reintentar. |
| Adaptador | `server.py`, pagos simulados | Separa HTTP y simulación del dominio. |

---

</details>

## 📁 Estructura del Proyecto

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

Este árbol lista código, pruebas, recursos web y documentación propios. `var/` solo aparece durante ejecución y queda ignorado.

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

## 📦 Módulos del Sistema

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

The implementation is grouped by insurance responsibility. Each subsection names the API or persisted behavior used by the running application.

### 1. Ejecución y persistencia
Las tablas SQLite persisten el dominio y usan transacciones para cada comando de escritura. **APIs y comportamiento persistido representativos**

| Responsabilidad | Interfaz / estado | Comportamiento |
|---|---|---|
| Inicio | `insurance_core.main` | Carga ejemplos o inicia el servicio local. |
| Esquema | `insurance_core.store.Database` | Crea tablas, índices y transacciones SQLite. |
| Salud | `GET /health` | Informa disponibilidad del simulador local. |
| Integridad | `check --db PATH` | Revisa integridad SQLite y claves foráneas. |

### 2. Acceso y privacidad
Ámbitos, filtros por corredor, enmascaramiento y redacción de auditoría protegen registros sintéticos. **APIs y comportamiento persistido representativos**

| Responsabilidad | Interfaz / estado | Comportamiento |
|---|---|---|
| Identidad bearer | `insurance_core.access` | Resuelve un perfil de demostración. |
| Autorización | Ámbitos con nombre | Exige una capacidad explícita por operación. |
| Ámbito de canal | Canal de corredor | Oculta registros de otros canales. |
| Privacidad de auditoría | `insurance_core.util.record_audit` | Redacta texto libre y campos personales comunes. |

### 3. Productos y coberturas
Los productos definen ramo, moneda, deducible mínimo, tasa base, coberturas, límites y versión de regla. **APIs y comportamiento persistido representativos**

| Responsabilidad | Interfaz / estado | Comportamiento |
|---|---|---|
| Consultar | `GET /api/products` | Devuelve productos y coberturas activos. |
| Crear producto | `POST /api/products` | Valida producto y coberturas. |
| Publicar versión | `PUT /api/products/{id}` | Exige una nueva versión de tarifa. |
| Historial | Instantánea de cotización | Conserva entradas y versión de decisión. |

### 4. Propuestas y cálculo
La propuesta valida el riesgo, registra coberturas y calcula factores de prima identificados. **APIs y comportamiento persistido representativos**

| Responsabilidad | Interfaz / estado | Comportamiento |
|---|---|---|
| Crear propuesta | `POST /api/proposals` | Valida asegurado, vigencia, valor y coberturas. |
| Calcular | `insurance_core.pricing` | Devuelve contribución y multiplicador por factor. |
| Leer cotización | `GET /api/quotes/{id}` | Muestra explicación y versión de decisión. |
| Idempotencia | `Idempotency-Key` | Repite un comando igual sin duplicar escrituras. |

### 5. Reglas de suscripción
Las reglas versionadas aprueban, derivan o rechazan; solo una persona suscriptora decide los casos derivados. **APIs y comportamiento persistido representativos**

| Responsabilidad | Interfaz / estado | Comportamiento |
|---|---|---|
| Catálogo | `GET /api/rules/underwriting`, `GET /api/rules/profiles` | Incluye 969 perfiles sintéticos versionados con 101 factores explicables cada uno. |
| Resultados | `APPROVED`, `REFERRED`, `DECLINED` | Guarda la versión en la cotización. |
| Decisión manual | `POST /api/quotes/{id}/decision` | Exige ámbito y justificación. |
| Explicabilidad | Factores y explorador web | Muestra versión, contribuciones de 101 factores, entradas y resultado. |

### 6. Ciclo de póliza y cobro
Las cotizaciones aprobadas emiten pólizas, cuotas y asignación de reaseguro; los cambios son auditables. **APIs y comportamiento persistido representativos**

| Responsabilidad | Interfaz / estado | Comportamiento |
|---|---|---|
| Emitir | `POST /api/quotes/{id}/issue` | Crea póliza, factura y asignación de tratado. |
| Endosar | `POST /api/policies/{id}/endorse` | Registra cambio y factura de ajuste. |
| Renovar | `POST /api/policies/{id}/renew` | Crea propuesta vinculada para otro periodo. |
| Cancelar | `POST /api/policies/{id}/cancel` | Anula cuotas pendientes y registra simulación. |

### 7. Siniestros y pagos
El siniestro sigue estados explícitos, guarda evidencia y permite solo pagos simulados. **APIs y comportamiento persistido representativos**

| Responsabilidad | Interfaz / estado | Comportamiento |
|---|---|---|
| Abrir aviso | `POST /api/claims` | Comprueba fecha cubierta y monto declarado. |
| Analizar | `POST /api/claims/{id}/analyze` | Guarda factores y señales de revisión. |
| Decidir | `POST /api/claims/{id}/decision` | Exige motivo humano y transición válida. |
| Liquidar | `simulate-payment` | Guarda referencia local sin transferir fondos. |

### 8. Documentos y trabajo de ajustadores
Los documentos guardan metadatos y huella, no contenido; tareas y reservas son registros separados. **APIs y comportamiento persistido representativos**

| Responsabilidad | Interfaz / estado | Comportamiento |
|---|---|---|
| Evidencia | `POST /api/documents` | Guarda metadatos, tamaño, clase y SHA-256. |
| Retención | Sin columna de contenido | La muestra se procesa para huella y se descarta. |
| Cola | `/api/adjuster-tasks` | Asigna tareas y valida su estado. |
| Reserva | `/api/claims/{id}/reserves` | Agrega o libera importes de reserva. |

### 9. Distribución y reaseguro
El canal limita el acceso de corredores; tratados locales calculan primas cedidas y retenidas. **APIs y comportamiento persistido representativos**

| Responsabilidad | Interfaz / estado | Comportamiento |
|---|---|---|
| Canal | `broker_channels` | Vincula propuestas y registros derivados al corredor. |
| Cuota parte | Tipo de tratado | Cede una fracción configurada de la exposición. |
| Excedente / XOL | Retención y límite | Limita la capa de exposición en el cálculo demo. |
| Tratados | `GET /api/reinsurance` | Muestra condiciones y asignaciones de póliza. |

### 10. Atención al asegurado
Los casos de soporte vinculan cliente y póliza opcional con transiciones controladas. **APIs y comportamiento persistido representativos**

| Responsabilidad | Interfaz / estado | Comportamiento |
|---|---|---|
| Abrir caso | `POST /api/service-cases` | Vincula caso a cliente y póliza opcional. |
| Estado | `OPEN`, `IN_PROGRESS`, `RESOLVED` | Rechaza transiciones no permitidas. |
| Titularidad | Vínculo de póliza | El corredor solo ve sus pólizas. |
| Vista segura | Nombre enmascarado | Atención y corredor no ven identificadores completos. |

### 11. Informes y consola API
La API HTTP estándar sirve JSON y el espacio web en un proceso local. **APIs y comportamiento persistido representativos**

| Responsabilidad | Interfaz / estado | Comportamiento |
|---|---|---|
| API JSON | `insurance_core.api` | Usa JSON limitado, bearer, ámbitos e idempotencia. |
| Consola web | `web/index.html`, `web/app.js` | Opera propuestas, pólizas, siniestros y casos. |
| Informe | `GET /api/reports/actuarial` | Agrega pérdidas, primas y reservas sintéticas. |
| Registros | `insurance_core.server` | Guarda ID de solicitud, actor, ruta y resultado. |

---

</details>

## 💼 Reglas de Negocio

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

Las reglas se aplican mediante ámbitos, validaciones de servicio y persistencia de estados. La versión guardada identifica los criterios de demostración usados.

### Producto y cotización

| # | Regla | Aplicación |
|---|---|---|
| BR-01 | Toda propuesta usa producto activo y al menos una cobertura válida. | Validación del catálogo. |
| BR-02 | Se deben elegir todas las coberturas obligatorias. | El servicio revisa la definición. |
| BR-03 | El límite debe ser positivo y no superar el máximo configurado. | Validación previa al cálculo. |
| BR-04 | La cotización guarda versiones y factores explicables. | Instantánea persistida. |
| BR-05 | Una cotización derivada exige justificación de suscripción humana. | Ámbito y registro manual. |

### Póliza y cobro

| # | Regla | Aplicación |
|---|---|---|
| BR-06 | Solo una cotización aprobada puede emitir una póliza por propuesta. | Decisión y unicidad. |
| BR-07 | Las cuotas reconcilian los centavos de la factura. | Asignación en centavos enteros. |
| BR-08 | Solo una cuota abierta puede marcarse pagada. | Control del simulador. |
| BR-09 | Cancelar exige póliza activa y fecha dentro de vigencia. | Validación del ciclo. |
| BR-10 | Cada póliza admite como máximo una propuesta de renovación. | Índice único y control de servicio. |

### Siniestro y evidencia

| # | Regla | Aplicación |
|---|---|---|
| BR-11 | La fecha del evento debe estar cubierta por la póliza. | Validación del aviso. |
| BR-12 | El análisis debe preceder a la decisión humana. | Estados explícitos. |
| BR-13 | Una señal de fraude no decide elegibilidad. | Solo indicio de revisión. |
| BR-14 | Solo un siniestro aprobado admite pago simulado. | Control de estado. |
| BR-15 | El contenido del documento no se almacena. | Solo metadatos y checksum. |


---

</details>

## ✅ Requisitos Funcionales

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

La prioridad y el estado describen el comportamiento local implementado. Los elementos planificados siguen visibles para no sugerir producción.

| ID | Requisito | Prioridad | Estado |
|---|---|---|---|
| RF-01 | Listar productos activos y coberturas configuradas. | 🔴 Alta | ✅ Implementado |
| RF-02 | Crear producto con tasa, ramo, deducible y coberturas. | 🔴 Alta | ✅ Implementado |
| RF-03 | Publicar versión nueva sin reescribir cotizaciones previas. | 🔴 Alta | ✅ Implementado |
| RF-04 | Crear propuesta directa o por corredor con riesgo validado. | 🔴 Alta | ✅ Implementado |
| RF-05 | Calcular prima con factores y contribuciones identificados. | 🔴 Alta | ✅ Implementado |
| RF-06 | Aprobar, derivar o rechazar con reglas demo versionadas. | 🔴 Alta | ✅ Implementado |
| RF-07 | Registrar decisión y motivo humano en cotización derivada. | 🔴 Alta | ✅ Implementado |
| RF-08 | Emitir cotización aprobada como póliza activa. | 🔴 Alta | ✅ Implementado |
| RF-09 | Registrar endoso y factura de ajuste de prima. | 🟡 Media | ✅ Implementado |
| RF-10 | Iniciar renovación vinculada con evaluación nueva. | 🟡 Media | ✅ Implementado |
| RF-11 | Cancelar y registrar reembolso simulado de prima no consumida. | 🟡 Media | ✅ Implementado |
| RF-12 | Programar cuotas y simular cobro. | 🔴 Alta | ✅ Implementado |
| RF-13 | Abrir siniestro validando fecha y monto en póliza. | 🔴 Alta | ✅ Implementado |
| RF-14 | Analizar, solicitar datos, decidir, pagar y cerrar siniestro. | 🔴 Alta | ✅ Implementado |
| RF-15 | Registrar metadatos sin retener cuerpo de documento. | 🟡 Media | ✅ Implementado |
| RF-16 | Asignar tareas y añadir o liberar reservas. | 🟡 Media | ✅ Implementado |
| RF-17 | Registrar señales solo para revisión humana. | 🟡 Media | ✅ Implementado |
| RF-18 | Configurar canales y tratados sintéticos. | 🟡 Media | ✅ Implementado |
| RF-19 | Crear y resolver solicitudes de asegurados. | 🟡 Media | ✅ Implementado |
| RF-20 | Consultar agregados actuariales demo con advertencias. | 🟡 Media | ✅ Implementado |

---

</details>

## ⚡ Requisitos No Funcionales

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

El servicio local prioriza comportamiento predecible, solicitudes acotadas y errores explicables.

| ID | Categoría | Requisito | Meta |
|---|---|---|---|
| RNF-01 | ⚡ Ejecución | Solo biblioteca estándar Python en runtime. | Python 3.12+ |
| RNF-02 | 🔐 Red | Solo permite bind loopback. | 127.0.0.1 / localhost |
| RNF-03 | 🔐 Entrada | El cuerpo JSON tiene tamaño máximo fijo. | 64 KiB |
| RNF-04 | 🔐 Host | API rechaza Host no local. | Dos nombres locales |
| RNF-05 | 🔁 Reintento | Estado y respuesta se confirman juntos. | Una transacción SQLite |
| RNF-06 | 🔐 Privacidad | Texto y datos personales se redactan en auditoría. | Al crear evento |
| RNF-07 | 🔐 Autorización | Toda ruta JSON exige ámbito nombrado. | Denegar por defecto |
| RNF-08 | 🔐 Canal | Datos de corredor se filtran por canal. | Lectura y escritura |
| RNF-09 | 📑 Persistencia | SQLite activa claves foráneas y WAL. | Base local |
| RNF-10 | 🧪 Pagos | No se envía transacción a proveedor. | Estado SIMULATED |
| RNF-11 | ♿ Navegador | Formularios etiquetados y navegación teclado. | HTML adaptable |
| RNF-12 | 🧭 Navegador | CSP restringe scripts, estilos y conexión al origen. | Cabecera HTTP |
| RNF-13 | 📊 Informe | Métricas declaran método proxy sintético. | Cada informe |
| RNF-14 | 🪵 Logs | Logs llevan ID sin valores del cuerpo. | Límite HTTP |
| RNF-15 | 🔧 Recuperación | CLI comprueba consistencia de base. | Comando `check` |

---

</details>

## 🗄️ Modelo de Datos

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

El esquema normaliza registros operativos y vincula actividad de póliza y siniestro a sus entidades principales.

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

| Registro | Persistencia | Comportamiento principal |
|---|---|---|
| products / coverages | SQLite | Tasa, límites, requisitos y versión vigente. |
| customers | SQLite | Identidad sintética; vista enmascarada por rol. |
| proposals / proposal_coverages | SQLite | Riesgo, corredor, límites elegidos y estado. |
| quotes | SQLite | Prima, decisión, factores JSON, motivo y versiones. |
| policies / endorsements | SQLite | Número, estado, cambios y vínculo de renovación. |
| invoices / installments | SQLite | Total, vencimiento, cobro y referencia simulada. |
| claims / reserves / fraud_signals | SQLite | Estado, análisis versionado, movimientos y señales de revisión. |
| documents / adjuster_tasks | SQLite | Metadatos y tareas, sin cuerpo de archivo. |
| treaties / allocations | SQLite | Condiciones, prima cedida y prima retenida. |
| service_cases | SQLite | Solicitud de soporte y estado de resolución. |
| audit_events / idempotency_records | SQLite | Trilha redactada y respuesta de repetición. |

Foreign keys are enabled for each connection. Write commands use `BEGIN IMMEDIATE`; failed validation rolls the whole command back.

---

</details>

## 🔄 Flujos del Sistema

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

Los diagramas representan estados implementados y la frontera de decisión humana.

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
  Note over API,DB: Una cotización aprobada crea póliza, cuotas y asignación de tratado.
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
  Note over Adjuster,API: Una persona revisa el siniestro antes de que el simulador local lo liquide.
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

## 🔐 Seguridad

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

Estos controles sirven para una demo sintética de loopback. No preparan el servicio para datos reales o despliegue externo.

### Implemented Controls

| Control | Implementación | Efecto |
|---|---|---|
| Bearer por rol | `access.ROLE_SCOPES` | Tokens demo resuelven ámbitos; desconocidos fallan. |
| Titularidad | Uniones de propuesta | Rutas de corredor filtran canal en listas y detalles. |
| Vista personal | `protect_customer_fields` | Correo, teléfono, ID y nombre se enmascaran sin ámbito PII. |
| Redacción | `mask_pii` | Claves PII y texto libre común quedan redactados. |
| Host y cuerpo | `server.LocalHandler` | Valida Host local y limita JSON a 64 KiB. |
| Política web | Cabecera CSP | Origen propio para script, estilo y conexión; niega frame. |
| Repetición | Tabla idempotencia | Actor, ruta, clave y hash se confirman juntos. |
| Estados | Servicios de dominio | Transición inválida retorna conflicto. |

### Known Security Limitations

> [!WARNING]
> This demo is limited to synthetic information on the same computer. Do not expose it to external networks.

| Limitación | Riesgo | Mitigación |
|---|---|---|
| Credenciales | Tokens demo son fijos en el código local. | No exponer la red. |
| Almacenamiento | SQLite no cifra datos personales en reposo. | Usar solo datos sintéticos. |
| Transporte | HTTP sin TLS por el bind local. | No desplegar externamente. |
| Identidad | Tokens no son cuentas ni autenticación productiva. | Reemplazar antes de piloto. |
| Ciclo de privacidad | No existe exportación o borrado de titulares. | No ingresar datos reales. |
| Retención | Auditoría e idempotencia no tienen purga automática. | Definir política antes de desplegar. |

---

</details>

## 🚀 Instalación y Ejecución

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

Ejecute comandos desde la carpeta del proyecto. La base predeterminada aparece bajo `var/`, que está ignorada.

### Prerequisites

- Python 3.12 o posterior
- Módulo SQLite de Python
- Navegador moderno
- Node.js solo para comprobación opcional de JavaScript

### Build

```powershell
# Analizar módulos Python y pruebas
python -m compileall -q insurance_core tests tools

# Revisar JavaScript con Node.js, si está instalado
node --check web/app.js

# Ejecutar pruebas de comportamiento y HTTP
python -m unittest discover -s tests -v
```

### Execution

```powershell
# Crear datos sintéticos y consultar conteos
python -m insurance_core.main seed

# Iniciar API y consola local
python -m insurance_core.main serve

# Abrir http://127.0.0.1:8765 en el navegador

# Comprobar integridad y claves foráneas
python -m insurance_core.main check
```

### Commands and side effects

| Comando | Finalidad | Efecto |
|---|---|---|
| `serve` | Inicia API HTTP y consola local. | Crea/usa `var/insurance.db`. |
| `seed` | Inserta producto y registros sintéticos una vez. | Inserciones repetibles. |
| `check` | Comprueba integridad y claves foráneas SQLite. | Lee metadatos. |
| `python -m unittest discover -s tests -v` | Ejecutar 59 métodos de prueba automatizados. | Usa bases temporales. |
| `python tools/audit_scale.py` | Lista archivos sobre/bajo límites. | Inventario de solo lectura. |

### Build configuration

| File | Configuration | Effect |
|---|---|---|
| `pyproject.toml` | Python >= 3.12; no third-party dependencies. | Installs `insurance-core` console command. |
| `insurance_core.store.SCHEMA` | SQLite tables, foreign keys, and indexes. | Creates local durable schema. |
| `--host` / `--port` | Loopback host and TCP port. | Remote bind names are rejected. |
| `--db` | Explicit path or project-local `var/insurance.db`. | Selects SQLite file. |

---

</details>

## 🧪 Pruebas Automatizadas

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

La suite `unittest` cubre resultados de servicios y HTTP real con SQLite temporal aislado.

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

| Archivo de prueba | Cobertura | Isolation |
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

## 📊 Métricas & Monitoreo

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

El inventario se genera desde el árbol y el auditor de escala. Excluye documentación, configuración, estilos, cachés y bases runtime.

### Codebase metrics

| Métrica | Valor | Definition |
|---|---|---|
| Archivos candidatos | 1005 | Auditor candidates under source, tests, tools, and browser script roots. |
| Archivos con 101+ líneas | 1005 | Each has at least 101 effective non-comment lines. |
| Archivos bajo 101 líneas | 0 | Listed individually by `python tools/audit_scale.py`. |
| Líneas de archivos aprobados | 126653 | Sum of effective lines in passing files. |
| Métodos de prueba | 59 | Test methods discovered from `tests/test_*.py`. |
| Scale requirement | MET | Requires 1,001 passing files and no short candidate. |

### Runtime signals

| Signal | Source |
|---|---|
| Cartera | Conteos por estado en `/api/overview`. |
| Cobros | Cuotas y saldo pendiente en `/api/reports/billing`. |
| Trabajo | Tareas y vencimientos para operaciones y ajustadores. |
| Auditoría | Actor, rol, acción, entidad, detalles seguros y fecha UTC. |
| Base | Integridad, claves foráneas, WAL y conteo de tablas. |
| Solicitud HTTP | ID, actor autenticado, rol, método, ruta, estado y repetición. |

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
| 200 | Lectura o cambio completado. |
| 201 | Recurso nuevo creado. |
| 400 | Solicitud mal formada o falta clave idempotente. |
| 401 | Bearer ausente o inválido. |
| 403 | Rol sin el ámbito requerido. |
| 404 | Recurso no existe en la vista del usuario. |
| 409 | Conflicto, estado repetido o hash distinto. |
| 413 | Cuerpo JSON supera 64 KiB. |
| 422 | Falló validación. |
| 500 | Fallo interno con ID de solicitud. |

---

</details>

## ⚠️ Limitaciones Conocidas

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

El proyecto demuestra un flujo local completo, no un sistema regulado de administración de seguros.

> [!IMPORTANT]
> The rating and actuarial figures are synthetic examples; they are not professional advice or validated production rules.

| Category | Issue | Status |
|---|---|---|
| Actuaría | Factores e índices usan supuestos ilustrativos. | Alcance intencional |
| Distribución | Los corredores son registros sintéticos locales. | Sin adaptador externo |
| Pagos | Cobros e indemnizaciones solo generan referencias simuladas. | Sin transferencias |
| Siniestros | Señales no predicen ni rechazan automáticamente. | Revisión humana |
| Documentos | Solo metadatos de muestra textual; no hay binarios. | Almacenamiento ausente |
| Autenticación | Tokens estáticos no son identidades gestionadas. | Reemplazar antes de despliegue |
| Privacidad | Sin cifrado SQLite ni herramientas de retención. | Solo datos sintéticos |
| Operaciones | Sin cola distribuida, SLA o alertas externas. | Proceso local |
| Reservas | El proxy de pérdidas no es estimación actuarial. | No certificado |
| Escala | El inventario exacto lo emite `audit_scale.py`. | Solo cumple si auditor lo confirma |

> [!TIP]
> Para un futuro piloto, reemplace identidad y pagos simulados; después defina retención y obtenga revisión independiente de las reglas de prima.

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
“Una decisión inspira confianza cuando la evidencia está a la vista.”
```

</div>
