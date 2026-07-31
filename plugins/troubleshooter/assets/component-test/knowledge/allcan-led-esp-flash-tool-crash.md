# ALLCAN-LED ESP Flash Tool Native Crash

source_set: `component-test-pt-0011`
case_count: 1 focused ALLCAN-LED ESP8266/WLED flash-wrapper crash
status: runtime rules for separating native wrapper failure from serial flashing and target behavior

## Symptoms

- An ALLCAN-LED ESP/WLED GUI flash tool exits during connect or chip detection.
- The PyInstaller/Windows process may return signed `-1073740940`, unsigned `3221226356`, or hex `0xC0000374`.
- A direct esptool command may still write the image, verify its hash, and reset the ESP.

## Fault Tree

1. Preserve the process boundary before interpreting the last esptool line.
   - Windows NTSTATUS `0xC0000374` is `STATUS_HEAP_CORRUPTION`, so the wrapper or a loaded native component has failed; it is not a normal esptool connection result.
   - The last visible child-tool line identifies the trigger window, not the corrupting module or root cause.
2. Separate wrapper integrity from ESP serial communication.
   - If a same-context direct esptool run reaches write, hash verification, and reset, deprioritize a blanket dead-port, dead-image, dead-device, or cable failure.
   - Preserve exact unit/session equivalence; a successful run on another board or boot state is not a complete exclusion.
3. Control GUI/CLI differences one variable at a time.
   - Compare esptool version, baud, host, board, port, image hash, address, reset mode, process architecture, working directory, and packaged versus unpackaged execution.
   - Version or baud differences are test variables, not causes until an A/B result reproduces and removes the crash.
4. Localize native heap corruption.
   - Capture Windows Application/WER evidence and a full LocalDumps or ProcDump dump.
   - Inspect the dump with WinDbg `!analyze -v`, faulting module/thread/stack and heap state; reproduce with Application Verifier/PageHeap when appropriate.
   - Do not name PyInstaller, a serial driver, GUI framework, CRT, `JLink_x64.dll`, or another DLL without module/stack evidence.
5. Close all stages independently.
   - Make the wrapper retain the exact child command/environment, stdout/stderr, child exit and failure UI.
   - After the native crash is fixed, require repeat GUI write/verify/reset plus firmware identity and target behavior.

## Evidence Needed

- Exact signed/unsigned/hex process status and the last completed flash stage.
- Windows Application Error/WER event, full crash dump, WinDbg analysis, faulting module, stack, exception context, and heap-instrumentation result.
- GUI source/build ID, executable and DLL hashes, package manifest, Python/PyInstaller/pyserial/esptool versions, process architecture, Windows build, and antivirus record.
- Exact GUI-spawned command, environment, current directory, reset/control-line behavior, stdout/stderr, and child/parent process model.
- Same-board one-variable matrix: packaged GUI versus unpackaged source, esptool versions, and GUI/CLI baud values.
- Firmware hash/version, board identity, boot state, adapter/cable/power evidence, and post-reset behavior.
- Implemented repair and repeated controlled post-fix test.

## Logs And Files To Inspect

- PyInstaller bootloader and child-process debug output.
- Windows Application Error and Windows Error Reporting events for the flash executable.
- LocalDumps/ProcDump full dump and WinDbg `!analyze -v` output.
- Application Verifier/PageHeap logs when the crash is reproducible.
- GUI command-construction and subprocess stdout/stderr capture.
- Direct esptool connect/write/hash/reset transcript with version, baud, image hash, port, target MAC, and reset mode.
- Microsoft NTSTATUS reference: `https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-erref/596a1078-e883-4972-9bbc-49e60bebca55`.
- Search terms: `ALLCAN-LED`, `Wled-esp8266`, `flash_tool.exe`, `esptool.py`, `Unsupported detection protocol`, `-1073740940`, `0xC0000374`, `STATUS_HEAP_CORRUPTION`, `Hash of data verified`, `Hard resetting via RTS pin`.

## Likely Causes

- Native heap corruption in the GUI process or a loaded extension/DLL, reached during the serial detection/error path.
- Packaged-versus-unpackaged runtime incompatibility or subprocess/output handling defect.
- Esptool, baud, reset/boot timing, serial driver, architecture, or environment difference that exposes a wrapper bug.
- Session-specific ESP boot mode, adapter, cable, power, or serial state remains secondary until same-board direct CLI comparison is controlled.

These are branches, not confirmed causes, until dump evidence and controlled A/B tests identify the trigger and responsible code/module.

## Exclusion Checks

- Do not classify `0xC0000374` as an ordinary esptool connection failure; it is native heap-corruption status.
- Do not blame firmware, COM port, cable, or every ESP target when a controlled direct write/hash/reset succeeds.
- Do not call a different baud or esptool version the root cause without a one-variable A/B test.
- Do not blame `JLink_x64.dll` or another visible file without a faulting-module stack.
- Do not classify the serial flash path as CAN failure because the product name contains ALLCAN.
- Do not claim the GUI is fixed because CLI flashing works.
- Do not claim firmware success without identity/build and post-reset functional checks.

## Confirmed Examples

- `component-test-pt-0011`: the GUI uses `Wled-esp8266`, `COM13`, `921600`, `wled.bin`, and esptool.py v4.8.1; it exits during a chip-detection retry. The PyInstaller parent records `-1073740940` / `0xC0000374`. Visible direct esptool v5.1.0 runs at 460800 write 871,744 bytes, verify the hash, and reset, so process integrity and serial flashing must be diagnosed separately.

## Unresolved Examples

- `component-test-pt-0011`: no dump, faulting module/stack, package/version hashes, exact GUI command, controlled same-board matrix, firmware identity, implemented fix, or post-fix GUI retest exists. Root cause and closure remain unknown.

## Specialist Routing

- Start with `embedded-software` for process exit mapping, flash-stage boundaries, package/runtime comparison, subprocess observability, crash dumps, and controlled esptool A/B tests.
- Add `vision-media` when screen recordings are needed to preserve exact GUI settings, console transitions, command lines, and event timing.
- Add `hardware` only when a controlled same-board direct esptool run also fails or post-flash target behavior is abnormal.
- Do not add `can-bus` without runtime CAN evidence.
