# BSEED external OTA evidence — 2026-12-11

**HOLD. Preparation only. No live update or automatic OTA.**

## Independent published-image verification

Reviewed upstream commit c48d237b06bf27cf5450f095ca8bff35b96c1fc8, board OUTLET_BSEED_BORUIDAPLS_PM_TS011F. Fetched both actual binary files via GitHub, not only index entries. Both are 182194 bytes, with a 182132-byte Telink payload. Payloads are byte-identical, CRC32 f04f3e1d. SHA-512 was independently calculated using a pure implementation tested against standard empty-string and abc vectors. Both matched the recorded index.

- Transition (54179, 0xffffffff), Git blob 823359b27779f7575b78d7c245320df5d72c0a7d, SHA-512 f070aaf89c39d7e096b5fd33a2e92767f181b7aa62fb7a52cafca983385ced41c5f5df174c6390a788eb62680c466cccecea2c249a61adcf939dabee7664ec85.
- Custom update (47006, 285421568), Git blob 5a8d36f014f1111ba1ac75701409a871a9f52459, SHA-512 ef088f8e7616469222022c9716fdf4b4e56db79f6d56c694ecb2a8f38710468e32fd40a9d2621b21b246152828153813571d5bb20f7f4f40e6289d942179c534.

These are upstream reference images, not approved fork firmware. Correct hashes do not establish device safety or recoverability.

## Cross-project findings

- https://github.com/romasku/tuya-zigbee-switch/pull/406 adds exact fingerprint, but metering remains unimplemented; no matching BSEED factory dump was found in the upstream bin/_factory/telink listing. The known issues page records prior versions losing further OTA support and router availability problems. See https://github.com/romasku/tuya-zigbee-switch/issues/255.
- https://github.com/doctor64/tuyaZigbee/blob/master/bootloader/bootloader.c checks source CRC before copying, verifies each copied page and uses a boot marker in its UART receive path. Its README warns about a defect preventing future OTA. Its board support and loader layout do not establish compatibility with BSEED.
- https://github.com/pvvx/ZigbeeTLc/blob/master/make_z/zb_bin_ota.py independently confirms the 56-byte OTA header and six-byte subelement header. Its BLE restore mechanisms are not BSEED recovery evidence.
- https://github.com/devbis/zigbee-devices-firmware describes MCUboot confirmation and automatic rollback after failed boot confirmation in its indexed README. Direct source retrieval failed. Its compatible pre-installed loader is a prerequisite; do not assume the stock BSEED supports it.
- https://github.com/vasilevrv/tlsr8258-socket-pwmeter describes both meter architectures and incomplete physical calibration, host-only verification and a different 1 MiB boot layout. Not a compatible binary. Code reuse permissions and exact meter chip/pins remain unverified.
- https://doc.telink-semi.cn/doc/en/software/res/sdk/zigbee/zigbee_sdk_developer_manual_en/ describes separate flash layouts, MAC and factory calibration preservation, and a 208 KB firmware limit for 512 KB multi-address OTA. The conservative validator now rejects payloads at or above 208*1024 bytes until the exact map is established. This is a conservative preparation restriction, not a proof of device flash capacity. The 182132-byte reference payload rounds up to 184320 bytes for sector bounds; it passes the non-overlap bound from 0x8000 but fails from 0x20000. The actual migration path remains unknown.
- https://www.zigbee2mqtt.io/guide/usage/ota_updates.html explicitly distinguishes automatic update checks from scheduled updates. Disabling checks alone does not prevent scheduled OTA. No production config changes are made here.

## New offline checks

Node v22.16.0: node --test tests/bseed_ota_structure.test.mjs tests/bseed_ota_manifest.test.mjs: 28 passed, 0 failed on isolated local source copies. Manifest validation compares board labels, digest, byte length, version, stage, source and commit-format. It cannot authenticate the manifest or prove that its metadata is true. The manifest must be independently reviewed and tied to a reproducible build; do not accept a manifest generated from an arbitrary input. No firmware is built, uploaded or scheduled by this checker.

## Hard blockers

Factory dump/recovery, actual flash layout and stock boot path, target TC32 build, power failure fault injection, electrical protections and exact board meter hardware, native Z2M definition and physical verification, independent CI. No full post-line source audit claim. No OTA until all mandatory technical gates and separate owner authorization.
