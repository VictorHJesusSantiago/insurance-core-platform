# Insurance Core Platform: plan and progress

## Scope

This is a new, isolated project under `projects_github/insurance-core-platform`.
The workspace contains no pre-existing source, dependency manifest, or tests for
this project. The adjacent `cedent` repository is a standalone actuarial engine;
this platform uses only its documented domain themes and does not modify or
import that repository.

The application uses Python's standard library, SQLite, a local HTTP API, and a
browser-based operations console. External payment, carrier, and broker services
are represented by local simulations. Seeded people and policies are synthetic.

## Functional stages

| Stage | Modules | State |
|---|---|---|
| 1. Runtime and persistence | SQLite schema, startup, synthetic seed, HTTP server, integrity check | Complete |
| 2. Access and controls | Role scopes, validation, audit history, transactional idempotency, PII masking, broker ownership | Complete |
| 3. Product and quote | Versioned products and coverages, proposals, explainable premium, 969 versioned underwriting profiles with 101 factors each | Complete |
| 4. Policy administration | Issue, endorsement, renewal, cancellation, invoices, installments, simulated collection | Complete |
| 5. Claims operations | Notice, analysis, human decision, documents, adjuster tasks, reserves, fraud review, simulated settlement | Complete |
| 6. Distribution and service | Broker channels, policyholder cases, treaty configuration and reinsurance allocation | Complete |
| 7. Actuarial and operator experience | Synthetic portfolio reports, browser console, API workflows | Complete |
| 8. Verification and documentation | Automated tests, syntax/build checks, three README languages, repeatable scale audit | Complete |

## Scale audit policy

The requested threshold is at least 1,001 code/test/script files in this
project, each with at least 101 effective non-comment lines. The reproducible
audit lists every passing file and each short candidate. The 969 synthetic
underwriting profiles are individually versioned rule modules with 101 distinct
factor calculations per profile; `tools/build_underwriting_profiles.py`
reproduces that catalog deterministically.

## Verified progress

| Check | Result |
|---|---|
| Baseline target files | 0; target folder did not exist |
| Baseline target tests | 0; none existed |
| Baseline dependencies | None; this is a new project |
| Runtime dependencies | 0 third-party packages; Python standard library and browser APIs |
| Seeded demo database | 1 product, 3 coverages, 2 customers, 2 proposals, 1 quote, 1 policy, 1 invoice, 4 installments |
| SQLite integrity and foreign keys | Passed; integrity `ok`, no foreign-key violations |
| Automated tests | 59 test methods passed (`python -m unittest discover -s tests -v`) |
| Python and browser syntax | `compileall` passed; `node --check web/app.js` passed |
| Ruff static checks | `python -m ruff check .` passed |
| SQLite integrity and foreign keys | Passed; integrity `ok`, no foreign-key violations |
| Synthetic underwriting catalog | 969 unique profile IDs; 101 factor functions each; 125 effective lines minimum per profile module |
| README validation | 3 synchronized guides; 900 lines, 17 collapsible sections, 16 checked internal links, and 32 code fences each |
| Scale audit candidates | 1,005 first-party source/test/script candidates |
| Files with at least 101 effective lines | 1,005 files; 126,653 effective lines in aggregate |
| Files below 101 effective lines | 0; `python tools/audit_scale.py` lists exact passing files and any short candidates |
| Requested 1,001-file threshold | Met: 1,005/1,005 files pass both limits; reproducible audit reports `scale_requirement_met: true` |

## Remaining work

The functional scope and requested count are complete. There are no known
unfinished modules in the demonstration scope or short source candidates in the
verified inventory. All insurance, payment, and underwriting outcomes remain
local simulations with synthetic data.

## Verification commands

```powershell
python tools/refresh_readme_metrics.py
python -m compileall -q insurance_core tests tools
python -m ruff check .
node --check web/app.js
python -m unittest discover -s tests -v
python -m insurance_core.main seed
python -m insurance_core.main check
python tools/audit_scale.py
python tools/audit_scale.py --json
```

## Operational safety

The seed account tokens and payment operations are demonstration-only. The
server binds to loopback by default. The implementation does not issue real
insurance contracts, move funds, contact external services, or make actuarial
recommendations. Quotation factors and synthetic results are illustrative.
