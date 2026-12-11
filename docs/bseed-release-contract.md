# BSEED development release contract

Status: HOLD for hardware deployment. This branch is source development, not an OTA release.

Target: BSEED TS011F / _TZ3210_zifx0xoj / ZTU / TLSR8258. The proposed custom identity is TS011F-BD-PM / zifx0xoj. Current upstream config puts the relay on endpoint 2 and the switch on endpoint 1; stock relay is endpoint 1. Do not assume migration preserves Home Assistant discovery unique IDs or existing entities.

Compatibility baseline observed: Zigbee2MQTT 2.14.3, zigbee-herdsman-converters 26.125.0, zigbee-herdsman 11.2.0.

## Release requirements
- Native Zigbee2MQTT definition, no extra coordinator or bridge. A development converter may be isolated in a test instance; no production external converter is installed by this branch.
- Unsuffixed MQTT properties: state (read/set/get), power (W), voltage (V), current (A), energy (kWh), power_outage_memory (state/set), power_cycle (set). Map relay and metering to the actual endpoint, currently proposed as endpoint 2.
- Standard OnOff, Electrical Measurement and Metering clusters; real attribute reads, multiplier/divisor, binding, reporting, and independently measured telemetry. No fabricated zero readings.
- Preserve or explicitly migrate existing HA entities, automations, discovery, Apple Home and Alice mapping. Test coordinator restart, reinterview and OTA identity.
- One-command autonomous OFF then ON after 10 seconds, no second coordinator frame, no repeated cycle on duplicates, correct handling of cancellation, flash faults, electrical faults and resets.
- Preserve electrical protections and per-device calibration; never guess chip type, GPIO assignment or protective thresholds.
- Recoverability: verified original image and compatible recovery procedure; no hardware OTA until accepted.
- Full first-party code review, SDK/license review, reproducible TC32 build, complete regression and hardware acceptance on an isolated test device before release.

## Changes in this branch
The energy core integrates cumulative pulse counts with a per-device rational calibration, retained fractional remainder, wrap handling, plausibility bounds and sticky overflow fault. It has no GPIO/relay I/O and is not included in production builds. A backend must invalidate the baseline when a discontinuity is known; small plausible meter resets cannot be detected from counts alone. Actual voltage/current/power acquisition, NVM persistence and calibration are not implemented.

The Telink millisecond accumulator divides the raw delta before adding its remainder to prevent uint32 overflow at a near-wrap polling interval. The raw clock still needs polling more frequently than its wrap period. This change has host tests but has not been linked with the target TC32 toolchain.

The offline Z2M metadata gate reads an already captured bridge/devices payload, requires a selected IEEE and expected build ID, native definition, exact identity, router status, required unsuffixed exposes, units, clusters and configured reporting. It does not send any command and does not prove live operation. Fixtures are synthetic. See helper_scripts/bseed_z2m_gate.py.

## Evidence and sources
- Upstream romasku/tuya-zigbee-switch PR #556: local per-relay timer; audit ZCL offWaitTime semantics rather than copying them for power cycle.
- Upstream PR #314: hardware counters are incomplete; review timer resource ownership, handle 0, reset/cleanup and pulse losses.
- vasilevrv/tlsr8258-socket-pwmeter: reference for two meter architectures, not copied; permission to reuse implementation and exact board match are unverified.
- Zigbee2MQTT 2.14.3 lib/extension/bridge.ts; converters 26.125.0 src/lib/modernExtend.ts: metadata schema and integration contracts.

## Test command
python -m pytest -q tests/test_meter_energy_core.py tests/test_telink_clock_boundary.py tests/test_bseed_z2m_gate.py

Previous host baseline: 373 tests passed at e7cbb6bb8c8fabb4b351a09eea418c8a818c7da4 (prior simulator run). New focused host checks: 26 tests passed, including 3200 randomized meter arithmetic comparisons. Full regression on this candidate, native converter implementation, target build and physical acceptance remain open. No deployable firmware artifact or release tag is approved.
