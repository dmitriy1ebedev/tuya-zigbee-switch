# BSEED first OTA preflight — HOLD

Preparation only. No OTA command, converter installation, relay change or scheduled deployment is authorized by this document. The owner must explicitly authorize the first physical update separately, and the technical gates below must pass.

Reviewed source: 906388a98ca7d522a35860098165f33eb3fc823d. Fresh isolated host tests: 26 passed in 4.31 s; no GitHub Actions run recorded for that source commit. Full regression and TC32 target build not verified at this commit.

## Board and image selection

Exact target family: TS011F / _TZ3210_zifx0xoj / ZTU / TLSR8258. The device database entry OUTLET_BSEED_BORUIDAPLS_PM_TS011F is marked in_progress and says power monitoring is not implemented. Stock OTA manufacturer 4417 (0x1141), image type 54179 (0xd3a3); target custom image type 47006. Stock and custom image types must not be interchanged. Check exact image headers, SHA256, version, board config, boot layout and build provenance. Never force a mismatching image. No production artifact is approved.

## Critical source audit

- src/zigbee/relay_cluster.c: power cycle implementation is guarded by HAL_STUB, not available in physical firmware. Cancellation may leave a stale pending record after a failed NVM write; a subsequent reset can re-energize the relay. Verify fault injection, physical protection priority, cancellation and reset semantics before enabling hardware.
- src/telink/ota_reformating/ensure_ota_scheme.c: relocation accepts sizes up to 0x40000. With destination 0x40000, source at 0x8000 has only 0x38000 bytes before overlap, and source at 0x20000 only 0x20000. Copying forward with sector erasure can destroy unread source bytes in overlapping cases. Header startup flag is copied before the rest of the image is verified; power-loss safety and boot-selection behavior are unproven. Old startup flags are invalidated after copying. These are static findings, not reproduced board failures. Validate bounds including rounded page/sector extent, boot scheme, staged commit marker, interruption at every write/erase, final image integrity and original recovery route. Do not patch bootloader on guesswork.
- .github/workflows/build.yml: workflow_dispatch only; builds all enabled boards and publishes binaries/converters/index changes with git push. This is not a suitable default for a preparation-only single-board experiment. Use an isolated build with no publication or deployment step; pin toolchain and SDK; retain artifact digest, map, test evidence.
- Meter core is hardware-independent only. Exact metering chip, signal pinout, calibration, physical V/A/W data, NVM persistence and protection behavior are unverified.
- Zigbee2MQTT native converter remains unimplemented; synthetic metadata tests are not physical acceptance.

## Preflight sequence (no execution implied)

1. Record read-only live inventory and existing HA entity identities for the selected test socket. Keep private IEEE addresses and configuration backups local, never in the public repository.
2. Verify exact board configuration, metering/protection behavior, and original firmware recovery capability. Preserve network identity, calibration, and device settings; a coordinator backup is not a microcontroller firmware backup.
3. Review all first-party source and relevant SDK integration. Fix critical findings, add fault-injection tests; run full host regression and target compile/link on the pinned candidate.
4. Build only the intended test board. Inspect OTA metadata and file size against verified flash layout; verify checksums and safe recovery. No automatic OTA index entry.
5. Verify the native Z2M definition and migration of state, power, voltage, current, energy, startup behavior, and discovery; do not modify the live installation during preparation.
6. Obtain separate owner authorization for the exact artifact and test socket; recheck load and availability immediately before any update. Never target the infrastructure socket.
7. Only following authorization and successful technical gates, perform supervised single-device update and confirm rejoin, switching, metering, reporting, protections, restart recovery, and autonomous power cycle. Stop on failure; no deployment to other sockets.

Current verdict: HOLD. No target firmware, recovery evidence, hardware metering implementation or native converter has passed the gate.
