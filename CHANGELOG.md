# Changelog

## 0.2.0 — 2026-12-19 (unreleased) — Critical Manufacturing (Sector 04)

Converted the Chemical Intelligence Atlas into the Critical Manufacturing Intelligence Atlas.

### Added
- Sector configuration for Critical Manufacturing (NAICS 331, 333, 335, 336) with a per-sector ingestion profile; `ATLAS_SECTOR` defaults to `critical-manufacturing`.
- Federal Reserve G.17 adapter (industrial production and capacity utilization, monthly) and the `percent of capacity` unit.
- Computed sector totals for CBP and TRI, published only when every subsector value is published.
- Snapshots: CBP 2017–2023 (30,576 observations), G.17 2000–2026 (6,460), TRI 2019–2024 (13,584), OpenAlex (106 works).
- Products and components table (39), subsector intelligence page, four subsector pages, industrial safety module, nine-tier supply chain, manufacturing guided paths, cross-sector flows, 165-code taxonomy and all content rewritten for manufacturing.
- `GET /api/v1/sector` (sector manifest) and `GET /api/v1/network/export` (namespaced network for the unified platform and Network Dynamics Engine).
- `scripts/verify_sources.py` and `docs/SOURCE_VERIFICATION.md`; `ATLAS_E2E_CHROMIUM` option for Playwright.
- Tests for the G.17 parser, sector totals, TRI sector aggregation, the manifest and the network export.

### Removed
- Chemical-sector content and snapshots (chemicals, chemical families, fertilizer, Economic Census highlights, FAOSTAT, CDR, PubChem). The chemical configuration and adapters remain in code.

### Not done
- BLS series and Census trade are configured but not loaded (see IMPLEMENTATION_PLAN.md).

## 0.1.0 — 2026-12-15 (unreleased)

First working version.

### Added
- FastAPI backend with a 49-table schema, Alembic migration, SQLite and PostgreSQL support, and the `atlas` CLI (migrate, seed, ingest, review, set-role, serve).
- Publication workflow, data classifications, role-based access and a server-side disclosure layer.
- Ingestion adapters for Census County Business Patterns, BLS, FAOSTAT, EPA TRI, PubChem, OpenAlex and Census international trade (the last not yet run), with validation, versioned snapshots and a review queue.
- Seed content: 55 industries, 54 chemicals, 49 security controls, 29 technologies, 13 threat categories, 15 process-safety topics, 38 guidance topics, 12 incident case studies, 20 regulatory documents, 69 organisations, 24 courses; knowledge graph of 546 nodes and 2,625 edges.
- Next.js application with 36 modules: dashboard, taxonomy, encyclopedia with 3D structures, state atlas, knowledge graph, supply chain, cross-sector explorer, statistics explorers, security and safety libraries, simulation laboratory, research index, academy, reports and sharing, assistant, private self-assessment, data registry, administration.
- Accounts with sessions, CSRF protection, rate limiting, audit log and account deletion.
- Test suites: 68 API tests, 12 unit tests, 84 end-to-end, accessibility and mobile tests.
- Documentation set, CI workflow (passing on GitHub Actions) and a Docker Compose stack (not yet run).
- README screenshots (`scripts/capture-screenshots.mjs`) and a static project page for GitHub Pages (`docs/index.html`).

### Fixed during verification
- Region code columns were too narrow for census-region codes on PostgreSQL.
- Charts could take their first paint with light-theme colours in dark mode.
- The assistant's request screen missed some instruction-override phrasings.
- Small touch targets in related-link lists; horizontal overflow on the overview page at phone width.
- Uvicorn's access log recorded query strings; it is now disabled in favour of the path-only structured log.
- Deleting an account now also deletes that user's published collections.
- A fresh clone could not build the web app because `apps/web/public/` did not exist (found by the first CI run).
- Radar chart axis labels were clipped in narrow cards; long names now wrap.
