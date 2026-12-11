# TC32 compile-only verification — 2026-12-11

Source commit: 82fa269bb947a38dcc3737f06091f102ce160463. Hardware deployment remains HOLD. No OTA image or firmware binary was produced, published, or sent to a device.

## Toolchain and dependencies
- Telink GCC 4.5.1.tc32-elf-1.5, toolchain v2.0, archive SHA-256 verified against upstream: 33b854be3e3db3dba4b4dacdda2cd4ea1c94dfd4d562864a095956de7991b430.
- Telink SDK 3.7.2.0 pinned at d5bc2f7b0c1f8536fe21c8127ca680ea8214bc8e. Downloaded ZIP SHA-256 dcb6834c76c31993a735f0df4aaf5f387366b291b9f32d9de9eb424f774360e1 (recorded, not an independently published checksum). ZIP integrity test passed.
- x86-64 toolchain runs on ARM64 using existing QEMU. Missing libz.so.1 resolved by downloading Debian trixie amd64 zlib1g 1:1.3.dfsg+really1.3.1-1+deb13u1 via signed repository metadata and extracting locally. Package SHA-256 8c27c342230503b73dfde629642c3b352e87b554e06d60cf58772f236a305ceb. No system libraries installed/replaced. First mirror timed out; second official mirror succeeded.

## Actual result
Compile-only router target, exact upstream BSEED configuration, version 0, no OTA generation. The 150-second limit was reached (exit 124). 32 object files exist; no ELF or BIN. Compiler warning: hal/system.c:12:1, noreturn function hal_system_reset does return. Investigate before release; no application compile error seen before timeout. Object-level symbols confirm hal_ota_cluster_setup, hal_zigbee_init_ota, ota_process_msg_callback, ota_callback and ota_preamble, with unresolved SDK references ota_init, ota_queryStart, ota_mcuReboot. Meter driver object contains metering_bl0937_init/deinit and its callback. These are not evidence of final linkage or functioning OTA/metering.

The SDK linker script asserts minimum 0x800 bytes stack reservation and RAM end below 0x850000. No linked RAM usage or binary flash size available. Power Cycle remains HAL_STUB only; hardware metering remains disabled. Boot compatibility, actual subsequent OTA and rollback are unverified.

## Next verification
Resume incremental compile in the same isolated working tree or run a clean native x86-64 compile-only job on an authorized runner. Limit host load; do not use the upstream publishing workflow. Inspect final ELF sections, linker symbols, map, binary length, active OTA functions and disabled feature guards. Do not treat successful linkage as physical acceptance.

The bounded compile process exited and no compiler remained running. Both test and infrastructure sockets read ON through HA. No hardware commands were issued.
