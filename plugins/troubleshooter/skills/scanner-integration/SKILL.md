---
name: scanner-integration
description: Use when diagnosis involves barcode scanners, handheld or fixed readers, USB/HID/serial/virtual-COM profiles, OS device enumeration, scanner drivers, duplicate or missing scan input, or mapping multiple scanners to the correct workstation/feeder side.
---

# Scanner Integration Specialist

## Focus

- exact scanner model/interface identity
- barcode decode versus input transport
- OS PnP/USB/serial enumeration and drivers
- application scanner adapters
- physical-device identity and station binding
- multi-scanner reconnect/boot stability
- shipped-BOM and FAT coverage

## Checks

1. Trace decode -> transport profile -> OS enumeration -> application adapter -> source identity -> station binding -> business action.
2. Give every physical scanner a unique test barcode and align physical trigger, OS device/port, application event, barcode, and station timestamp.
3. Capture model, PN, suffix, serial, VID/PID, interface number/class, driver, USB path, and COM port. Do not translate `USB` into `HID-only` or `no COM` without descriptors and exact manual/vendor evidence.
4. Treat `扫码成功` as decode/gross-ingress proof only. It does not prove which scanner or station owns the event.
5. Identify the data source behind `暂无数据`; do not use an unrelated empty panel to override visible accepted scans.
6. For multiple scanners on one PC, repeat station mapping after unplug/replug, reboot, reversed connection order, port changes, simultaneous scans, and UI scan-mode changes.
7. Verify that the application preserves a durable device identity. Anonymous keyboard-wedge text cannot by itself distinguish left/right scanners.
8. FAT the shipped exact variants, drivers, full device count, USB topology, application build/config, and operator flow. Substitute scanners validate only the substitute path.
9. Close only with exact replacement/config identity and repeated side-correct scans across reconnect and reboot permutations.

## Guardrails

- A model-family reuse history is not interface-variant compatibility proof.
- A label suffix identifies a variant but does not prove its supported profiles.
- A visible COM port is not stable binding proof.
- Successful decode does not exclude wrong-source, wrong-side, duplicate-input, or application-adapter faults.
- Do not identify a scanner in video unless its label/serial or an uninterrupted physical trace is visible.

## Output

- layer-by-layer branch status
- physical scanner to OS/application/station mapping
- supported versus observed transport profile
- excluded decode, UI, feeder, and business-routing branches
- exact missing identity/config/reconnect/retest evidence
