# M131 Handheld Scanner USB Device Cannot Be Bound As COM Port

source_set: `m131-pt-0139`
case_count: 1 M131 scanner interface selection / station binding case
status: runtime routing rules for OmniSort projects where a handheld scanner enumerates as USB/HID instead of a serial COM device, so RCS cannot bind scan input to the correct feeder/workstation side

## Symptoms

- M131 uses Honeywell `OH4503` handheld scanners for QR-code capable feeding/scanning.
- After shipment to site, the scanner cannot be configured as COM/serial mode.
- The computer sees the scanner as a USB device, not a serial port.
- RCS cannot receive COM scanner data and cannot bind the scanner to the correct workstation/feeder station.
- The site cannot use that handheld scanner to scan product barcodes for delivery.

## Fault Tree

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

## Diagnostic Rules

- For scanner cases where RCS cannot bind station side, first check whether the device appears as COM/serial, USB-HID keyboard wedge, or another USB class.
- Do not debug barcode format, focus, or frontend scan result until the OS exposes a stable COM port or the RCS input adapter explicitly supports the scanner's USB mode.
- Preserve exact model suffixes such as `OH4503-1-1USB`; suffixes can indicate interface variant and are more important than the marketing model family alone.
- In multi-feeder single-PC layouts, require a unique and stable scanner-to-station binding mechanism before FAT/site shipment.
- Add scanner and fixed-head installation to FAT/field checklist; testing with self-provided scanners is not evidence that shipped devices support the required interface mode.
- Require a scanner COM-port setup document or supplier confirmation for each approved scanner model/interface variant.

## Evidence Needed

- Windows Device Manager or OS device-class screenshot showing whether the scanner enumerates as COM/serial or USB/HID.
- Scanner configuration barcode/manual page or supplier confirmation proving whether `OH4503-1-1USB` supports serial COM mode.
- RCS scanner input configuration showing how station side is bound to COM ports.
- FAT/site checklist showing whether the shipped scanner and fixed scanner head were installed and tested.
- Retest proof with the replacement scanner: OS COM port visible, RCS receives scan data, and left/right station binding is correct.

## Logs And Files To Inspect

- Case body: `cases/accepted/m131/0139-APc5wgiYZi9b4rk0yCncfqixnuc-2026-05-15-M131新选购的扫码枪不能设置COM串口模式.md`.
- Local image: `assets/m131-pt-0139/retry-image-001-GmgXb2PXBo9eKmxFzErcDrj2nVO.jpg`.
  - 720 x 1280 JPEG.
  - Shows Honeywell label `Model/型号: OH4503-1-1USB`, `Product Name: Barcode Scanner`, `Input: 5V DC`, `MADE IN CHINA`, serial label `2550BA38830`.
- Local video: `assets/m131-pt-0139/retry-source-HiHfbTboHoZ7EfxSwQvcEA9Cnxb.mp4`.
  - 87.8165 seconds, 960 x 540 by macOS metadata.
  - QuickLook representative frame shows a handheld scanner connected near the feeder/workstation hardware and a frontend page with `暂无数据`, consistent with connected hardware but unavailable scanner data in the UI.
- Search terms: `m131-pt-0139`, `M131`, `霍尼韦尔OH4503`, `OH4503-1-1USB`, `Honeywell`, `LS2208`, `Honeywell 3320G`, `扫码枪不能设置COM串口模式`, `COM口`, `串口`, `USB设备`, `RCS接收不到扫码枪的COM信息`, `绑定不到对应的工作台站点`, `一台一体机插4个扫码器`, `扫码器COM口配置文档`.

## Likely Causes

- The selected handheld scanner variant exposes USB/HID mode rather than a serial COM interface required by the current RCS station-binding design.
- Requirement/topology changed from one feeder per all-in-one PC to multiple scanners on one all-in-one PC, increasing the need for explicit COM-to-station binding.
- FAT/field validation used different self-provided scanners, so the shipped model/interface variant was not verified before shipment.
- No scanner COM-port configuration document or model/interface approval checklist existed for this project setup.

## Exclusion Checks

- Do not route this as scanner focus or barcode quality if the symptom is missing COM device/station binding rather than failed decode.
- Do not route this as frontend scan-result mapping unless raw scanner data reaches RCS and the station mapping is still wrong.
- Do not route this as conveyor or feeder hardware failure; the feeder is blocked operationally because scan input cannot be associated with the station.
- Do not approve a replacement scanner from model family alone; verify the exact interface suffix and OS device class.
- Do not treat successful FAT with substitute scanners as proof for the shipped scanner model.

## Confirmed Examples

- `m131-pt-0139`: M131 selected Honeywell `OH4503` handheld scanners for QR-code support. After shipment, the site found the handheld scanner could not be configured to COM mode; RCS therefore could not receive scanner COM information or bind it to the workstation/feeder station. The local label photo shows `OH4503-1-1USB`. Source resolution is to reselect/ship a compatible scanner, improve installation/test checklist, and output scanner COM-port configuration documentation.

## Unresolved Examples

- `m131-pt-0139`: local evidence lacks Windows Device Manager screenshot, scanner manual/config barcode page, supplier confirmation of `OH4503-1-1USB` interface modes, RCS scanner config, and post-replacement retest proof.

## Specialist Routing

- Start with `embedded-software` for scanner input adapter, COM-port binding, and RCS scan-device configuration.
- Add `workstation` for station/feeder-side binding and on-site installation checklist.
- Add `vision-media` for scanner label, physical installation, and video/UI evidence.
- Add `scheduler-traffic` only after scanner input reaches RCS but station/task binding is still wrong.
