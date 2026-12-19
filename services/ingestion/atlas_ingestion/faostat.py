"""FAOSTAT Fertilizers by Nutrient (bulk download) - United States rows only."""
from __future__ import annotations

import csv
import io
import zipfile
from datetime import date

from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file

URL = "https://bulks-faostat.fao.org/production/Inputs_FertilizersNutrient_E_All_Data_(Normalized).zip"
ELEMENTS = {"Production": "fertilizer-production", "Agricultural Use": "fertilizer-agricultural-use",
            "Import quantity": "fertilizer-imports", "Export quantity": "fertilizer-exports"}
ITEMS = {"Nutrient nitrogen N (total)": ("nutrient:N", "Nitrogen (N)"),
         "Nutrient phosphate P2O5 (total)": ("nutrient:P2O5", "Phosphate (P2O5)"),
         "Nutrient potash K2O (total)": ("nutrient:K2O", "Potash (K2O)")}
FLAGS = {"A": "A: official figure", "E": "E: estimated value", "I": "I: imputed value", "X": "X: figure from international organizations",
         "B": "B: time series break", "T": "T: unofficial figure", "M": "M: missing value", "P": "P: provisional value"}


def parse_faostat(text: str, area: str = "United States of America") -> list[ObservationRecord]:
    out: list[ObservationRecord] = []
    for row in csv.DictReader(io.StringIO(text)):
        if row["Area"] != area or row["Element"] not in ELEMENTS or row["Item"] not in ITEMS:
            continue
        if row["Unit"] != "t":
            continue
        key, label = ITEMS[row["Item"]]
        raw = row["Value"].strip()
        flag = row.get("Flag", "").strip()
        missing = raw == "" or flag == "M"
        out.append(ObservationRecord(
            metric=ELEMENTS[row["Element"]], entity_type="nutrient", entity_key=key, entity_label=label, region_code="US",
            period=row["Year"], unit="tonnes of nutrient", value=None if missing else float(raw),
            suppression_status="not_available" if missing else "none", quality_flag=FLAGS.get(flag, flag or None),
            coverage="FAOSTAT Fertilizers by Nutrient, United States of America",
            verification_status="verified"))
    return out


def fetch() -> Snapshot:
    snap = Snapshot(dataset="faostat-fertilizers-nutrient", adapter="faostat", version_label=date.today().isoformat(),
                    retrieved_at=date.today(), source_urls=[URL])
    with http_client() as client:
        path = download(client, URL, get_settings().raw_dir / "faostat" / "fertilizers_nutrient.zip")
    snap.raw_checksums[path.name] = sha256_file(path)
    with zipfile.ZipFile(path) as zf:
        name = next(n for n in zf.namelist() if "All_Data" in n and n.endswith(".csv"))
        text = zf.read(name).decode("latin-1")
    snap.records = parse_faostat(text)
    snap.notes.append("Only United States rows in tonnes of nutrient are retained. FAO flags are preserved in quality_flag.")
    return snap
