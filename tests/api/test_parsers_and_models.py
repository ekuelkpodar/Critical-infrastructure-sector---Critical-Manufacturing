"""Ingestion parsers (pure functions), simulations and assessment scoring."""
from atlas_analytics.assessment import score
from atlas_ingestion.bls import parse_bls
from atlas_ingestion.cbp import parse_cbp, sector_totals
from atlas_ingestion.fed_g17 import parse_g17
from atlas_ingestion.tri import aggregate_tri
from atlas_simulation.models import MODELS, parameter_schema, run_model, sensitivity
from sector_core.sectors import CRITICAL_MANUFACTURING, active_config, active_profile

CBP = """fipstate,naics,lfo,emp_nf,emp,qp1_nf,qp1,ap_nf,ap,est
48,336///,-,G,174000,G,1,G,9000000,1277
48,3361//,-,D,0,D,0,D,0,40
48,336///,C,G,100,G,1,G,1,5
48,311///,-,G,5,G,1,G,1,9
48,325///,-,G,5,G,1,G,1,9
"""


def test_active_sector_is_critical_manufacturing_sector_04():
    cfg = active_config()
    assert cfg is CRITICAL_MANUFACTURING and cfg.number == 4
    assert cfg.classification_roots == ("331", "333", "335", "336")
    assert active_profile().sector_total_codes == ("331", "333", "335", "336")


def test_cbp_parser_keeps_subsector_totals_and_marks_withheld_cells_missing():
    rows = parse_cbp(CBP, 2023, national=False)
    assert rows and all(r.entity_key.split(":")[1][:3] in ("331", "333", "335", "336") for r in rows)   # 311 and 325 are ignored
    tx = [r for r in rows if r.region_code == "48"]
    est = [r for r in tx if r.metric == "establishments" and r.entity_key == "naics:336"]
    assert len(est) == 1 and est[0].value == 1277          # the legal-form sub-row (lfo=C) is not double counted
    emp = [r for r in tx if r.metric == "employment" and r.entity_key == "naics:3361"]
    assert emp and emp[0].value is None and emp[0].suppression_status == "suppressed_by_source"   # withheld is missing, never zero
    absent = [r for r in rows if r.region_code == "01"]
    assert absent and all(r.value is None and r.suppression_status == "suppressed_by_source" for r in absent)


def test_sector_total_is_published_only_when_every_subsector_is_published():
    full = """fipstate,naics,lfo,emp_nf,emp,qp1_nf,qp1,ap_nf,ap,est
48,331///,-,G,10,G,1,G,1,1
48,333///,-,G,20,G,1,G,1,2
48,335///,-,G,30,G,1,G,1,3
48,336///,-,D,0,D,0,D,0,4
"""
    rows = parse_cbp(full, 2023, national=False)
    totals = sector_totals(rows, ("331", "333", "335", "336"), "critical-manufacturing", "Critical Manufacturing")
    tx = {r.metric: r for r in totals if r.region_code == "48"}
    assert tx["establishments"].value == 10 and tx["establishments"].entity_key == "sector:critical-manufacturing"
    assert tx["establishments"].quality_flag and "sum" in tx["establishments"].note.lower()
    assert tx["employment"].value is None               # 336 employment is withheld, so the total is not computed
    assert sector_totals(rows, (), "x", "X") == []


G17 = """"G336" 2025 100.1 101.2 102.3 103.4 104.5 105.6 106.7 107.8 108.9 109.0 110.1 111.2
"G336" 2026 112.0 113.0 114.0 115.0 116.0 117.0 118.0 119.0 120.0 121.0 122.0
"G325" 2026 90.0 90.0 90.0 90.0 90.0 90.0 90.0 90.0 90.0 90.0 90.0 90.0
"G336" 1999 1 2 3 4 5 6 7 8 9 10 11 12
"""


def test_g17_parser_keeps_published_months_only():
    rows = parse_g17(G17, "industrial-production-index", {"G336": ("naics:336", "Transportation equipment")}, start_year=2000)
    assert {r.entity_key for r in rows} == {"naics:336"}                 # unknown series and pre-start years are ignored
    periods = [r.period for r in rows]
    assert periods[0] == "2025-01" and "2026-11" in periods and "2026-12" not in periods   # an unpublished month is omitted, not filled
    assert all(r.unit == "index" and r.period_type == "month" and "G336" in r.coverage for r in rows)


def _tri(trifd, st, naics, total="100"):
    return {"TRIFD": trifd, "ST": st, "PRIMARY NAICS": naics, "UNIT OF MEASURE": "Pounds", "TOTAL RELEASES": total}


