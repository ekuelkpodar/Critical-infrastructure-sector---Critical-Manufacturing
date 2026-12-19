# Implementation plan and status

Source of truth for what is **done and tested**, **done but not fully tested**, **pending** and **blocked**. Last updated 2026-12-19.

Legend: ✅ implemented and covered by automated tests · 🟡 implemented, checked by hand or only partly tested · ⬜ not implemented · ⛔ blocked on something external.

## Scope and basis

The Critical Manufacturing Intelligence Atlas implements **CISA Sector 04** on the architecture, design system and rules of the Applied Insight Chemical Intelligence Atlas (Sector 01, `ekuelkpodar/Critical-infrastructure-sector---Chemical`), which was copied in and converted.

**Assumption to confirm:** the request referred to a specification file, `Critical-Manufacturing-Atlas-Claude-Code.md`. It was not in this repository, the chemical repository, or any other location searched. The scope below follows the request text (four subsectors, industry datasets, knowledge graphs, industrial technology education, supply chain visualisation, defensive cybersecurity, simulation laboratory, learning academy, 16-sector compatibility) and the chemical blueprint's module set. If the specification lists anything not covered here, it is not yet done.

## Verification performed (2026-12-19)

| Check | Result |
|---|---|
| `uv run pytest tests/api` on SQLite | 80 passed |
| Same suite on PostgreSQL | **Not run** in this environment (no PostgreSQL server). The schema is unchanged from the blueprint, which passed on PostgreSQL 14 and 17 |
| `pnpm test:web` (Vitest) | 12 passed |
| `pnpm test:e2e` (Playwright, preinstalled Chromium via `ATLAS_E2E_CHROMIUM`) | 87 passed: 50 routes render without errors; 9 user flows; axe WCAG 2.2 AA scan of 9 pages in light and dark themes with no serious or critical violations; 9 mobile-viewport layout checks and the mobile navigation drawer |
| `pnpm typecheck`, `uv run ruff check .` | clean |
| `next build` | succeeds |
| `atlas seed` | 0 warnings (no dangling references) |
| `scripts/verify_sources.py` — data spot-checks | 14 of 14 values recomputed from the publishers' raw files match the snapshots exactly (CBP 2023 establishments, employment and payroll for 331/333/335/336; G.17 latest month for G336 production and G331 capacity utilization) |
| `scripts/verify_sources.py` — URL reachability | 97 URLs checked: 71 reachable, 24 refused automated requests (OSHA, ISO, IATF, GitHub — status 403; not shown to be missing), 2 not found and then corrected (DOE critical materials page; A3 robot safety page, now the A3 announcement of ANSI/A3 R15.06-2025). Details in `docs/SOURCE_VERIFICATION.md` |
| Time-sensitive claims re-checked against primary pages | NIST SP 800-82 Rev. 4 initial public draft (published 2026-09-21, comments closed 2026-11-30); NIST IR 8183 Rev. 2 initial public draft (2025-09-29); ANSI/A3 R15.06-2025 replacing R15.06-2012 |
| Manual browser review | Overview, subsectors, supply chain, cross-sector, knowledge graph, product page (desktop, light and dark) |

Not verified: PostgreSQL run of this version; GitHub Actions on this repository; Docker images; Firefox and Safari; screen readers; the generative assistant path (no API key); load testing.

## Phase 1 — Foundation and sector configuration

| Item | Status |
|---|---|
| Monorepo, settings (`ATLAS_SECTOR=critical-manufacturing` default), CLI | ✅ |
| `SectorConfig` + `IngestionProfile` for Critical Manufacturing (Sector 04) and Chemical (Sector 01); adapters read the active profile | ✅ |
| Schema (unchanged from blueprint: 49 tables + 4 views), publication workflow, disclosure layer | ✅ |
| Source registry (99 sources incl. content-file sources), 7 datasets, 18 metrics | ✅ |
| Applied Insight design system, shell ("Sector 04 of 16"), 7 groups / 35 modules, command palette, light/dark | ✅ |
| Docker Compose, Dockerfiles, CI workflow | 🟡 carried over from the blueprint, **not run** for this repository |

## Phase 2 — Core intelligence

| Item | Status |
|---|---|
| National overview: sector totals (establishments, employment, payroll), employment by subsector, G.17 production and capacity utilization by subsector, TRI sector totals, unavailable indicators with reasons | ✅ |
| Subsector intelligence page (`/subsectors`) and four subsector pages (`/segments/primary-metals`, `machinery`, `electrical-equipment`, `transportation-equipment`) plus 12 further segment profiles | ✅ |
| NAICS taxonomy: 165 codes under 331/333/335/336 (NAICS 2022, checked against the official Census file), with CBP and G.17 statistics per industry | ✅ |
| Products and components: 39 profiles with NAICS codes | ✅ |
| Facility types (19, generic), organisations (74), raw and critical materials (20), ecosystem categories (12) | ✅ |
| County Business Patterns 2017–2023, national and state, 3- and 4-digit codes, sector totals computed only when all four parts are published | ✅ |
| Federal Reserve G.17 industrial production and capacity utilization, monthly 2000–2026-11, 14 series (new adapter `fed_g17`) | ✅ |
| EPA TRI 2019–2024: state and national totals by subsector, national by industry group, sector totals; small cells suppressed | ✅ |
| Geographic atlas defaulting to the sector total | ✅ |
| **BLS CES employment and PPI** (`bls` adapter configured with 331/333/335/336 series) | ⛔ BLS API returned a daily-threshold refusal and `bls.gov` returned 403 from this environment. Retry `atlas ingest bls` from another network or after the daily limit resets; BLS v2 registration-key support is not implemented |
| **Census international trade by NAICS** (`trade` adapter configured) | ⛔ needs `ATLAS_CENSUS_API_KEY`. The trade page says so and links qualitative context (Section 232, EAR, ITAR, transformer supply) |
| Census M3 shipments/orders, Annual Survey of Manufactures, Economic Census, USGS mineral commodity data, BEA input-output | ⬜ registered as sources where cited; not ingested |

