# TC32 linked ELF verification — 2026-12-11

Hardware deployment remains HOLD. Compile-only source commit 82fa269bb947a38dcc3737f06091f102ce160463. No source changes during this build. Existing local incremental build, GCC 4.5.1 TC32 and Telink SDK 3.7.2.0 under QEMU on ARM64. Exact BSEED configuration from device database; Router, image type 47006, version 0. No OTA/BIN generated.

## Results
166 object files, complete SDK compilation, link exit 0. Last incremental build took 357.27 seconds; all build and inspection processes completed. ELF format elf32-littletc32. SHA-256 ab193dc4003f055dfae2f1d1b393a7cf76aa86f2bf8bc711b56d803673201c25.

Linker symbols:
- _bin_size_ = 0x2d4a1 (185505 bytes; 181.16 KiB before OTA packaging). Conservative SDK limit 208 KiB; remaining 27487 bytes. Actual on-device layout still unverified.
- _ram_end_ = 0x84a500, _stack_end_ = 0x850000. Relative to RAM base 0x840000, reserved extent 42240 bytes (41.25 KiB), including linker minimum stack reservation; gap 23296 bytes (22.75 KiB). Runtime high-water mark unknown.
- Sections: vectors 592, ram_code 5840, text 172976, rodata 5408, data 688, bss 30462, custom_data 1 bytes.

OTA symbols linked: ota_process_msg_callback, hal_ota_cluster_setup, hal_zigbee_init_ota, ota_mcuReboot, ota_init, ota_queryStart, ota_callback, ota_preamble. Meter driver metering_bl0937_init linked. No cycle_start symbol: Power Cycle still HAL_STUB only. Metering configuration remains disabled on hardware. Successful linking does not prove working OTA or active metering.

## Open findings
nm -u lists seven undefined symbols despite exit 0: flash_erase_otp, flash_read_otp, flash_write_otp, zcl_gp_commissioningNotificationCmd, zcl_gp_notificationCmd, zcl_gp_proxyTableRspCmd, zcl_gp_register. Link uses --gc-sections -nostartfiles; objdump -r displayed no relocation records. Determine whether these are discarded/unreferenced SDK declarations or reachable code before release. Green Power enabled by router config. No claim of clean symbol closure yet. Existing noreturn warning: SDK mcu_reset writes reset register 0x06f, value 0x20, and is declared inline void; behavior after that write needs verification.

## Release gate
Still NO-GO: actual board pinout, calibration, protections, hardware Power Cycle, native Z2M definition, recovery and boot layout remain unverified. Target ELF is a compile-only research result, not a deployable OTA. No production config or device changes. Both sockets read ON through HA. No new firmware image produced or published.
