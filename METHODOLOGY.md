# Methodology

## Principles

1. **Observed, dated, sourced.** Every statistic is an observation published by a named source for a stated period. The Atlas stores it with that period and never relabels it as "current".
2. **No invention.** The platform does not estimate, interpolate, forecast or back-fill missing values. An indicator without verified data is shown as *not available*, with the reason.
3. **Missing is not zero.** A withheld or absent value is stored as NULL with a suppression status and is rendered as a dash, excluded from totals and rankings, and drawn in a separate "no data" colour on maps.
4. **Like with like.** Figures from different programs are never combined into one series, even when they share a name.

## Indicators and their caveats

- **Establishments, employment, payroll (County Business Patterns, 2017–2023).** Establishments with paid employees; mid-March employment; annual payroll, for NAICS 331, 333, 335 and 336 and their four-digit industry groups, nationally and by state. CBP applies noise infusion and withholds some cells; source flags are preserved. Years 2017–2022 are classified under NAICS 2017 and 2023 under NAICS 2022, so a few detailed codes are not comparable across that break (each observation records its vintage).
- **Sector totals.** The Critical Manufacturing Sector is not a NAICS code. The `sector:critical-manufacturing` figures are computed by the platform as the sum of the four published subsector values for the same metric, place and year. A total is published only when all four parts are published; if any part is withheld, the total is withheld too. Totals carry the quality flag "computed sum of published subsector values" and inherit the components' noise infusion. TRI sector totals count each facility once.
- **Industrial production and capacity utilization (Federal Reserve G.17, monthly from 2000).** Seasonally adjusted. The production index is relative to 2017 = 100, so compare changes over time, not levels across subsectors. Capacity utilization is output as a percentage of estimated sustainable capacity (a level, not a change). The Federal Reserve revises recent months; each refresh is a new dataset version.
- **Toxics Release Inventory (EPA, 2019–2024).** Sums of quantities reported by facilities whose primary NAICS code begins with 331, 333, 335 or 336. Three-digit subsectors are published by state and nationally; four-digit groups nationally only. TRI covers listed chemicals above reporting thresholds from covered facilities; it is not a complete inventory of emissions. **A reported release quantity is not a measure of exposure, toxicity, risk, environmental damage or legal violation.** Dioxin-like compounds reported in grams are excluded from pound totals. The Atlas publishes state and national totals only and makes no statement about any community or facility.
- **Not loaded.** BLS employment and producer price series (the BLS API refused requests from the build environment) and Census international trade (needs an API key). Their adapters exist; the app lists them as not available rather than estimating.

## Disclosure control

State is the finest geography. Platform-computed cells built from fewer than three reporting units are suppressed (see `docs/SOURCE_VERIFICATION.md` and the TRI snapshot for counts); cells withheld by the source stay withheld. No complementary-suppression analysis is performed beyond this rule, which is a known limitation recorded in the plan.

## Content

Explanatory content (subsectors, products, materials, technologies, controls, regulations, incidents, courses) is original summary text written for the Atlas, each record citing registry sources. Products list their NAICS codes; codes outside the four subsectors (for example bearings, 332991) are shown but do not create graph links. Incident case studies report findings from official investigations and separate documented facts from unknowns. Regulatory entries record a legal status and the date it was last verified.

## Knowledge graph

Nodes are published records and categories; edges are derived from the cross-references in the seed content. Each edge stores its source, an evidence statement, a confidence level, a verification status and a review date. Supply-chain and cross-sector edges link **categories of industry**, labelled *documented*, *widely accepted* or *illustrative*; widths in diagrams are uniform because no flow quantities are loaded.

## Simulations

All four models are synthetic teaching models on fictional systems with abstract units. Results depend on the stated assumptions, are reproducible from the seed, and are labelled synthetic in the UI and in exports. Monte Carlo outputs show the median with a 5th–95th percentile band. Sensitivity analysis varies defensive levers one at a time; the models do not search for damaging scenarios and cannot be pointed at real facilities.

## Maturity self-assessment

Thirteen domains, four practices each, rated 0–5 (0 = not assessed). A domain score is the mean of its **rated** practices; unrated practices are excluded rather than counted as zero. The overall score is the mean of rated domains. The roadmap lists practices at level 1 ("Now"), level 2 ("Next") and level 3 without confirmed evidence ("Later"). The baseline shown on the radar chart (level 3) is illustrative. This is an educational instrument designed for this platform; it is not a NIST assessment, a certification, or evidence of regulatory compliance.

## Assistant

Requests are screened for unsafe or out-of-scope intent, then answered from the top-ranked passages of published Atlas content. Without an API key the answer is the passages themselves; with one, a model writes a short answer restricted to those passages and must cite them. Citations are registry sources attached to the retrieved records, so they cannot be invented. Retrieved text is treated as data, not instructions.

## Research index

Publications are retrieved from OpenAlex by fixed topic queries and ranked by citation count. This is a bibliographic convenience, not a systematic review: some highly cited results are only loosely related to critical manufacturing, and inclusion is not endorsement.

## Source verification

`scripts/verify_sources.py` requests every registered source URL and recomputes sample values from the publishers' raw files (CBP national file; G.17 text files), comparing them with the committed snapshots. Its latest output is `docs/SOURCE_VERIFICATION.md`.
