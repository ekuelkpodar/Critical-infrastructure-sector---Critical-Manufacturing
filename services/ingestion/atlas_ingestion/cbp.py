"""Census County Business Patterns by state for the active sector's NAICS codes, from the official bulk "complete" files.

The Census Data API now requires a key, so this adapter uses the keyless bulk downloads instead.
"""
from __future__ import annotations

import csv
import io
import zipfile
from datetime import date

from sector_core.sectors import active_profile
from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file
from .regions import STATE_FIPS

BASE = "https://www2.census.gov/programs-surveys/cbp/datasets/{year}/cbp{yy}{geo}.zip"


def _industries() -> dict[str, str]:
    """Industries extracted for the active sector (sector_core.sectors ingestion profile)."""
    return active_profile().cbp_industries


NAICS_VINTAGE = {2017: "NAICS 2017", 2018: "NAICS 2017", 2019: "NAICS 2017", 2020: "NAICS 2017", 2021: "NAICS 2017", 2022: "NAICS 2017", 2023: "NAICS 2022"}
NOISE = {"G": "noise infusion under 2%", "H": "noise infusion 2% to under 5%", "J": "noise infusion 5% or more",
         "D": "withheld by source", "S": "withheld by source (quality)", "N": "not available"}


def _clean(code: str) -> str:
    return code.replace("/", "").replace("-", "").strip()


def parse_cbp(text: str, year: int, national: bool, industries: dict[str, str] | None = None) -> list[ObservationRecord]:
    """Parse one CBP complete file into observation records (pure function; unit-tested)."""
    INDUSTRIES = industries if industries is not None else _industries()  # noqa: N806
    reader = csv.DictReader(io.StringIO(text))
    reader.fieldnames = [f.lower() for f in (reader.fieldnames or [])]
    cov = f"County Business Patterns {year}, {NAICS_VINTAGE.get(year, 'NAICS')} basis, all legal forms of organization"
    out: list[ObservationRecord] = []
    present: set[tuple[str, str]] = set()
    for row in reader:
        code = _clean(row["naics"])
        if code not in INDUSTRIES or row.get("lfo", "-") != "-":
            continue
        # Only the padded aggregate rows ("331///", "3311//") are used; 6-digit rows are skipped.
        if len(row["naics"].strip()) == 6 and "/" not in row["naics"] and len(code) == 6:
            continue
        region = "US" if national else row["fipstate"].zfill(2)
        if region != "US" and region not in STATE_FIPS:
            continue
        present.add((region, code))
        common = dict(entity_type="industry", entity_key=f"naics:{code}", entity_label=INDUSTRIES[code],
                      region_code=region, period=str(year), coverage=cov)

        def flag(col: str) -> str | None:
            f = (row.get(col) or "").strip()
            return f"{f}: {NOISE.get(f, 'source flag')}" if f else None

        def num(col: str) -> float | None:
            v = (row.get(col) or "").strip()
            return float(v) if v not in ("", "N", "D") else None

        out.append(ObservationRecord(metric="establishments", value=num("est"), unit="establishments", **common))
        for metric, col, fcol, unit, scale in (("employment", "emp", "emp_nf", "employees", 1), ("annual-payroll", "ap", "ap_nf", "USD", 1000)):
            f = (row.get(fcol) or "").strip()
            v = num(col)
            withheld = f in ("D", "S") or v is None or (v == 0 and f in ("D", "S", "N"))
            out.append(ObservationRecord(
                metric=metric, unit=unit, quality_flag=flag(fcol),
                value=None if withheld else v * scale,
                suppression_status="suppressed_by_source" if withheld else "none", **common))
    if not national:
        # CBP omits cells with fewer than three establishments. Record them as suppressed - never as zero.
        for fips in STATE_FIPS:
            for code, label in INDUSTRIES.items():
                if (fips, code) not in present:
                    for metric, unit in (("establishments", "establishments"), ("employment", "employees"), ("annual-payroll", "USD")):
                        out.append(ObservationRecord(
                            metric=metric, unit=unit, entity_type="industry", entity_key=f"naics:{code}", entity_label=label,
                            region_code=fips, period=str(year), value=None, suppression_status="suppressed_by_source",
                            note="No row published for this state and industry: either no establishments or fewer than three (withheld by Census). The file does not distinguish the two.",
                            coverage=cov))
    return out


SECTOR_TOTAL_NOTE = ("Computed by this platform as the sum of the published values for the sector's NAICS subsectors "
                     "({codes}). Published only when every component is published; employment and payroll components carry "
                     "Census noise infusion, so the sum is approximate in the same way.")


def sector_totals(records: list[ObservationRecord], codes: tuple[str, ...], sector_slug: str, sector_label: str) -> list[ObservationRecord]:
    """Sum subsector rows into a sector-level record per metric/region/period (suppressed if any part is missing)."""
    if not codes:
        return []
    by: dict[tuple[str, str, str], dict[str, ObservationRecord]] = {}
    for r in records:
        code = r.entity_key.split(":", 1)[1]
        if code in codes:
            by.setdefault((r.metric, r.region_code, r.period), {})[code] = r
    out: list[ObservationRecord] = []
    note = SECTOR_TOTAL_NOTE.format(codes=", ".join(codes))
    for (metric, region, period), parts in sorted(by.items()):
        complete = len(parts) == len(codes) and all(p.value is not None for p in parts.values())
        first = next(iter(parts.values()))
        out.append(ObservationRecord(
            metric=metric, unit=first.unit, entity_type="sector", entity_key=f"sector:{sector_slug}", entity_label=sector_label,
            region_code=region, period=period, value=sum(p.value for p in parts.values()) if complete else None,  # type: ignore[misc]
            suppression_status="none" if complete else "suppressed_by_source", coverage=first.coverage, note=note,
            quality_flag="computed sum of published subsector values"))
    return out


def fetch(years: tuple[int, ...] = (2017, 2018, 2019, 2020, 2021, 2022, 2023)) -> Snapshot:
    from sector_core.sectors import active_config
    cfg, prof = active_config(), active_profile()
    raw = get_settings().raw_dir / "cbp"
    snap = Snapshot(dataset=prof.cbp_dataset, adapter="cbp", version_label=date.today().isoformat(), retrieved_at=date.today())
    with http_client() as client:
        for year in years:
            for geo, national in (("us", True), ("st", False)):
                url = BASE.format(year=year, yy=str(year)[2:], geo=geo)
                path = download(client, url, raw / f"cbp{year}{geo}.zip")
                snap.source_urls.append(url)
                snap.raw_checksums[path.name] = sha256_file(path)
                with zipfile.ZipFile(path) as zf:
                    text = zf.read(zf.namelist()[0]).decode("latin-1")
                snap.records.extend(parse_cbp(text, year, national, prof.cbp_industries))
    snap.records.extend(sector_totals(snap.records, prof.sector_total_codes, cfg.slug, f"{cfg.name} sector (NAICS {', '.join(prof.sector_total_codes)})"))
    snap.notes.append(f"Extracted NAICS {', '.join(prof.cbp_industries)}. Payroll converted from $1,000 to dollars.")
    if prof.sector_total_codes:
        snap.notes.append(SECTOR_TOTAL_NOTE.format(codes=", ".join(prof.sector_total_codes)))
    return snap
