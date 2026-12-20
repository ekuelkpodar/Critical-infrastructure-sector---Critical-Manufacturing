# Data sources

_Generated from the source registry by `scripts/generate_data_docs.py`; edit `data/seeds/sources.yaml`, not this file._

Every statistic and every content record in the Atlas cites one or more of the sources below. A source being listed does **not** mean all of its data is loaded: the **Datasets** table shows exactly what is in the database, and the status column is the truth about coverage.

## Datasets

| Dataset | Source | Status | Version (retrieved) | Rows | Update frequency | Coverage | Limitations |
|---|---|---|---|---|---|---|---|
| **BLS employment and producer price series - critical manufacturing** (`bls-critical-manufacturing-series`) | Current Employment Statistics | **Not loaded** | — | — | Monthly | United States; not yet ingested | Adapter implemented and unit-tested; no version has been ingested because the BLS API refused requests from the authoring environment (2026-12-19). |
| **County Business Patterns - critical manufacturing by state** (`census-cbp-critical-manufacturing`) | County Business Patterns | Loaded | 2026-12-19 | 30,576 | Annual | United States and states; reference years 2017-2023 | CBP covers establishments with paid employees and excludes most government and some other activities. Since 2017 CBP withholds cells with fewer than three establishments and infuses noise into employment and payroll; noise flags are preserved. Missing state/industry rows are stored as suppressed, never as zero. 2017-2022 files use NAICS 2017 and 2023 uses NAICS 2022; four-digit groups in these subsectors are comparable but check definitions before comparing six-digit detail. CBP counts are not directly comparable to Economic Census counts. |
| **Industrial production and capacity utilization - critical manufacturing industries** (`frb-g17-critical-manufacturing`) | Industrial Production and Capacity Utilization (G.17) | Loaded | 2026-12-19 | 6,460 | Monthly | United States; monthly from January 2000 | Indexes measure real output relative to 2017 and are not comparable in level across industries; compare changes. Recent months are preliminary and revised in later releases; the whole history is periodically re-benchmarked, so a new snapshot is a new version. Capacity utilization is not published for every series. |
| **OpenAlex research metadata snapshot** (`openalex-critical-manufacturing-works`) | OpenAlex | Loaded | 2026-12-19 | 106 | On demand | Global scholarly literature | Search relevance is automated; inclusion does not imply endorsement or quality review. Citation counts change over time. |
| **Toxics Release Inventory - critical manufacturing aggregates** (`epa-tri-critical-manufacturing`) | Toxics Release Inventory | Loaded | 2026-12-19 | 13,584 | Annual | United States and states; reporting years 2019-2024 | TRI covers listed chemicals at facilities meeting employee and chemical-use thresholds; many small manufacturers do not report. A reported quantity is not a measure of human exposure, toxicity, environmental harm or regulatory violation. Primary NAICS only: multi-activity facilities are counted once, under their primary code. Metal mining and electric utilities are outside these codes. |
| **U.S. international trade in critical manufacturing products (NAICS basis)** (`census-trade-critical-manufacturing`) | U.S. International Trade Data | **Not loaded** | — | — | Monthly | United States; not yet ingested | Requires a Census API key; no version has been ingested yet. Trade classified by product NAICS, not by the industry of the exporter. Nominal dollars. |
| **U.S. state boundaries (generalised 1:10m)** (`us-states-geometry`) | us-atlas (U.S. Census Bureau cartographic boundary files, pre-built TopoJSON) | **Not loaded** | — | — | Static | 50 states and District of Columbia | Generalised boundaries for thematic mapping only. |

## How to refresh a dataset

```bash
uv run atlas ingest <cbp|g17|tri|openalex|bls|trade>   # download, validate, store as a new version (status: validated)
uv run atlas review list                                           # see the review queue
uv run atlas review approve <id>                                   # publish (administrator action; also available at /admin)
```

