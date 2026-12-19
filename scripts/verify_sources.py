"""Verify the source registry and spot-check loaded statistics against the publishers' own files.

Usage: uv run python scripts/verify_sources.py   (needs network access; writes docs/SOURCE_VERIFICATION.md)

1. Reachability: every source URL in data/seeds/sources.yaml and in the content files' own `sources:` lists is
   requested once (HEAD, then GET). A 403 usually means the site refuses automated clients, not that the page is gone;
   those are reported as "blocked to automated check" and should be checked by hand.
2. Data spot-checks: values in the committed snapshots are recomputed from the raw public files
   (County Business Patterns national file, Federal Reserve G.17 text files) and compared exactly.
Nothing here changes the database or the snapshots.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import zipfile
from pathlib import Path

import httpx
import yaml

from sector_core.settings import get_settings

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ROOT / "data" / "seeds"
OUT = ROOT / "docs" / "SOURCE_VERIFICATION.md"
UA = {"User-Agent": get_settings().http_user_agent}


def registry() -> list[dict]:
    items = list(yaml.safe_load((SEEDS / "sources.yaml").read_text())["sources"])
    for f in sorted((SEEDS / "content").glob("*.yaml")):
        items += yaml.safe_load(f.read_text()).get("sources") or []
    seen, out = set(), []
    for s in items:
        if s.get("url") and s["slug"] not in seen:
            seen.add(s["slug"])
            out.append(s)
    return out


def check(client: httpx.Client, url: str) -> tuple[str, int | None]:
    for method in ("HEAD", "GET"):
        try:
            r = client.request(method, url)
        except httpx.HTTPError as e:
            last = (f"error: {type(e).__name__}", None)
            continue
        if r.status_code < 400:
            return "reachable", r.status_code
        last = ("blocked to automated check" if r.status_code in (401, 403, 405, 429) else "not found or error", r.status_code)
    return last


def snapshot(dataset: str) -> dict:
    path = max((SEEDS / "snapshots" / dataset).glob("*.json"))
    return json.loads(path.read_text())


def spot_check_cbp(client: httpx.Client) -> list[str]:
    snap = snapshot("census-cbp-critical-manufacturing")
    stored = {(r["entity_key"], r["metric"]): r["value"] for r in snap["records"] if r["region_code"] == "US" and r["period"] == "2023"}
    raw = client.get("https://www2.census.gov/programs-surveys/cbp/datasets/2023/cbp23us.zip").content
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        text = z.read(z.namelist()[0]).decode("latin-1")
    lines = []
    for row in csv.DictReader(io.StringIO(text)):
        code = row["naics"].strip("/-")
        if row.get("lfo", "-") != "-" or code not in ("331", "333", "335", "336") or row.get("geotype", "01") not in ("01", ""):
            continue
        for metric, col, scale in (("establishments", "est", 1), ("employment", "emp", 1), ("annual-payroll", "ap", 1000)):
            want = float(row[col]) * scale
            got = stored.get((f"naics:{code}", metric))
            lines.append(f"| CBP 2023, NAICS {code}, {metric} | {want:,.0f} | {'—' if got is None else f'{got:,.0f}'} | {'match' if got == want else '**MISMATCH**'} |")
    return lines


def spot_check_g17(client: httpx.Client) -> list[str]:
    snap = snapshot("frb-g17-critical-manufacturing")
    lines = []
    for metric, url, code, key in (("industrial-production-index", "https://www.federalreserve.gov/releases/g17/ipdisk/ip_sa.txt", "G336", "naics:336"),
                                   ("capacity-utilization", "https://www.federalreserve.gov/releases/g17/ipdisk/utl_sa.txt", "G331", "naics:331")):
        recs = sorted((r for r in snap["records"] if r["metric"] == metric and r["entity_key"] == key), key=lambda r: r["period"])
        last = recs[-1]
        year, month = last["period"].split("-")
        row = next(ln for ln in client.get(url).text.splitlines() if ln.startswith(f'"{code}"') and ln.split()[1] == year)
        want = float(row.split()[1 + int(month)])
        lines.append(f"| G.17 {code} {metric}, {last['period']} | {want} | {last['value']} | "
                     f"{'match' if want == last['value'] else '**differs** (the Federal Reserve revises recent months; re-ingest to refresh)'} |")
    return lines


def main() -> None:
    today = dt.date.today().isoformat()
    rows, counts = [], {}
    with httpx.Client(headers=UA, timeout=30, follow_redirects=True) as client:
        for s in registry():
            status, code = check(client, s["url"])
            counts[status] = counts.get(status, 0) + 1
            rows.append(f"| `{s['slug']}` | {s.get('publisher', '—')} | <{s['url']}> | {status} | {code or '—'} |")
        spots = []
        for fn in (spot_check_cbp, spot_check_g17):
            try:
                spots += fn(client)
            except Exception as e:  # noqa: BLE001 - report, do not hide
                spots.append(f"| {fn.__name__} | — | — | could not run: {type(e).__name__}: {e} |")
    doc = ["# Source verification", "", f"_Generated by `scripts/verify_sources.py` on {today}. Re-run it to refresh; do not edit by hand._", "",
           "## Data spot-checks", "", "Values recomputed from the publishers' raw files and compared with the committed snapshots.", "",
           "| Check | Publisher's file | Atlas snapshot | Result |", "|---|---|---|---|", *spots, "",
           "## Source reachability", "", "Summary: " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())) + ".", "",
           "\"Blocked to automated check\" means the site answered 401/403/405/429 to a scripted request (common for OSHA, CISA, ISO and some "
           "company sites). The page was not shown to be missing; check it in a browser.", "",
           "| Source | Publisher | URL | Result | HTTP |", "|---|---|---|---|---|", *rows, ""]
    OUT.write_text("\n".join(doc))
    print(f"wrote {OUT.relative_to(ROOT)}: {counts}")
    print("\n".join(spots))


if __name__ == "__main__":
    main()
