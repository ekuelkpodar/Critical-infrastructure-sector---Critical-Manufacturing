"""BLS Public Data API v1 (keyless): producer price indexes and employment for the active sector."""
from __future__ import annotations

from datetime import date

from sector_core.sectors import active_profile

from .core import ObservationRecord, Snapshot, http_client, request_with_retry

API = "https://api.bls.gov/publicAPI/v1/timeseries/data/"


def _series() -> dict[str, tuple[str, str, str, str, int]]:
    """series id -> (metric, entity_key, label, unit, scale), from the active sector's ingestion profile."""
    return active_profile().bls_series


def parse_bls(payload: dict, series_map: dict | None = None) -> tuple[list[ObservationRecord], list[str]]:
    SERIES = series_map if series_map is not None else _series()  # noqa: N806
    records: list[ObservationRecord] = []
    notes: list[str] = [str(x) for x in payload.get("message", [])]
    for series in payload.get("Results", {}).get("series", []):
        sid = series["seriesID"]
        if sid not in SERIES:
            continue
        metric, key, label, unit, scale = SERIES[sid]
        if not series.get("data"):
            notes.append(f"{sid}: no data returned")
        for d in series.get("data", []):
            if not d["period"].startswith("M") or d["period"] == "M13":
                continue
            raw = d["value"].strip()
            codes = [f.get("code") for f in d.get("footnotes", []) if f and f.get("code")]
            texts = [f.get("text", "") for f in d.get("footnotes", []) if f and f.get("text")]
            missing = raw in ("", "-")
            is_ces = sid.startswith("CES")
            records.append(ObservationRecord(
                metric=metric, entity_type="industry", entity_key=key, entity_label=label, region_code="US",
                period=f"{d['year']}-{d['period'][1:]}", period_type="month", unit=unit,
                value=None if missing else float(raw) * scale,
                suppression_status="not_available" if missing else "none",
                quality_flag=("; ".join(texts)[:60] or None) if codes else None,
                coverage=f"BLS series {sid}" + (", seasonally adjusted, all employees" if is_ces else ", not seasonally adjusted"),
                verification_status="verified"))
    return records, notes


def fetch(start_year: int | None = None, end_year: int | None = None) -> Snapshot:
    end_year = end_year or date.today().year
    start_year = start_year or end_year - 9  # API v1 returns at most ten years per request
    SERIES = _series()  # noqa: N806
    snap = Snapshot(dataset=active_profile().bls_dataset, adapter="bls", version_label=date.today().isoformat(), retrieved_at=date.today(),
                    source_urls=[API + sid for sid in SERIES])
    with http_client(60) as client:
        r = request_with_retry(client, "POST", API, json={"seriesid": list(SERIES), "startyear": str(start_year), "endyear": str(end_year)})
        payload = r.json()
    if payload.get("status") != "REQUEST_SUCCEEDED":
        raise RuntimeError(f"BLS API did not succeed: {payload.get('status')} {payload.get('message')}")
    snap.records, snap.notes = parse_bls(payload, SERIES)
    snap.notes.append("Employment (CES) converted from thousands to persons. Index series are stored as published.")
    return snap
