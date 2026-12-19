"""The 16 U.S. critical infrastructure sectors and the per-sector configuration object.

Adding a sector to the platform means: add a SectorConfig, add seed files under data/seeds/ (or a
sector-specific seeds directory selected with ATLAS_SEEDS_DIR) and, where needed, extend the ingestion
profiles below. Models, API routers, the graph builder, search, simulations and the UI kit are shared.

Sector numbers follow the alphabetical order CISA uses to list the 16 sectors, so Critical
Manufacturing is Sector 04. The unified 16-sector platform keys every record by `slug`; the number is
for display only.
"""
from __future__ import annotations

from dataclasses import dataclass, field

# (slug, name, Sector Risk Management Agency) as listed by CISA.
SECTORS: list[tuple[str, str, str]] = [
    ("chemical", "Chemical", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("commercial-facilities", "Commercial Facilities", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("communications", "Communications", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("critical-manufacturing", "Critical Manufacturing", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("dams", "Dams", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("defense-industrial-base", "Defense Industrial Base", "Department of Defense"),
    ("emergency-services", "Emergency Services", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("energy", "Energy", "Department of Energy"),
    ("financial-services", "Financial Services", "Department of the Treasury"),
    ("food-and-agriculture", "Food and Agriculture", "Department of Agriculture and Department of Health and Human Services"),
    ("government-services-and-facilities", "Government Services and Facilities", "General Services Administration and Federal Protective Service (DHS)"),
    ("healthcare-and-public-health", "Healthcare and Public Health", "Department of Health and Human Services"),
    ("information-technology", "Information Technology", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("nuclear", "Nuclear Reactors, Materials, and Waste", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("transportation-systems", "Transportation Systems", "Department of Homeland Security and Department of Transportation"),
    ("water-and-wastewater", "Water and Wastewater Systems", "Environmental Protection Agency"),
]

SECTOR_NUMBERS: dict[str, int] = {slug: i for i, (slug, _, _) in enumerate(SECTORS, start=1)}


@dataclass(frozen=True)
class IngestionProfile:
    """What each statistical adapter extracts for a sector. Dataset slugs must exist in sources.yaml."""

    cbp_dataset: str
    cbp_industries: dict[str, str]            # NAICS code -> label, extracted from County Business Patterns
    tri_dataset: str
    tri_groups: dict[str, str]                # NAICS code -> label; codes shorter than 4 digits are published by state
    bls_dataset: str
    bls_series: dict[str, tuple[str, str, str, str, int]]   # series id -> (metric, entity_key, label, unit, scale)
    openalex_dataset: str
    openalex_queries: dict[str, str]
    trade_dataset: str
    trade_naics: dict[str, str]
    g17_dataset: str | None = None
    g17_series: dict[str, tuple[str, str]] = field(default_factory=dict)   # Fed series code -> (entity_key, label)
    sector_total_codes: tuple[str, ...] = ()  # subsectors summed into a sector-level CBP total (when all are published)


@dataclass(frozen=True)
class SectorConfig:
    slug: str
    name: str
    number: int
    classification_roots: tuple[str, ...]   # roots in the statistical classification (NAICS)
    description: str
    subsectors: tuple[tuple[str, str, str], ...] = ()   # (segment slug, name, NAICS root)
    ingestion: IngestionProfile | None = None
    app_name: str = ""
    cisa_source: str = "cisa-sectors"   # source slug of CISA's sector page


CHEMICAL = SectorConfig(
    slug="chemical",
    name="Chemical",
    number=SECTOR_NUMBERS["chemical"],
    classification_roots=("325",),
    app_name="Chemical Intelligence Atlas",
    cisa_source="cisa-chemical-sector",
    description=(
        "The Chemical Sector manufactures, stores, uses and transports chemicals that other industries and "
        "everyday life depend on. NAICS 325 (Chemical Manufacturing) is its main statistical footprint, but the "
        "critical infrastructure sector is broader: it also includes distribution, storage, transport and end users "
        "that are classified elsewhere in official statistics."
    ),
    ingestion=IngestionProfile(
        cbp_dataset="census-cbp-naics325",
        cbp_industries={
            "325": "Chemical manufacturing", "3251": "Basic chemical manufacturing",
            "3252": "Resin, synthetic rubber, and artificial and synthetic fibers and filaments manufacturing",
            "3253": "Pesticide, fertilizer, and other agricultural chemical manufacturing",
            "3254": "Pharmaceutical and medicine manufacturing", "3255": "Paint, coating, and adhesive manufacturing",
            "3256": "Soap, cleaning compound, and toilet preparation manufacturing",
            "3259": "Other chemical product and preparation manufacturing",
            "32511": "Petrochemical manufacturing", "32512": "Industrial gas manufacturing", "32531": "Fertilizer and compost manufacturing",
        },
        tri_dataset="epa-tri-naics325",
        tri_groups={"325": "Chemical manufacturing", "3251": "Basic chemical manufacturing",
                    "3252": "Resin, synthetic rubber, and artificial and synthetic fibers and filaments manufacturing",
                    "3253": "Pesticide, fertilizer, and other agricultural chemical manufacturing",
                    "3254": "Pharmaceutical and medicine manufacturing", "3255": "Paint, coating, and adhesive manufacturing",
                    "3256": "Soap, cleaning compound, and toilet preparation manufacturing",
                    "3259": "Other chemical product and preparation manufacturing"},
        bls_dataset="bls-chemical-series",
        bls_series={
            "PCU325---325---": ("producer-price-index", "naics:325", "Chemical manufacturing", "index", 1),
            "CES3232500001": ("employment", "naics:325", "Chemical manufacturing", "employees", 1000),
        },
        openalex_dataset="openalex-chemical-sector-works",
        openalex_queries={"Process safety": "chemical process safety management",
                          "Industrial cybersecurity": "industrial control system cybersecurity"},
        trade_dataset="census-trade-naics325",
        trade_naics={"325": "Chemical manufacturing"},
    ),
)

_CM_SUBSECTORS = {"331": "Primary metal manufacturing", "333": "Machinery manufacturing",
                  "335": "Electrical equipment, appliance, and component manufacturing", "336": "Transportation equipment manufacturing"}
_CM_GROUPS = {
    "3311": "Iron and steel mills and ferroalloy manufacturing", "3312": "Steel product manufacturing from purchased steel",
    "3313": "Alumina and aluminum production and processing", "3314": "Nonferrous metal (except aluminum) production and processing",
    "3315": "Foundries",
    "3331": "Agriculture, construction, and mining machinery manufacturing", "3332": "Industrial machinery manufacturing",
    "3333": "Commercial and service industry machinery manufacturing",
    "3334": "Ventilation, heating, air-conditioning, and commercial refrigeration equipment manufacturing",
    "3335": "Metalworking machinery manufacturing", "3336": "Engine, turbine, and power transmission equipment manufacturing",
    "3339": "Other general purpose machinery manufacturing",
    "3351": "Electric lighting equipment manufacturing", "3352": "Household appliance manufacturing",
    "3353": "Electrical equipment manufacturing", "3359": "Other electrical equipment and component manufacturing",
    "3361": "Motor vehicle manufacturing", "3362": "Motor vehicle body and trailer manufacturing",
    "3363": "Motor vehicle parts manufacturing", "3364": "Aerospace product and parts manufacturing",
    "3365": "Railroad rolling stock manufacturing", "3366": "Ship and boat building",
    "3369": "Other transportation equipment manufacturing",
}

CRITICAL_MANUFACTURING = SectorConfig(
    slug="critical-manufacturing",
    name="Critical Manufacturing",
    number=SECTOR_NUMBERS["critical-manufacturing"],
    classification_roots=("331", "333", "335", "336"),
    app_name="Critical Manufacturing Intelligence Atlas",
    cisa_source="cisa-critical-manufacturing",
    subsectors=(
        ("primary-metals", "Primary Metals", "331"),
        ("machinery", "Machinery", "333"),
        ("electrical-equipment", "Electrical Equipment, Appliance and Component", "335"),
        ("transportation-equipment", "Transportation Equipment", "336"),
    ),
    description=(
        "The Critical Manufacturing Sector makes the metals, machinery, electrical equipment and transportation "
        "equipment that the other critical infrastructure sectors are built from and run on. CISA identifies four "
        "core subsectors - Primary Metals (NAICS 331), Machinery (333), Electrical Equipment, Appliance and Component "
        "(335) and Transportation Equipment (336). Official statistics measure these four NAICS subsectors; the "
        "sector's supply chains also reach into mining, chemicals, electronics, software and logistics, which are "
        "classified elsewhere."
    ),
    ingestion=IngestionProfile(
        cbp_dataset="census-cbp-critical-manufacturing",
        cbp_industries=_CM_SUBSECTORS | _CM_GROUPS,
        tri_dataset="epa-tri-critical-manufacturing",
        tri_groups=_CM_SUBSECTORS | _CM_GROUPS,
        bls_dataset="bls-critical-manufacturing-series",
        bls_series={
            "CES3133100001": ("employment", "naics:331", "Primary metals", "employees", 1000),
            "CES3133300001": ("employment", "naics:333", "Machinery", "employees", 1000),
            "CES3133500001": ("employment", "naics:335", "Electrical equipment, appliances, and components", "employees", 1000),
            "CES3133600001": ("employment", "naics:336", "Transportation equipment", "employees", 1000),
            "PCU331---331---": ("producer-price-index", "naics:331", "Primary metal manufacturing", "index", 1),
            "PCU333---333---": ("producer-price-index", "naics:333", "Machinery manufacturing", "index", 1),
            "PCU335---335---": ("producer-price-index", "naics:335", "Electrical equipment, appliance, and component manufacturing", "index", 1),
            "PCU336---336---": ("producer-price-index", "naics:336", "Transportation equipment manufacturing", "index", 1),
        },
        openalex_dataset="openalex-critical-manufacturing-works",
        openalex_queries={
            "Manufacturing cybersecurity": "manufacturing industrial control system cybersecurity",
            "Supply chain resilience": "manufacturing supply chain resilience disruption",
            "Smart manufacturing": "smart manufacturing industry 4.0 digital twin",
            "Additive manufacturing": "metal additive manufacturing",
            "Steel decarbonisation": "steel industry decarbonization electric arc furnace hydrogen",
            "Critical minerals": "critical minerals supply risk manufacturing",
            "Industrial robotics and safety": "industrial robot safety human robot collaboration",
            "Grid equipment and electrification": "power transformer reliability electrification",
        },
        trade_dataset="census-trade-critical-manufacturing",
        trade_naics=dict(_CM_SUBSECTORS),
        g17_dataset="frb-g17-critical-manufacturing",
        g17_series={
            "G331": ("naics:331", "Primary metal"), "G333": ("naics:333", "Machinery"),
            "G335": ("naics:335", "Electrical equipment, appliance, and component"), "G336": ("naics:336", "Transportation equipment"),
            "G3311A2": ("naics:3311-2", "Iron and steel products"), "G3313": ("naics:3313", "Alumina and aluminum production and processing"),
            "G3315": ("naics:3315", "Foundries"), "G3331": ("naics:3331", "Agriculture, construction, and mining machinery"),
            "G3336": ("naics:3336", "Engine, turbine, and power transmission equipment"), "G3353": ("naics:3353", "Electrical equipment"),
            "G33591": ("naics:33591", "Battery"), "G3361T3": ("naics:3361-3", "Motor vehicles and parts"),
            "G3364": ("naics:3364", "Aerospace product and parts"), "G3366": ("naics:3366", "Ship and boat building"),
        },
        sector_total_codes=("331", "333", "335", "336"),
    ),
)

SECTOR_CONFIGS: dict[str, SectorConfig] = {c.slug: c for c in (CHEMICAL, CRITICAL_MANUFACTURING)}


def active_config() -> SectorConfig:
    from .settings import get_settings
    return SECTOR_CONFIGS[get_settings().sector]


def active_profile() -> IngestionProfile:
    p = active_config().ingestion
    assert p is not None, "active sector has no ingestion profile"
    return p
