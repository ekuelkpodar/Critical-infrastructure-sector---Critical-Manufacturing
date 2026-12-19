# Critical Manufacturing Intelligence Atlas

**Understanding, Visualizing and Protecting America's Critical Manufacturing Infrastructure** · Applied Insight · Sector 04 of the 16 U.S. critical infrastructure sectors

A working web application for learning about the U.S. Critical Manufacturing Sector: the four CISA subsectors (Primary Metals, NAICS 331; Machinery, 333; Electrical Equipment, Appliance and Component, 335; Transportation Equipment, 336), what they make, where the industry is concentrated (at state level), how production and supply chains connect to the other fifteen sectors, and how manufacturers keep plants safe, secure and resilient. It is built for students, engineers, defenders, researchers and policymakers.

It reuses the architecture, design system and rules of the Applied Insight **Chemical Intelligence Atlas** (Sector 01) and adds interfaces for the planned unified 16-sector platform and its Network Dynamics Engine (see [ARCHITECTURE.md](ARCHITECTURE.md#interfaces-for-the-unified-16-sector-platform-and-the-network-dynamics-engine)).

It is deliberately **not** a facility directory or a reconnaissance tool: there are no facility locations, inventories, network details or security assessments of real organisations anywhere in it. See [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md).

![National overview: KPI cards with period, scope, source and verification date](docs/screenshots/overview.png)

## Screenshots

All screenshots are of the running application with the data committed in this repository. Regenerate them with `node scripts/capture-screenshots.mjs` while the app is running.

| | |
|---|---|
| **Subsector intelligence** — the four subsectors side by side: CBP establishments, employment and payroll, Federal Reserve production and capacity utilization.<br>![Subsector intelligence](docs/screenshots/subsectors.png) | **Products and components** — 39 critical products, from power transformers to bearings, with inputs, supply chain and cybersecurity considerations.<br>![Product profile for power transformers](docs/screenshots/product.png) |
| **Geographic atlas** — state-level choropleth, ranking and accessible table. No facility locations.<br>![Geographic atlas](docs/screenshots/atlas.png) | **Simulation laboratory** — seeded synthetic models of a fictional supplier network with uncertainty bands and sensitivity analysis.<br>![Simulation laboratory](docs/screenshots/simulation.png) |
| **Knowledge graph** — guided paths through categories; every relationship carries its source.<br>![Knowledge graph](docs/screenshots/graph.png) | **Supply chain** — nine tiers from raw materials to end users, industry categories only, each link labelled with its evidence status.<br>![Supply chain Sankey diagram](docs/screenshots/supply-chain.png) |
| **Cyber defense library** — 49 defensive controls organised by NIST CSF 2.0 function.<br>![Cyber defense control library](docs/screenshots/cyber-defense.png) | **Industrial safety** — lockout/tagout, machine guarding, robot safety, combustible metal dust, molten metal.<br>![Industrial safety](docs/screenshots/industrial-safety.png) |
| **Maturity self-assessment** — private, 13 domains, radar profile and improvement roadmap.<br>![Security maturity self-assessment](docs/screenshots/assessment.png) | **Regulatory library** — CMMC, NIST SP 800-171, OSHA, EAR/ITAR, Section 232 and more, each with a legal status and verification date.<br>![Regulatory library](docs/screenshots/regulations.png) |
| **Learning academy** — 24 courses with quizzes and progress tracking.<br>![Learning academy](docs/screenshots/academy.png) | |

Light and dark themes are both supported ([overview in the light theme](docs/screenshots/overview-light.png)).

## What is in it

| Area | Modules |
|---|---|
| Explore | National overview (sector KPIs with full provenance), industry ecosystem, state-level geographic atlas, knowledge graph (676 nodes, 3,933 relationships), cross-sector dependencies |
| Industry | Subsector intelligence, one page per subsector, 165-code NAICS taxonomy, 39 products and components, 19 generic facility types, 74 organisations |
| Intelligence | Supply chain (51 categories in nine tiers, 93 links), raw and critical materials (20), production statistics (Fed G.17), trade (status and qualitative context), economy, environment (EPA TRI aggregates) |
| Security and safety | Industrial technology (29 IT/OT systems: PLCs, CNC, robots, MES …), 13 cyber threat categories, 49 defensive controls by NIST CSF 2.0 function, physical security, 18 industrial safety topics, 12 incident case studies, 29 regulations and standards with legal status, emergency preparedness, resilience, a private maturity self-assessment |
| Research and simulation | Four synthetic simulation models of a fictional supplier network with sensitivity analysis, research index (OpenAlex), emerging technologies |
| Learn | 24 courses (58 lessons, 116 quiz questions), reports and shareable collections, a cited assistant |
| Data and administration | Source registry (99 sources), datasets, pipeline, review queue, roles, audit log |

Real data loaded today (snapshots dated 2026-12-19): Census County Business Patterns 2017–2023 for NAICS 331/333/335/336 and their industry groups, nationally and by state, with computed sector totals; Federal Reserve G.17 industrial production and capacity utilization, monthly 2000–November 2026; EPA TRI 2019–2024 aggregated to state and national totals; OpenAlex publications. BLS series and Census trade are **not** loaded (adapters written; see [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md)) and the app shows them as "not available" rather than estimating. Sample values were recomputed from the publishers' raw files and match exactly ([docs/SOURCE_VERIFICATION.md](docs/SOURCE_VERIFICATION.md)).

### For the unified platform

- `GET /api/v1/sector` — sector manifest (`ci-sector-manifest/1.0`: number 04, NAICS roots, subsectors, datasets, key namespace).
- `GET /api/v1/network/export` — knowledge graph, supply chain and cross-sector links as one network (`ci-network/1.0`) with namespaced node ids (`critical-manufacturing/<prefix>:<slug>`) and shared `sector:*` nodes, ready for the Network Dynamics Engine.
- `ATLAS_SECTOR` selects the sector configuration; `critical-manufacturing` is the default and the `chemical` configuration is retained.

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/) (it installs Python 3.11 for you), Node 22 and pnpm.

```bash
pnpm setup        # uv sync, pnpm install, create the database, load seeds and data snapshots
pnpm dev:api      # terminal 1 - API on http://127.0.0.1:8000  (docs at /api/docs)
pnpm dev:web      # terminal 2 - web app on http://localhost:3000
```

No configuration is needed: the default database is a SQLite file at `data/atlas.db` and all data comes from snapshots committed under `data/seeds/`. To use PostgreSQL, an AI model for the assistant or a Census API key, copy `.env.example` to `.env`.

```bash
ATLAS_DATABASE_URL=postgresql://localhost/atlas uv run atlas migrate && uv run atlas seed
uv run atlas ingest g17        # refresh a dataset: cbp | g17 | tri | openalex | bls | trade (new version waits for review)
docker compose up --build      # PostgreSQL + API + web (see infrastructure/README.md for its status)
```

To get an administrator account, set `ATLAS_BOOTSTRAP_ADMIN_EMAIL` before registering with that address, or run `uv run atlas set-role <email> administrator`.

## Tests

```bash
pnpm test:api     # 80 pytest tests: rules, parsers (CBP, G.17, TRI, BLS), sector totals, manifest and network export, API, auth, privacy isolation
pnpm test:web     # 12 Vitest unit tests
pnpm test:e2e     # 87 Playwright tests: every route, key flows, axe accessibility (light and dark), mobile
pnpm typecheck && uv run ruff check .
uv run python scripts/verify_sources.py   # source reachability and raw-file spot-checks (needs network)
```

Without a system Chrome, point Playwright at a Chromium binary: `ATLAS_E2E_CHROMIUM=/path/to/chrome CI=1 pnpm test:e2e -- --trace off`.

## Repository layout

```
apps/api            FastAPI application, CLI (`atlas`), seed loader
apps/web            Next.js application (App Router)
packages/sector-core   settings, database models, publication workflow, disclosure rules, sector registry
packages/ui, types, visualizations   shared React primitives, TypeScript contracts, chart/map/graph components
services/ingestion  source adapters and validation      services/analytics   observation queries, assessment scoring
services/knowledge-graph  graph builder                 services/simulation  simulation models
services/research   search index and assistant
data/seeds          registry, content (YAML) and dated data snapshots      data/synthetic  fictional examples
database/migrations Alembic migrations                   database/schemas    exported PostgreSQL schema
tests/api, tests/e2e    automated tests                  infrastructure      Dockerfiles
docs                design system, screenshots and the GitHub Pages project page (docs/index.html)
```

## Documentation

[ARCHITECTURE.md](ARCHITECTURE.md) · [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (status of everything, including what is unfinished) · [METHODOLOGY.md](METHODOLOGY.md) · [DATA_SOURCES.md](DATA_SOURCES.md) · [DATA_DICTIONARY.md](DATA_DICTIONARY.md) · [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md) · [SECURITY.md](SECURITY.md) · [PRIVACY.md](PRIVACY.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md) · [docs/SOURCE_VERIFICATION.md](docs/SOURCE_VERIFICATION.md) · [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md)

## Important notices

Educational and research use. Not legal, safety, security or compliance advice. Statistics are dated observations from the cited sources with the limitations stated beside them; verify against the source before relying on a figure. The maturity self-assessment is a platform-specific educational tool, not a NIST certification or a regulatory determination.
