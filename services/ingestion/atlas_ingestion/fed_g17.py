"""Federal Reserve G.17 Industrial Production and Capacity Utilization (keyless bulk text files).

The Board publishes every G.17 series as fixed-layout text: a quoted description line per series, then one
row per series and year with up to twelve monthly values. This adapter extracts the series named in the
active sector's ingestion profile, seasonally adjusted, from `start_year` onward. Values are stored exactly
as published; months not yet published are simply absent (never zero).
"""
from __future__ import annotations

import re
from datetime import date

from sector_core.sectors import active_profile
from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file

FILES = {
    "industrial-production-index": ("https://www.federalreserve.gov/releases/g17/ipdisk/ip_sa.txt", "index"),
    "capacity-utilization": ("https://www.federalreserve.gov/releases/g17/ipdisk/utl_sa.txt", "percent of capacity"),
}
ROW = re.compile(r'^"(?P<code>[^"]+)"\s+(?P<year>\d{4})\s+(?P<values>.*)$')
COVERAGE = {
    "industrial-production-index": "Federal Reserve G.17, industrial production index (2017 = 100), seasonally adjusted, NAICS basis",
    "capacity-utilization": "Federal Reserve G.17, capacity utilization (output as a percent of capacity), seasonally adjusted, NAICS basis",
}


def parse_g17(text: str, metric: str, series: dict[str, tuple[str, str]], start_year: int = 2000) -> list[ObservationRecord]:
    """Parse one G.17 text file (pure function; unit-tested)."""
    unit = FILES[metric][1]
    out: list[ObservationRecord] = []
    for line in text.splitlines():
        mt = ROW.match(line.strip())
        if not mt or mt["code"] not in series:
            continue
        year = int(mt["year"])
        if year < start_year:
            continue
        key, label = series[mt["code"]]
        for month, raw in enumerate(mt["values"].split(), start=1):
            if month > 12:
                break
            try:
                value = float(raw)
            except ValueError:
                continue  # placeholder for an unpublished month: omit rather than invent
            out.append(ObservationRecord(
                metric=metric, entity_type="industry", entity_key=key, entity_label=label, region_code="US",
                period=f"{year}-{month:02d}", period_type="month", unit=unit, value=value,
                coverage=f"{COVERAGE[metric]}; Federal Reserve series {mt['code']}"))
    return out


def fetch(start_year: int = 2000) -> Snapshot:
    prof = active_profile()
    if not prof.g17_dataset:
        raise RuntimeError("the active sector has no G.17 series configured")
    raw = get_settings().raw_dir / "g17"
    snap = Snapshot(dataset=prof.g17_dataset, adapter="g17", version_label=date.today().isoformat(), retrieved_at=date.today())
    with http_client(120) as client:
        for metric, (url, _) in FILES.items():
            path = download(client, url, raw / f"{date.today().isoformat()}-{url.rsplit('/', 1)[-1]}")
            snap.source_urls.append(url)
            snap.raw_checksums[path.name] = sha256_file(path)
            snap.records.extend(parse_g17(path.read_text(encoding="latin-1"), metric, prof.g17_series, start_year))
    snap.notes.append("Seasonally adjusted monthly values as published in the G.17 bulk files; the most recent months are "
                      "preliminary and are revised in later releases. Capacity utilization is not published for every series.")
    return snap