def test_tri_aggregation_suppresses_small_cells_and_adds_sector_total():
    rows = [_tri(f"F{i}", "TX", "331110") for i in range(4)] + [_tri("G1", "OH", "336111"), _tri("H1", "TX", "325199")]
    groups = {"331": "Primary metals", "3311": "Iron and steel mills", "336": "Transportation equipment"}
    out = aggregate_tri(rows, 2024, min_cell=3, groups=groups, sector=("critical-manufacturing", "Critical Manufacturing"))
    get = lambda m, k, r: next(o for o in out if o.metric == m and o.entity_key == k and o.region_code == r)  # noqa: E731
    assert get("tri-reporting-facilities", "naics:331", "48").value == 4
    assert get("tri-total-releases", "naics:331", "48").value == 400
    oh = get("tri-reporting-facilities", "naics:336", "39")
    assert oh.value is None and oh.suppression_status == "suppressed_by_platform"   # one facility: never shown
    assert get("tri-reporting-facilities", "sector:critical-manufacturing", "US").value == 5   # the 325 facility is excluded
    assert not [o for o in out if o.entity_key == "naics:3311" and o.region_code != "US"]   # industry groups: national only
    assert all(not hasattr(o, "facility_id") for o in out)


def test_bls_parser_ignores_unknown_series_and_missing_values():
    sid = next(iter(active_profile().bls_series))
    payload = {"status": "REQUEST_SUCCEEDED", "message": [], "Results": {"series": [
        {"seriesID": sid, "data": [{"year": "2026", "period": "M10", "value": "377.385", "footnotes": [{}]}, {"year": "2026", "period": "M09", "value": "-", "footnotes": [{}]},
                                   {"year": "2026", "period": "M13", "value": "370.0", "footnotes": [{}]}]},
        {"seriesID": "UNKNOWN", "data": [{"year": "2026", "period": "M10", "value": "1", "footnotes": [{}]}]}]}}
    records, _ = parse_bls(payload)
    assert {r.period for r in records if r.value is not None} == {"2026-10"}
    assert all(r.value is None or r.value > 0 for r in records)


def test_every_simulation_is_reproducible_and_labelled_synthetic():
    for slug in MODELS:
        a, b, c = run_model(slug, {}, 7), run_model(slug, {}, 7), run_model(slug, {}, 8)
        assert a["series"] == b["series"] and a["summary"] == b["summary"], slug
        assert a["synthetic"] is True and "synthetic" in a["notice"].lower()
        assert a["seed"] == 7 and a["headline"]["label"]
        if slug != "inventory-dynamics":                    # the system-dynamics model is deterministic
            assert a["series"] != c["series"], slug


def test_simulation_parameters_are_bounded_and_levers_are_defensive():
    import pytest
    for slug in MODELS:
        schema = parameter_schema(slug)
        assert schema and all(p["min"] <= p["default"] <= p["max"] for p in schema)
        with pytest.raises(Exception):
            run_model(slug, {schema[0]["name"]: schema[0]["max"] * 1000 + 1e9}, 1)
        s = sensitivity(slug, {}, 3)
        levers = {p["name"] for p in schema if p["lever"]}
        assert {r["parameter"] for r in s["rows"]} <= levers and s["rows"]


def test_more_reserve_inventory_does_not_reduce_service_level():
    low = run_model("supply-disruption", {"reserve_days": 0}, 11)["headline"]["value"]
    high = run_model("supply-disruption", {"reserve_days": 20}, 11)["headline"]["value"]
    assert high >= low


TEMPLATE = {"scale": [{"level": i, "name": n} for i, n in enumerate(["Not assessed", "Initial", "Developing", "Defined", "Managed", "Continuously improving"])],
            "disclaimer": "educational", "domains": [
                {"key": "a", "name": "A", "practices": [{"key": "a1", "text": "A1", "evidence": "doc"}, {"key": "a2", "text": "A2"}]},
                {"key": "b", "name": "B", "practices": [{"key": "b1", "text": "B1"}]}]}


def test_assessment_scoring_treats_unrated_as_missing_not_zero():
    r = score(TEMPLATE, {"a1": {"level": 4, "evidence_checked": True}, "ghost": {"level": 5}})
    a, b = r["domains"]
    assert a["average"] == 4 and a["assessed"] == 1          # a2 is unrated and excluded, not averaged in as 0
    assert b["average"] is None and b["level_name"] == "Not assessed"
    assert r["overall"] == 4 and r["completion"]["assessed"] == 1 and r["completion"]["practices"] == 3
    empty = score(TEMPLATE, {})
    assert empty["overall"] is None and all(not v for v in empty["roadmap"].values())


def test_assessment_roadmap_prioritises_lowest_practices():
    r = score(TEMPLATE, {"a1": {"level": 1}, "a2": {"level": 2}, "b1": {"level": 3}})
    assert [x["practice"] for x in r["roadmap"]["Now"]] == ["A1"]
    assert [x["practice"] for x in r["roadmap"]["Next"]] == ["A2"]
    assert [x["practice"] for x in r["roadmap"]["Later"]] == ["B1"]
