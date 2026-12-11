# BSEED development gate — 2026-12-11

Research branch based on upstream PR #556, pinned at b1c159201e07ffcd87f8c5f1514928168f8602e8. Simulator-only experiment, not production firmware. No OTA image is produced or approved. Main is intentionally kept at upstream.

## Evidence
- Prior local simulator regression: 373 tests passed, including 12 new Power Cycle tests and ARM64 test-harness portability correction. CI must independently reproduce this result.
- Exact target device database entry: OUTLET_BSEED_BORUIDAPLS_PM_TS011F / TS011F / _TZ3210_zifx0xoj / ZTU / TLSR8258. Upstream marks status in_progress, power monitoring not implemented.
- Relevant upstream main sources reviewed at c02f5ff50d1b274c2b63c74f7db275b329ae7213.
- Upstream PR #314 is an open GPIO pulse-counter implementation, not complete metering. Stub handle is declared as a pointer but compared with integer handles; reset incorrectly rejects valid handle zero. Counter allocation, timer ownership, stop/read/reset dead time, input validation, and cleanup need verification.
- Existing button GPIO callbacks defer dispatch and disable IRQs, so do not reuse them blindly for high-frequency metering.
- Configuration token M selects momentary switch behavior, not metering. Endpoint allocation and attribute storage must be extended with bounds checks. No chip type or metering GPIO pinout is verified for this specific board.
- Reference: https://github.com/vasilevrv/tlsr8258-socket-pwmeter (BL0937 and HLW8032). Different pinout, different boot layout, host-tested only per README; do not copy board constants or binaries. Verify license and SDK compatibility before reusing code.
- Upstream Telink OTA reformatting migrates images from 0x8000 or 0x20000 to alternate slot and invalidates old boot flags. Full factory recovery requires a verified image, compatible bootloader and recovery path. No rollback guarantee.

## Release blockers
1. Keep the prototype behind HAL_STUB. Audit reset between each NVM operation and GPIO transition; add injected NVM failure tests. A stale pending record after unsuccessful cancellation can re-energize after reboot; current checksum is not a robust transactional journal. Verify physical protection priority, explicit cancellation, and recovery semantics.
2. Identify exact metering IC, pins and calibration through board-specific evidence. Do not energize unknown GPIO or guess coefficients. Preserve existing per-unit calibration and protection behavior.
3. Add metering HAL/backend and invalid/stale data handling, overflow-safe energy accumulation and flash-wear-aware persistence; use standard Zigbee Electrical Measurement 0x0B04 and Metering 0x0702, documented units, standard reporting/binding, and tests for overflow, lost samples, invalid frames and reboot. Do not report synthetic zeros as valid measurements.
4. Review all first-party source files and SDK integration; current audit covers relevant subsystems, not every file.
5. CI first: reproducible pinned SDK/toolchain, simulator regression, then TC32 build and resource map. No hardware update without independent rollback and electrical safety acceptance.
