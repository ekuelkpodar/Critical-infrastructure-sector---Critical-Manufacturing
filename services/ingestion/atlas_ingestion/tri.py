"""EPA Toxics Release Inventory: state and national aggregates for the active sector's NAICS codes.

The Basic Data File is facility-level. This adapter aggregates in memory and stores ONLY state and
national totals. Facility names, identifiers, addresses and coordinates are never written anywhere.
State cells built from fewer than `min_cell_size` reporting facilities are suppressed by the platform.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

from sector_core.sectors import active_config, active_profile
from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file
from .regions import ABBREV_TO_FIPS

URL = "https://data.epa.gov/efservice/downloads/tri/mv_tri_basic_download/{year}_US/csv"
# metric -> column-name prefixes (the file prefixes each header with an ordinal, e.g. "108. TOTAL RELEASES")
COLUMNS = {
    "tri-total-releases": ["TOTAL RELEASES"],
    "tri-air-releases": ["5.1 - FUGITIVE AIR", "5.2 - STACK AIR"],
    "tri-water-releases": ["5.3 - WATER"],
    "tri-waste-recycled": ["8.4 - RECYCLING ON SITE", "8.5 - RECYCLING OFF SIT"],
    "tri-waste-energy-recovery": ["8.2 - ENERGY RECOVER ON", "8.3 - ENERGY RECOVER OF"],
    "tri-waste-treated": ["8.6 - TREATMENT ON SITE", "8.7 - TREATMENT OFF SITE"],
    "tri-waste-released": ["8.1 - RELEASES", "8.1A - ON-SITE CONTAINED", "8.1B - ON-SITE OTHER", "8.1C - OFF-SITE CONTAIN", "8.1D - OFF-SITE OTHER R"],
}
def _groups() -> dict[str, str]:
    return active_profile().tri_groups


def _strip(header: str) -> str:
    head, _, tail = header.partition(". ")
    return tail.strip() if head.strip().isdigit() else header.strip()


def aggregate_tri(rows, year: int, min_cell: int, groups: dict[str, str] | None = None,
                  sector: tuple[str, str] | None = None) -> list[ObservationRecord]:
    """Aggregate facility-chemical rows (dicts keyed by stripped header) to state/national totals.

    Subsector codes (three digits) are published by state and nation; industry groups (four digits) at national
    level only. When `sector` = (slug, label) is given, an all-subsector total is added as a `sector:` entity.
    """
    groups = groups if groups is not None else _groups()
    roots = tuple(c for c in groups if len(c) == 3)
    sums: dict[tuple[str, str], dict[str, float]] = defaultdict(lambda: defaultdict(float))
    facilities: dict[tuple[str, str], set[str]] = defaultdict(set)
    sector_key = f"sector:{sector[0]}" if sector else None
    for row in rows:
        naics = (row.get("PRIMARY NAICS") or "").strip()
        root = naics[:3]
        if root not in roots:
            continue
        fips = ABBREV_TO_FIPS.get((row.get("ST") or "").strip())
        grams = (row.get("UNIT OF MEASURE") or "").strip().lower().startswith("gram")
        for region in filter(None, ("US", fips)):
            keys = [root] + ([naics[:4]] if region == "US" and naics[:4] in groups else []) + ([sector_key] if sector_key else [])
            for code in keys:
                cell = (region, code)
                facilities[cell].add(row.get("TRIFD") or "")
                if grams:
                    continue  # dioxins are reported in grams; excluded from pound totals
                for metric, cols in COLUMNS.items():
                    for col in cols:
                        v = (row.get(col) or "").strip()
                        if v:
                            try:
                                sums[cell][metric] += float(v)
                            except ValueError:
                                pass
    cov = f"TRI reporting year {year}; facilities with primary NAICS beginning {', '.join(roots)}; chemicals reported in pounds"
    out: list[ObservationRecord] = []
    regions = {"US", *ABBREV_TO_FIPS.values()}
    cells: list[tuple[str, str, str, str]] = []  # (code, entity_type, entity_key, label)
    for code, label in groups.items():
        cells.append((code, "industry", f"naics:{code}", label))
    if sector_key and sector:
        cells.append((sector_key, "sector", sector_key, sector[1]))
    for region in sorted(regions):
        for code, etype, ekey, label in cells:
            if region != "US" and len(code) == 4:
                continue  # industry-group detail is published at national level only
            cell = (region, code)
            n = len(facilities.get(cell, ()))
            ok = n >= min_cell
            common = dict(entity_type=etype, entity_key=ekey, entity_label=label, region_code=region, period=str(year), coverage=cov)
            if n == 0:
                out.append(ObservationRecord(metric="tri-reporting-facilities", unit="facilities", value=0, **common))
            else:
                out.append(ObservationRecord(metric="tri-reporting-facilities", unit="facilities", value=float(n) if ok else None,
                                             suppression_status="none" if ok else "suppressed_by_platform", **common))
            for metric in COLUMNS:
                if n == 0:
                    out.append(ObservationRecord(metric=metric, unit="pounds", value=0, note="No reporting facilities in this cell.", **common))
                else:
                    out.append(ObservationRecord(
                        metric=metric, unit="pounds", value=round(sums[cell][metric], 1) if ok else None,
                        suppression_status="none" if ok else "suppressed_by_platform",
                        note=None if ok else f"Suppressed by the Atlas: fewer than {min_cell} reporting facilities.", **common))
    return out


def read_rows(path: Path):
    with path.open(newline="", encoding="latin-1") as fh:
        reader = csv.reader(fh)
        header = [_strip(h) for h in next(reader)]
        for values in reader:
            yield dict(zip(header, values))


def fetch(years: tuple[int, ...] = (2019, 2020, 2021, 2022, 2023, 2024)) -> Snapshot:
    cfg, prof = active_config(), active_profile()
    snap = Snapshot(dataset=prof.tri_dataset, adapter="tri", version_label=date.today().isoformat(), retrieved_at=date.today())
    min_cell = get_settings().min_cell_size
    with http_client(600) as client:
        for year in years:
            url = URL.format(year=year)
            path = download(client, url, get_settings().raw_dir / "tri" / f"tri_{year}_us.csv")
            snap.source_urls.append(url)
            snap.raw_checksums[path.name] = sha256_file(path)
            snap.records.extend(aggregate_tri(read_rows(path), year, min_cell, prof.tri_groups, (cfg.slug, f"{cfg.name} sector")))
    snap.notes.append("Facility-level rows aggregated to state/national totals in memory; no facility attributes stored. "
                      f"State cells with fewer than {min_cell} reporting facilities suppressed by the platform.")
    return snap
