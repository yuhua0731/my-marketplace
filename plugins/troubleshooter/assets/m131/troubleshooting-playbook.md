# M131 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## M131 Multi-Scanner USB/COM Interface And Station Binding

Knowledge file: `docs/m131/knowledge/handheld-scanner-usb-no-com-binding.md`

### First Checks

1. Establish source and physical device identity.
   - Record exact model, PN, suffix, serial, shipped BOM, cable/interface, USB port, and source revision.
   - `m131-pt-0139` A01 reads `OH4503-1-1USB`, PN `OH4503-1-1USB`, serial `2550BA38830`; that proves photographed variant identity, not supported USB profiles.
2. Separate barcode decode from source attribution.
   - Give each physical scanner a unique test barcode.
   - Record physical trigger, accepted-scan event, barcode value, and UI pane in one timeline.
   - In the M131 video, both operation panes show barcode values and `扫码成功`; a separate `暂无数据` field does not mean no scan data arrived.
3. Identify transport profile and OS enumeration.
   - Capture VID/PID, interface number, PnP identity, USB class, driver, COM port, serial string, and physical USB path.
   - Distinguish keyboard wedge/HID, CDC or vendor virtual COM, native serial, and vendor-specific USB. `USB` alone names none of these.
4. Verify the RCS input adapter.
   - Confirm that RCS supports the enumerated transport and retains the source-device identity instead of consuming an anonymous keyboard stream.
   - Preserve the effective scanner adapter/config, build, load time, and reload/restart requirement.
5. Verify stable station binding.
   - For one PC with multiple scanners, map physical device -> OS identity/port -> RCS input -> feeder side.
   - Repeat after unplug/replug, reboot, reversed connection order, and UI scan-mode changes.
   - M131 video narration distinguishes configured fixed scanners from a handheld whose data may be sent to the wrong side; the clip does not expose the OS binding table.
6. Audit topology and acceptance coverage.
   - Test the shipped exact variants, drivers, full scanner count, USB topology, RCS build/config, and left/right business flow.
   - A family previously used elsewhere or FAT with self-provided scanners does not validate the shipped path.
7. Close with persistent end-to-end proof.
   - Record exact replacement/config change and supported-interface evidence.
   - Alternate unique scans from every physical scanner and prove side-correct behavior across reconnect, reboot, and connection-order permutations.

### Evidence

- Current-source body/revision and complete source-visible asset inventory.
- Original scanner-label images and shipped BOM/serial/USB-port map.
- Windows Device Manager/PnP or equivalent output with VID/PID, class/interface, driver, serial/path, and COM assignment.
- Exact model manual/configuration barcode or supplier confirmation for supported transport profiles and drivers.
- RCS scanner adapter/config, effective build, station-binding table, and reload/restart behavior.
- Synchronized unique-barcode trace: physical scanner -> OS identity -> RCS input event -> operation side.
- Replug, reboot, reversed connection-order, UI-mode-change, and full four-device FAT/retest results.
- Exact replacement model/config and before/after closure evidence.

### Exclusions

- Do not start with focus, illumination, or barcode quality when accepted scans and barcode values are visible.
- Do not call `暂无数据` a no-scan result until the field's data source is identified.
- Do not route as frontend result hiding when the barcode is visible and physical-source/station attribution is the disputed layer.
- Do not blame feeder/conveyor mechanics for scanner input attribution.
- Do not infer `HID-only` or `no COM support` from `OH4503-1-1USB`; require OS and supplier/manual evidence.
- Do not identify the handheld in the M131 video as the photographed OH4503 without a readable model/serial.
- Do not accept a visible COM port as stable station binding without reconnect/boot/order tests.
- Do not treat a planned replacement, checklist, or document as a verified fix.

### Examples

- `m131-pt-0139`: source reports one RCS PC serving two feeders with two handheld and two fixed scanners. The local label identifies `OH4503-1-1USB`. Deep video review shows successful scans while narration/visible UI behavior distinguishes stable fixed-scanner assignment from uncertain handheld side attribution. This confirms the reusable scanner-source/station-binding failure pattern and invalidates the prior “暂无数据 means no scanner data” interpretation.

- `m131-pt-0139`: whether the incident OH4503 lacked virtual-COM capability, needed a driver/configuration profile, or was compatible but unsupported/misbound in RCS remains unresolved. No Device Manager capture, exact manual/supplier proof, RCS binding table, shipped topology record, replacement identity, or persistent retest is available.