## Phase 3 — Relationships

| Item | Status |
|---|---|
| Knowledge graph: 676 nodes, 3,933 edges, per-edge source/evidence/confidence; five manufacturing guided paths (ore to automobile, powering the grid, defending the factory floor, combustible metal dust, critical minerals to batteries) | ✅ |
| Supply chain: 51 categories in nine tiers (raw materials → primary processing → components → systems → OEM products → distribution → end users → recovery, plus supporting services), 93 links with evidence status, 8 resilience strategies, tiered Sankey | ✅ |
| Cross-sector explorer: 15 sector relationships, 38 directional flows | ✅ |
| `GET /sector` manifest and `GET /network/export` (`ci-network/1.0`, namespaced ids, shared `sector:*` nodes) for the unified platform and Network Dynamics Engine | ✅ |
| Quantified flows | ⬜ widths uniform and labelled as such |

## Phase 4 — Security, safety and resilience

| Item | Status |
|---|---|
| Industrial technology: 29 systems (PLC, SCADA, DCS, HMI, CNC, safety PLCs, MES, historian, robots/cobots, AMRs, machine vision, IIoT, edge, private 5G, digital twins, additive …) | ✅ |
| 13 threat categories and 49 defensive controls (NIST CSF 2.0 functions) rewritten for manufacturing | ✅ |
| Industrial safety: 18 topics (LOTO, machine guarding, robot safety, functional safety, combustible metal dust, molten metal, hot work, silica, hexavalent chromium, arc flash …) | ✅ |
| Incident library: 12 case studies (Norsk Hydro, Honda, Toyota supplier, German steel mill, JLR 2025, Hoeganaes, AL Solutions, Hayes Lemmerz, Renesas Naka, chip shortage, Tohoku, Ever Given) | ✅ |
| Regulatory library: 29 documents (CMMC phased rollout, NIST SP 800-171/800-82/IR 8183, CISA CPGs, ISA/IEC 62443, OSHA standards, NFPA 660/70E, EPA NESHAP/TRI, EAR, ITAR, Section 232, FAA Part 21, FMVSS, ISO 9001, IATF 16949, AS9100, ANSI/A3 R15.06 …) with legal status and verification date | ✅ |
| Physical security, emergency preparedness, resilience (30 topics) | ✅ |
| Private maturity self-assessment adapted to manufacturing (13 domains, 52 practices) | ✅ |

Content is original educational summary text citing public sources, written with automated assistance. It has **not** been reviewed by subject-matter experts or counsel.

## Phase 5 — Research, simulation and learning

| Item | Status |
|---|---|
| Simulation lab: four synthetic models reframed for manufacturing (tier-1 supplier disruption, parts bullwhip, supplier → plant → OEM network redundancy, line recovery queue) | ✅ |
| Research index: 106 OpenAlex works in 8 manufacturing themes | ✅; 🟡 relevance — the most-cited results include broad surveys (IoT, machine learning) |
| Learning academy: 24 courses, 58 lessons, 116 quiz questions | ✅ |
| Assistant: retrieval mode with manufacturing guardrails (declines defeat of guards/interlocks, intrusion techniques, targeting) | ✅ |
| Assistant: generated answers | 🟡 implemented, never exercised (no key) |

## Phase 6 — Sharing, administration and hardening

Unchanged from the blueprint: accounts, CSRF, roles, review queue, audit log, collections restricted to public routes (✅); password reset, MFA, shared rate-limit store (⬜).

## Known limitations

- Sector totals are platform sums of published subsector values; CBP noise infusion carries through and any withheld part withholds the total.
- CBP 2023 uses NAICS 2022 and earlier years NAICS 2017; a few four-digit codes changed.
- Products may list NAICS codes outside 331/333/335/336 (forgings, bearings, valves, avionics, semiconductors); those codes are shown but have no graph or statistics links.
- The simulation engine still names its network layers Supplier / Plant / Hub / Customer; the content maps them to manufacturing tiers.
- Chemical-specific code paths (chemical structures endpoint, FAOSTAT and PubChem adapters) remain for the shared code base and are inactive for Sector 04.
- Snapshots are dated 2026-12-19; G.17 recent months will be revised by the Federal Reserve.

## Next steps, in priority order

1. Confirm scope against `Critical-Manufacturing-Atlas-Claude-Code.md` once available.
2. Ingest BLS (retry, or add v2 key support) and Census trade (with a key); review and publish.
3. Run the API suite on PostgreSQL and CI on GitHub Actions for this repository.
4. Add Census M3 / ASM shipments and USGS critical-mineral statistics.
5. Expert and legal review of safety, security and regulatory content.
6. BEA input-output data to quantify supply-chain links.
