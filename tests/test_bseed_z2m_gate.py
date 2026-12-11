"""Synthetic metadata fixtures; a passing test is not a real interview."""
import copy
import importlib.util
from pathlib import Path
import pytest

spec = importlib.util.spec_from_file_location("gate", Path(__file__).resolve().parents[1] / "helper_scripts/bseed_z2m_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
IEEE = "0x0000000000000001"
BUILD = "test-build"

@pytest.fixture
def candidate():
    return {"ieee_address": IEEE, "model_id": "TS011F-BD-PM", "manufacturer": "zifx0xoj",
            "software_build_id": BUILD, "type": "Router", "supported": True,
            "interview_completed": True, "interviewing": False,
            "definition": {"source": "native", "supports_ota": True,
                "exposes": [{"type": "switch", "features": [{"property": "state", "access": 7}]}] +
                    [{"property": p, "access": a, "unit": u} for p, (a,u) in gate.REQUIRED.items() if p != "state"]},
            "endpoints": {"2": {"clusters": {"input": sorted(gate.RELAY_CLUSTERS)},
                "configured_reportings": [{"cluster": c, "attribute": a} for c,a in sorted(gate.REPORTS)]}}}

def check(candidate):
    return gate.check([candidate], IEEE, BUILD)

def test_complete_metadata(candidate):
    assert check(candidate) == []

def test_reject_stock(candidate):
    candidate.update(model_id="TS011F", manufacturer="_TZ3210_zifx0xoj")
    assert "unexpected firmware identity" in check(candidate)

def test_reject_stale_build(candidate):
    candidate["software_build_id"] = "older"
    assert "candidate build ID mismatch" in check(candidate)

def test_reject_external_definition(candidate):
    candidate["definition"]["source"] = "external"
    assert "native Zigbee2MQTT definition missing" in check(candidate)

def test_reject_suffix(candidate):
    candidate["definition"]["exposes"][0]["features"][0]["property"] = "state_relay"
    assert "missing or ambiguous unsuffixed property: state" in check(candidate)

def test_reject_duplicate_property(candidate):
    candidate["definition"]["exposes"].append({"property": "state", "access": 7})
    assert "missing or ambiguous unsuffixed property: state" in check(candidate)

def test_reject_missing_meter_clusters(candidate):
    candidate["endpoints"]["2"]["clusters"]["input"] = ["genOnOff"]
    assert "relay endpoint 2 is missing required clusters" in check(candidate)

def test_reject_missing_reporting(candidate):
    candidate["endpoints"]["2"]["configured_reportings"] = []
    assert len([e for e in check(candidate) if e.startswith("reporting not configured")]) == 5

def test_reject_bad_units_or_access(candidate):
    for e in candidate["definition"]["exposes"]:
        if e.get("property") == "energy": e["unit"] = "Wh"
        if e.get("property") == "power_cycle": e["access"] = 1
    errors = check(candidate)
    assert "incorrect unit: energy" in errors
    assert "incorrect access: power_cycle" in errors

def test_reject_incomplete_interview_and_no_ota(candidate):
    candidate["interview_completed"] = False
    candidate["definition"]["supports_ota"] = False
    assert {"interview incomplete", "OTA not exposed"}.issubset(check(candidate))

def test_reject_duplicate_ieee(candidate):
    assert gate.check([candidate, copy.deepcopy(candidate)], IEEE, BUILD)
