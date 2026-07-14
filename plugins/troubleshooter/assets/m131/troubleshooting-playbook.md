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

## M131 Handheld Scanner USB Device Cannot Be Bound As COM Port

Knowledge file: `docs/m131/knowledge/handheld-scanner-usb-no-com-binding.md`

### First Checks

1. Confirm the scanner model and interface variant.
   - In `m131-pt-0139`, the local label photo shows Honeywell `OH4503-1-1USB`, product name `Barcode Scanner`, input `5V DC`.
   - The source specifically names Honeywell `OH4503` and says it cannot be set to COM mode after arriving on site.
2. Separate scanner read quality from interface enumeration.
   - The issue is not that a barcode cannot be decoded.
   - The failure is that RCS receives no COM information because the scanner is not exposed as a serial COM device.
3. Check station-binding topology.
   - Mini Pro uses two feeders on one all-in-one PC.
   - Two handheld scanners and two fixed scanner heads are connected to the same PC.
   - RCS needs COM binding to identify whether scan input belongs to the left or right feeder station.
4. Check project requirement drift.
   - Project definition started as one feeder with one all-in-one PC and QR-code scanning requirement.
   - Later the actual setup became one PC running customer system and one PC running RCS frontend, with multiple scanners connected to one RCS PC.
   - Field/FAT testing did not install the matched scanner and fixed head; self-provided scanners masked the issue until after shipment.
5. Treat the durable fix as selection/provisioning plus acceptance-test coverage.
   - Source resolution: ship a reselected handheld scanner or ask the supplier/agent to provide one, complete on-site installation/test checklist, and output a scanner COM-port configuration document.

### Evidence

- Windows Device Manager or OS device-class screenshot showing whether the scanner enumerates as COM/serial or USB/HID.
- Scanner configuration barcode/manual page or supplier confirmation proving whether `OH4503-1-1USB` supports serial COM mode.
- RCS scanner input configuration showing how station side is bound to COM ports.
- FAT/site checklist showing whether the shipped scanner and fixed scanner head were installed and tested.
- Retest proof with the replacement scanner: OS COM port visible, RCS receives scan data, and left/right station binding is correct.

### Exclusions

- Do not route this as scanner focus or barcode quality if the symptom is missing COM device/station binding rather than failed decode.
- Do not route this as frontend scan-result mapping unless raw scanner data reaches RCS and the station mapping is still wrong.
- Do not route this as conveyor or feeder hardware failure; the feeder is blocked operationally because scan input cannot be associated with the station.
- Do not approve a replacement scanner from model family alone; verify the exact interface suffix and OS device class.
- Do not treat successful FAT with substitute scanners as proof for the shipped scanner model.

### Examples

- `m131-pt-0139`: M131 selected Honeywell `OH4503` handheld scanners for QR-code support. After shipment, the site found the handheld scanner could not be configured to COM mode; RCS therefore could not receive scanner COM information or bind it to the workstation/feeder station. The local label photo shows `OH4503-1-1USB`. Source resolution is to reselect/ship a compatible scanner, improve installation/test checklist, and output scanner COM-port configuration documentation.

- `m131-pt-0139`: local evidence lacks Windows Device Manager screenshot, scanner manual/config barcode page, supplier confirmation of `OH4503-1-1USB` interface modes, RCS scanner config, and post-replacement retest proof.
