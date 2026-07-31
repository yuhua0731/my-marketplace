# ALLCAN-LED Flash Tool J-Link And Verify Failures

## Symptoms

- Pre-connect failure: `Failed to connect to JLink: Expected to be given a valid DLL`.
- Post-program failure: `Error while verifying programmed data` or `Failed to verify @ address ...`.
- A board may execute visible LED behavior after restart even when external-memory verification fails.
- Passing and failing results may vary by host, package, board, fixture, or electrical setup.

## Fault Tree

- Host/package DLL branch: resolve the actual J-Link DLL path, architecture, API/runtime version, package extraction directory, permissions, and target discovery before board diagnosis.
- External-memory layout/loader branch: map the verify address to the exact image and memory region; check image length/hash, erase range, loader algorithm, and expected/actual readback.
- Signal/power/fixture branch: compare SWD speed, cable, contact, ground, reset, power rails, QSPI signals, temperature, and board revision.
- Image/package skew branch: compare tool/package version, addresses, and image hashes; `zephyr.signed.bin` versus `app.bin` naming may indicate different packages and is not causal by itself.
- Functional-boot boundary: an internal application can run while external QSPI contents still fail verification.
- CAN runtime branch: out of scope unless post-flash CAN frames, node state, heartbeat, or communication failure is supplied.

## Evidence Needed

- Full flash-tool/PyInstaller/J-Link logs from DLL load through connect, erase, program, verify, reset, and boot.
- Resolved DLL path/version/architecture, J-Link serial/firmware, flash-tool/package version, command line, and image hashes.
- Verify address/range, expected and actual bytes, full readback hash, image size, erase range, and external-memory loader configuration.
- Same-board controlled matrix across host, J-Link, package, cable, fixture, power, and SWD speed, changing one variable at a time.
- Passing/failing board serial, revision, lot, power, temperature, ground, fixture/contact, SWD/reset/QSPI waveform, and rail captures.
- Post-flash firmware version/build ID, application self-test, and QSPI/config readback; LED color alone is insufficient.
- Implemented fix, deployment proof, and controlled post-fix retest.

## Logs And Files To Inspect

- `assets/component-test-pt-0078/001-image-3c7eb535e52d.jpg`: valid-DLL error, memory targets, addresses, and packaged-loader context.
- `assets/component-test-pt-0078/003-image-4e0454912dd5.jpg`: verify error and repeated `Failed to verify @ address 0x90020000` lines.
- `assets/component-test-pt-0078/002-source-IkkybyCWCo5F4lxz2RScpNPgnug.mp4`: verify UI, powered hardware, multi-color behavior, and operator audio.
- Raw outputs to recover: flash-tool console, JLinkExe/J-Link Commander log, memory readback, image manifests/hashes, version query, electrical captures, and cross-matrix record.

## Likely Causes

- For `Expected to be given a valid DLL`: packaged runtime cannot resolve or accept the required J-Link DLL/API even though a DLL file may exist in the extraction path.
- For same-address external-QSPI verify failure: deterministic image length, erase boundary, memory map, loader algorithm, or QSPI configuration before random board interference.
- For moving or setup-sensitive verify addresses: SWD/QSPI signal integrity, power/reset stability, ground, cable/fixture contact, timing, temperature, or board variation.
- Functional LED behavior can result from a valid internal STM application while QSPI config/readback remains incorrect.

## First Checks

1. Classify the failing stage: DLL/load, target connect, erase, program, verify/readback, reset/boot, or runtime.
2. For a DLL error, log the resolved path, architecture, runtime/API version, extraction directory, and J-Link discovery before touching hardware.
3. For a verify error, map the address to the memory target and image.
   - In `component-test-pt-0078`, `config.bin` is mapped to external `M32L4xx_QSPI` at `0x90000000`.
   - `0x90020000` is offset `0x20000` / 131,072 bytes in that region.
4. Preserve expected/actual bytes, image size/hash, erase range, loader algorithm, and a complete readback hash.
5. Distinguish deterministic from random failure.
   - Same address: prioritize layout, boundary, algorithm, and package.
   - Scattered/setup-sensitive address: prioritize power, ground, contact, cable, speed, reset, QSPI/SWD integrity, and temperature.
6. Run a controlled pass/fail board matrix with one changed variable at a time.
7. Prove runtime identity separately with firmware version/build ID and QSPI/config readback; do not use LED color alone.

## Exclusion Checks

- Do not merge a pre-connect DLL failure with a post-program verify failure.
- Do not route to CAN merely because the module is named `ALLCAN-LED`.
- Do not classify ALLCAN-LED as workstation WLED/HLED without explicit workstation evidence.
- Do not call verify failure complete programming failure when the application demonstrably runs.
- Do not call LED color change bit-exact programming success or proof of correct QSPI contents.
- Do not confirm board interference without controlled board/host/fixture comparison and electrical evidence.
- Do not isolate the PC from success on a different unit.
- Do not blame firmware/package content without hashes, versions, and pass/fail comparison.
- Do not claim closure without a fix and controlled post-fix retest.

## Confirmed Examples

- `component-test-pt-0078` contains two distinct branches. A P2575-A3/ALLCAN-LED attempt reports `Expected to be given a valid DLL` in a packaged PyInstaller tool. J02A20MN reports `Error while verifying programmed data`; the recovered screenshot repeats `Failed to verify @ address 0x90020000`, while the UI maps `config.bin` to external QSPI at `0x90000000`. A 31.74-second video shows the verify-error UI and later off/on plus multiple LED colors; operator audio says color changed after restart and the same result occurred twice. Source suspects board interference, but raw logs, readback, electrical evidence, and a fix are absent.

## Unresolved Examples

- `component-test-pt-0078`: the DLL root cause is not isolated; the QSPI verify mismatch bytes/range and loader configuration are unknown; board interference is unconfirmed; firmware identity, QSPI correctness, implemented fix, and post-fix retest remain open.

## Search Terms

- `ALLCAN-LED`, `ALLCAN-led`, `P2575-A3`, `J02A11MN`, `J02A20MN`
- `Failed to connect to JLink`, `Expected to be given a valid DLL`, `JLink_x64.dll`, `PyInstaller`
- `Error while verifying programmed data`, `Failed to verify @ address`, `0x90020000`, `0x90000000`, `0x20000`
- `STM32L431RC`, `M32L4xx_QSPI`, `bootloader.bin`, `zephyr.signed.bin`, `app.bin`, `config.bin`, `0x08000000`, `0x0800A000`
- `板子上有干扰`, `验证烧录内容失败`, `灯带颜色变化`, `断电重启`

## Specialist Routing

- Start with `embedded-software` for package/DLL loading, flash stages, memory map, image manifests, and version/readback proof.
- Add `hardware` for external-QSPI, SWD/reset/power/signal integrity, fixture/contact, temperature, and controlled board comparison.
- Add `vision-media` for tool-screen evidence, board/fixture state, power-cycle sequence, and LED behavior boundaries.
- Add `can-bus` only if post-flash runtime CAN evidence is part of the symptom.
