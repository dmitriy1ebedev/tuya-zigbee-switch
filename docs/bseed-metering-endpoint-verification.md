# Metering endpoint integration verification

Baseline: 7191319a895de0d8c164f9448512d077ab473530. Hardware remains on HOLD.

- Reproduced six failures in nine new synthetic-device integration tests before changes.
- Metering is restricted to HAL_STUB and a single relay without covers or battery. Reject malformed, duplicate or overlapping metering pins. On physical builds the E token remains disabled. No hardware pins were inferred or enabled.
- Both metering clusters are attached to the relay endpoint (2 for the one-button/one-relay fixture), not the button endpoint; the generator uses the same relay name. No changes to the board database, OTA indexes, generated production converters, loader or binaries.
- Fresh isolated ARM64 build of both stub targets succeeded. After changes: 9/9 focused tests, 408/408 full Python tests, 28/28 Node OTA tests, exit 0. Generated converter for two synthetic fixtures passed node --check; exactly one metering relay definition, two existing Countdown definitions retained. No converter was loaded into Zigbee2MQTT.
- The prototype still does not establish physical metering calibration, measured electrical behavior, protection priorities, production Power Cycle or subsequent OTA. TC32 compiler not installed on the ARM64 host; QEMU is present but no target build was run. No physical update or relay command sent. Existing release and checkpoint branches remain unchanged.