`trade` needs a free Census API key in `ATLAS_CENSUS_API_KEY`. Snapshots are written to `data/seeds/snapshots/<dataset>/<date>.json` so a clone can be seeded without network access. Raw downloads go to `data/raw/` (git-ignored). Facility-level source files (EPA TRI) are aggregated in memory to state and national totals; facility rows are never stored.

## Source registry

| Source | Publisher | Licence or terms | Access | Used for |
|---|---|---|---|---|
| Applied Insight editorial content | Applied Insight | Educational content written for this platform | manual | Explanatory text written for the Atlas. Not a statistical source. |
| Applied Insight synthetic data | Applied Insight | Fictional data | generated | Fictional networks and parameters used only by the Simulation Laboratory. |
| [ANSI/A3 R15.06-2025 industrial robot safety standard (A3 announcement)](https://www.automate.org/robotics/industry-insights/ansi-a3-publish-revised-r15-06-industrial-robot-safety-standard) | Association for Advancing Automation (A3) | Copyrighted standard (summarised only) | manual | — |
| [Industrial Production and Capacity Utilization (G.17)](https://www.federalreserve.gov/releases/g17/current/default.htm) | Board of Governors of the Federal Reserve System | U.S. Government work (public domain) | bulk_download | Keyless bulk text files under www.federalreserve.gov/releases/g17/ipdisk/. |
| [Export Administration Regulations](https://www.bis.gov/regulations/ear) | Bureau of Industry and Security, U.S. Department of Commerce | U.S. Government work (public domain) | manual | — |
| [Section 232 Investigations](https://www.bis.gov/about-bis/bis-leadership-and-offices/SIES/section-232-investigations) | Bureau of Industry and Security, U.S. Department of Commerce | U.S. Government work (public domain) | manual | Slug kept for compatibility; the program is administered by the Department of Commerce (BIS), not USTR. |
| [National Institute for Occupational Safety and Health](https://www.cdc.gov/niosh/) | Centers for Disease Control and Prevention | U.S. Government work (public domain) | manual | — |
| [Critical Infrastructure Sectors](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Critical Manufacturing Sector](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors/critical-manufacturing-sector) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cross-Sector Cybersecurity Performance Goals](https://www.cisa.gov/cross-sector-cybersecurity-performance-goals) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Industrial Control Systems resources](https://www.cisa.gov/topics/industrial-control-systems) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Secure by Design](https://www.cisa.gov/securebydesign) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Software Bill of Materials (SBOM)](https://www.cisa.gov/sbom) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [StopRansomware Guide](https://www.cisa.gov/stopransomware) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [International Traffic in Arms Regulations](https://www.pmddtc.state.gov/ddtc_public/ddtc_public?id=ddtc_kb_article_page&sys_id=24d528fddbfc930044f9ff621f961987) | Directorate of Defense Trade Controls, U.S. Department of State | U.S. Government work (public domain) | manual | — |
| [Aircraft Certification](https://www.faa.gov/aircraft/air_cert) | Federal Aviation Administration | U.S. Government work (public domain) | manual | — |
| [National Incident Management System](https://www.fema.gov/emergency-managers/nims) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [National Preparedness](https://www.fema.gov/emergency-managers/national-preparedness) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [The State of IT Security in Germany 2014](https://www.bsi.bund.de/SharedDocs/Downloads/EN/BSI/Publications/Securitysituation/IT-Security-Situation-in-Germany-2014.pdf) | German Federal Office for Information Security (BSI) | Government publication; facts summarised | manual | — |
| [Functional safety of machinery (IEC 62061 and ISO 13849)](https://www.iso.org/standard/73481.html) | IEC / ISO | Copyrighted standard (summarised only) | manual | — |
| [ISO 14001](https://www.iso.org/standard/60857.html) | ISO | Copyrighted standard (summarised only) | manual | — |
| [ISO 22301](https://www.iso.org/standard/75106.html) | ISO | Copyrighted standard (summarised only) | manual | — |
| [ISO 45001](https://www.iso.org/standard/63787.html) | ISO | Copyrighted standard (summarised only) | manual | — |
| [ISO 9001](https://www.iso.org/standard/62085.html) | ISO | Copyrighted standard (summarised only) | manual | — |
| [ISO/IEC 27001](https://www.iso.org/standard/27001) | ISO/IEC | Copyrighted standard (summarised only) | manual | — |
| [IATF 16949 automotive quality management system](https://www.iatfglobaloversight.org/) | International Automotive Task Force | Copyrighted standard (summarised only) | manual | — |
| [ISA/IEC 62443 series](https://www.isa.org/standards-and-publications/isa-standards/isa-iec-62443-series-of-standards) | International Society of Automation / IEC | Copyrighted standard (summarised only) | manual | — |
| [JLR restarts manufacturing and introduces new financing solution to pay JLR suppliers early](https://media.jaguarlandrover.com/news/2025/10/jlr-restarts-manufacturing-and-introduces-new-financing-solution-pay-jlr-suppliers) | JLR (Jaguar Land Rover) | Company statement; facts summarised | manual | — |
| [JLR statement on cyber incident (September 2025)](https://media.jaguarlandrover.com/news/2025/09/statement-cyber-incident) | JLR (Jaguar Land Rover) | Company statement; facts summarised | manual | — |
| [us-atlas (U.S. Census Bureau cartographic boundary files, pre-built TopoJSON)](https://github.com/topojson/us-atlas) | Mike Bostock / U.S. Census Bureau | ISC (data public domain) | bulk_download | — |
| [NFPA 70E, Standard for Electrical Safety in the Workplace](https://www.nfpa.org/codes-and-standards/nfpa-70e-standard-development/70e) | NFPA | Copyrighted standard (summarised only) | manual | — |
| [National Fire Protection Association codes and standards](https://www.nfpa.org/codes-and-standards) | NFPA | Copyrighted standard (summarised only) | manual | — |
| [Laws and Regulations (FMVSS)](https://www.nhtsa.gov/laws-regulations) | National Highway Traffic Safety Administration | U.S. Government work (public domain) | manual | — |
| [Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [Manufacturing Extension Partnership (MEP)](https://www.nist.gov/mep) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) | National Institute of Standards and Technology | Public domain (US Government work) | manual | — |
| [NIST IR 8183 Rev. 2 (initial public draft): Cybersecurity Framework 2.0 Manufacturing Profile](https://csrc.nist.gov/pubs/ir/8183/r2/ipd) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | CSRC page checked 2026-12-19: draft dated 2025-09-29; comment period closed 2025-11-17; no final Rev. 2 page found. |
| [NIST IR 8183, Cybersecurity Framework Manufacturing Profile](https://csrc.nist.gov/pubs/ir/8183/r1/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST Post-Quantum Cryptography project](https://csrc.nist.gov/projects/post-quantum-cryptography) | National Institute of Standards and Technology | Public domain (US Government work) | manual | — |
| [NIST SP 800-82 Rev. 4 (initial public draft): Guide to Operational Technology (OT) Security](https://csrc.nist.gov/pubs/sp/800/82/r4/ipd) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | CSRC page checked 2026-12-19: draft dated 2026-09-21; comments were due 2026-11-30. |
| [SP 800-161 Rev. 1, Cybersecurity Supply Chain Risk Management Practices](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-171 Rev. 3, Protecting Controlled Unclassified Information in Nonfederal Systems and Organizations](https://csrc.nist.gov/pubs/sp/800/171/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-82 Rev. 3, Guide to Operational Technology (OT) Security](https://csrc.nist.gov/pubs/sp/800/82/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [Manufacturing USA](https://www.manufacturingusa.com/) | National Institute of Standards and Technology (program office) | U.S. Government work (public domain) | manual | — |
| [Cyber-attack on Hydro (company information page)](https://www.hydro.com/en/global/media/on-the-agenda/cyber-attack/) | Norsk Hydro ASA | Company statement; facts summarised | manual | — |
| [Combustible Dust](https://www.osha.gov/combustible-dust) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Confined Spaces](https://www.osha.gov/confined-spaces) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Control of Hazardous Energy (Lockout/Tagout)](https://www.osha.gov/control-hazardous-energy) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Cranes, Derricks and Hoists](https://www.osha.gov/cranes-derricks) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Electrical safety](https://www.osha.gov/electrical) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Ergonomics](https://www.osha.gov/ergonomics) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Hazard Communication](https://www.osha.gov/hazcom) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Heat](https://www.osha.gov/heat-exposure) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Hexavalent Chromium](https://www.osha.gov/hexavalent-chromium) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Machine Guarding](https://www.osha.gov/machine-guarding) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Occupational Noise Exposure](https://www.osha.gov/noise) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Powered Industrial Trucks](https://www.osha.gov/powered-industrial-trucks) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Process Safety Management](https://www.osha.gov/process-safety-management) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Robotics](https://www.osha.gov/robotics) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Silica, Crystalline](https://www.osha.gov/silica-crystalline) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [Welding, Cutting and Brazing](https://www.osha.gov/welding-cutting-brazing) | Occupational Safety and Health Administration | U.S. Government work (public domain) | manual | — |
| [32 CFR Part 170 — Cybersecurity Maturity Model Certification (CMMC) Program](https://www.ecfr.gov/current/title-32/subtitle-A/chapter-I/subchapter-G/part-170) | Office of the Federal Register (eCFR) | U.S. Government work (public domain) | manual | — |
| [OpenAlex](https://openalex.org/) | OurResearch | CC0 | api | Keyless requests share a small daily budget per IP address; set OPENALEX_API_KEY for reliable use. |
| [Update 9: Notice regarding semiconductor manufacturing factory (Naka Factory) fire - production capacity](https://www.renesas.com/en/about/press-room/update-9-notice-regarding-semiconductor-manufacturing-factory-naka-factory-fire-production-capacity) | Renesas Electronics Corporation | Company statement; facts summarised | manual | — |
| [SAE International standards](https://www.sae.org/standards) | SAE International | Copyrighted standard (summarised only) | manual | — |
| [AS9100 aerospace quality management systems](https://www.sae.org/standards/content/as9100d/) | SAE International / IAQG | Copyrighted standard (summarised only) | manual | — |
| [ATT&CK for ICS (defensive knowledge base)](https://attack.mitre.org/matrices/ics/) | The MITRE Corporation | MITRE ATT&CK terms of use | manual | — |
| [Toyota newsroom notice on domestic plant operations, 1 March 2022](https://global.toyota/en/newsroom/corporate/36964956.html) | Toyota Motor Corporation | Company statement; facts summarised | manual | — |
| [Input-Output Accounts](https://www.bea.gov/data/industries/input-output-accounts-data) | U.S. Bureau of Economic Analysis | U.S. Government work (public domain) | api_key_required | — |
| [Current Employment Statistics](https://www.bls.gov/ces/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | api | BLS Public Data API v1 (no key; 10-year window, daily query limit). Requests from the authoring environment were refused (HTTP 403 / daily threshold) on 2026-12-19. |
| [Producer Price Index](https://www.bls.gov/ppi/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | api | Same access path and limitation as bls-ces. |
| [Annual Survey of Manufactures / Annual Business Survey (manufacturing)](https://www.census.gov/programs-surveys/asm.html) | U.S. Census Bureau | U.S. Government work (public domain) | api_key_required | Census Data API requires a free key; not ingested. |
| [County Business Patterns](https://www.census.gov/programs-surveys/cbp.html) | U.S. Census Bureau | U.S. Government work (public domain) | bulk_download | State and U.S. complete files downloaded from www2.census.gov/programs-surveys/cbp/datasets/ (keyless). |
| [Economic Census](https://www.census.gov/programs-surveys/economic-census.html) | U.S. Census Bureau | U.S. Government work (public domain) | api_key_required | The Census Data API requires a free API key (keyless requests are redirected to a missing-key page; checked 2026-12-19). |
| [North American Industry Classification System (2022)](https://www.census.gov/naics/) | U.S. Census Bureau | U.S. Government work (public domain) | manual | — |
| [U.S. International Trade Data](https://www.census.gov/foreign-trade/index.html) | U.S. Census Bureau | U.S. Government work (public domain) | api_key_required | — |
| [AL Solutions Fatal Dust Explosion - investigation](https://www.csb.gov/al-solutions-fatal-dust-explosion/) | U.S. Chemical Safety Board | U.S. Government work (public domain) | manual | — |
| [CSB investigations with findings related to combustible dust](https://www.csb.gov/recommendations/combustible-dust-investigations/) | U.S. Chemical Safety Board | U.S. Government work (public domain) | manual | — |
| [CSB news release on the final report into the AL Solutions metal dust explosion and fire](https://www.csb.gov/final-report-on-al-solutions-metal-dust-explosion-and-fire-that-killed-three-in-west-virginia-leads-csb-to-reemphasize-call-for-osha-combustible-dust-standard-/) | U.S. Chemical Safety Board | U.S. Government work (public domain) | manual | — |
| [Hayes Lemmerz Dust Explosions and Fire - investigation](https://www.csb.gov/hayes-lemmerz-dust-explosions-and-fire/) | U.S. Chemical Safety Board | U.S. Government work (public domain) | manual | — |
| [Hoeganaes Corporation Fatal Flash Fires - investigation](https://www.csb.gov/hoeganaes-corporation-fatal-flash-fires/) | U.S. Chemical Safety Board | U.S. Government work (public domain) | manual | — |
| [U.S. Chemical Safety and Hazard Investigation Board](https://www.csb.gov/) | U.S. Chemical Safety Board | U.S. Government work (public domain) | manual | — |
| [Cybersecurity Maturity Model Certification (CMMC)](https://dodcio.defense.gov/cmmc/) | U.S. Department of Defense, DoD CIO | U.S. Government work (public domain) | manual | — |
| [Advanced Materials and Manufacturing Technologies Office](https://www.energy.gov/eere/ammto/advanced-materials-and-manufacturing-technologies-office) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Critical Minerals and Materials](https://www.energy.gov/cmm/critical-minerals-materials-program) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Ready Business](https://www.ready.gov/business) | U.S. Department of Homeland Security / FEMA | U.S. Government work (public domain) | manual | — |
| [U.S. Energy Information Administration Open Data](https://www.eia.gov/opendata/) | U.S. Energy Information Administration | U.S. Government work (public domain) | api_key_required | — |
| [Clean Air Act overview](https://www.epa.gov/clean-air-act-overview) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Clean Water Act summary](https://www.epa.gov/laws-regulations/summary-clean-water-act) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [ENERGY STAR for Industry](https://www.energystar.gov/industrial_plants) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Emergency Planning and Community Right-to-Know Act resources](https://www.epa.gov/epcra) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Pollution Prevention (P2)](https://www.epa.gov/p2) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Resource Conservation and Recovery Act resources](https://www.epa.gov/rcra) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Toxics Release Inventory](https://www.epa.gov/toxics-release-inventory-tri-program) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | bulk_download | TRI Basic Data Files; aggregated to state and national level before storage. Facility-level rows are not stored. |
| [Mineral Commodity Summaries](https://www.usgs.gov/centers/national-minerals-information-center/mineral-commodity-summaries) | U.S. Geological Survey | U.S. Government work (public domain) | manual | — |
| [National Minerals Information Center](https://www.usgs.gov/centers/national-minerals-information-center) | U.S. Geological Survey | U.S. Government work (public domain) | manual | — |
| [Electronic Code of Federal Regulations](https://www.ecfr.gov/) | U.S. Government Publishing Office / Office of the Federal Register | U.S. Government work (public domain) | manual | — |
| [EDGAR](https://www.sec.gov/edgar) | U.S. Securities and Exchange Commission | U.S. Government work (public domain) | api | — |
