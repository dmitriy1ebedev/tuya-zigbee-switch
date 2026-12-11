"""Offline release check for a captured Zigbee2MQTT bridge/devices payload.

This never connects to MQTT, sends commands, or proves physical operation.
"""
import argparse
import json
from pathlib import Path

MODEL = "TS011F-BD-PM"
MANUFACTURER = "zifx0xoj"
REQUIRED = {"state": (7, None), "power": (1, "W"),
            "voltage": (1, "V"), "current": (1, "A"),
            "energy": (1, "kWh"), "power_outage_memory": (3, None),
            "power_cycle": (2, None)}
RELAY_CLUSTERS = {"genOnOff", "haElectricalMeasurement", "seMetering"}
REPORTS = {("genOnOff", "onOff"), ("haElectricalMeasurement", "rmsVoltage"),
           ("haElectricalMeasurement", "rmsCurrent"),
           ("haElectricalMeasurement", "activePower"),
           ("seMetering", "currentSummDelivered")}


def flatten(exposes):
    for expose in exposes:
        if "property" in expose:
            yield expose
        yield from flatten(expose.get("features", []))


def check(devices, ieee, build_id):
    errors = []
    matches = [d for d in devices if d.get("ieee_address") == ieee]
    if len(matches) != 1:
        return ["expected exactly one matching IEEE address"]
    d = matches[0]
    if (d.get("model_id"), d.get("manufacturer")) != (MODEL, MANUFACTURER):
        errors.append("unexpected firmware identity")
    if not build_id or d.get("software_build_id") != build_id:
        errors.append("candidate build ID mismatch")
    if d.get("type") != "Router" or not d.get("supported") or d.get("disabled"):
        errors.append("not an enabled supported router")
    if not d.get("interview_completed") or d.get("interviewing"):
        errors.append("interview incomplete")
    definition = d.get("definition") or {}
    if definition.get("source") != "native":
        errors.append("native Zigbee2MQTT definition missing")
    if not definition.get("supports_ota"):
        errors.append("OTA not exposed")
    exposes = list(flatten(definition.get("exposes", [])))
    for prop, (access, unit) in REQUIRED.items():
        found = [e for e in exposes if e.get("property") == prop]
        if len(found) != 1:
            errors.append(f"missing or ambiguous unsuffixed property: {prop}")
            continue
        e = found[0]
        if (e.get("access", 0) & access) != access:
            errors.append(f"incorrect access: {prop}")
        if unit is not None and e.get("unit") != unit:
            errors.append(f"incorrect unit: {prop}")
    endpoints = d.get("endpoints", {})
    relay = endpoints.get("2", {})
    if not RELAY_CLUSTERS.issubset(relay.get("clusters", {}).get("input", [])):
        errors.append("relay endpoint 2 is missing required clusters")
    reports = {(r.get("cluster"), r.get("attribute")) for r in relay.get("configured_reportings", [])}
    for cluster, attr in sorted(REPORTS - reports):
        errors.append(f"reporting not configured: {cluster}/{attr}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--ieee", required=True)
    parser.add_argument("--build-id", required=True)
    args = parser.parse_args()
    errors = check(json.loads(args.snapshot.read_text()), args.ieee, args.build_id)
    for error in errors:
        print(f"HOLD: {error}")
    if not errors:
        print("PASS: metadata contract only; physical acceptance still required")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
