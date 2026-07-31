# M131 Multi-Scanner USB/COM Interface And Station Binding

source_set: `m131-pt-0139`
case_count: 1 M131 handheld/fixed scanner interface, source-identity, and station-binding case
status: runtime rules for OmniSort workstations where scanner input may decode successfully but cannot be mapped persistently to the correct feeder side

## Symptoms

- A handheld scanner is reported as USB rather than serial/COM, so RCS cannot bind it to the intended feeder/workstation side.
- Multiple fixed and handheld scanners share one RCS PC; scans can reach the UI but the physical source or left/right ownership is uncertain.
- A scan-mode change, reconnect, reboot, or connection-order change may alter which operation pane receives a handheld scan.
- FAT passed with substitute scanners even though the shipped exact variants/topology were not installed and exercised.

## Fault Tree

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

## Diagnostic Rules

- Trace the full chain: decode -> transport profile -> OS enumeration -> application adapter -> stable source identity -> station binding -> business action.
- `扫码成功` or a visible barcode proves decode and gross ingestion only. It does not prove which scanner produced the event or which station owns it.
- Identify the semantic owner of `暂无数据`; an empty monitoring field can coexist with accepted scan data elsewhere on the page.
- Preserve exact model, PN, suffix, serial, VID/PID, interface, driver, USB path, and COM number. Family name and label suffix are not capability proof.
- Never translate `USB` directly to `HID-only`, `no serial`, or `no virtual COM`; require OS descriptors plus the exact manual/configuration barcode or supplier confirmation.
- In a multi-scanner PC, use a different barcode per physical scanner and correlate physical trigger to OS device, RCS event, and station pane.
- Treat a one-time COM number as provisional. Verify persistence after replug, reboot, port/order permutation, and UI configuration changes.
- FAT must use shipped scanner variants and the deployed device count/topology. Substitute devices validate only their own interface path.
- Replacement/reselection is not closed until exact replacement identity, applied config, and repeated side-correct retest are recorded.

## Evidence Needed

- Current-source body/revision and complete source-visible asset inventory.
- Original scanner-label images and shipped BOM/serial/USB-port map.
- Windows Device Manager/PnP or equivalent output with VID/PID, class/interface, driver, serial/path, and COM assignment.
- Exact model manual/configuration barcode or supplier confirmation for supported transport profiles and drivers.
- RCS scanner adapter/config, effective build, station-binding table, and reload/restart behavior.
- Synchronized unique-barcode trace: physical scanner -> OS identity -> RCS input event -> operation side.
- Replug, reboot, reversed connection-order, UI-mode-change, and full four-device FAT/retest results.
- Exact replacement model/config and before/after closure evidence.

## Logs And Files To Inspect

- Windows PnP/USB/serial inventory, driver events, COM-port changes, and USB topology/path.
- RCS scanner input logs with physical identity, interface/port, barcode, station, and timestamps.
- Scanner setup exports or configuration barcodes; approved model/interface matrix and shipped BOM.
- M131 A01: 574,313-byte 720 x 1280 JPEG, SHA-256 `f0d4859cee9d3c9133944b9c54cbdc1f0a77e95fd9bb46e0aa9d5a11d940d8b2`; label reads `OH4503-1-1USB`, PN `OH4503-1-1USB`, serial `2550BA38830`.
- M131 A02: 87.8165-second 960 x 540 MP4, SHA-256 `d11233a59c839d307aae29bf686c2024a2704bac9f6497c66fab9d211dabab60`; full-duration 1 fps review plus dense `18-24`, `33-38`, `44-49`, `53-71`, and `71-87.816` second windows and complete local audio transcription.
- Search terms: `OH4503-1-1USB`, `Honeywell 3320G`, `LS2208`, `USB设备`, `HID`, `virtual COM`, `COM口`, `RCS扫码器绑定`, `扫码成功`, `操作台1`, `操作台2`, `供包台1`, `供包台2`, `信息传错`, `扫到另一边`, `一台一体机插4个扫码器`, `FAT自备扫码器`.

## Likely Causes

- The deployed device/driver profile did not expose the stable source identity required by the current RCS binding design.
- RCS consumed a transport that delivers barcode text but not a durable physical-device identity, or its station mapping changed with UI/device enumeration state.
- The actual one-PC/four-scanner topology was not captured in interface selection and acceptance criteria.
- Shipped-device validation was skipped because internal/FAT testing used substitutes.

These are branches, not a confirmed model defect. `m131-pt-0139` lacks incident-time OS enumeration, exact interface capability documentation, RCS config, and post-fix proof.

## Exclusion Checks

- Do not start with focus, illumination, or barcode quality when accepted scans and barcode values are visible.
- Do not call `暂无数据` a no-scan result until the field's data source is identified.
- Do not route as frontend result hiding when the barcode is visible and physical-source/station attribution is the disputed layer.
- Do not blame feeder/conveyor mechanics for scanner input attribution.
- Do not infer `HID-only` or `no COM support` from `OH4503-1-1USB`; require OS and supplier/manual evidence.
- Do not identify the handheld in the M131 video as the photographed OH4503 without a readable model/serial.
- Do not accept a visible COM port as stable station binding without reconnect/boot/order tests.
- Do not treat a planned replacement, checklist, or document as a verified fix.

## Confirmed Examples

- `m131-pt-0139`: source reports one RCS PC serving two feeders with two handheld and two fixed scanners. The local label identifies `OH4503-1-1USB`. Deep video review shows successful scans while narration/visible UI behavior distinguishes stable fixed-scanner assignment from uncertain handheld side attribution. This confirms the reusable scanner-source/station-binding failure pattern and invalidates the prior “暂无数据 means no scanner data” interpretation.

## Unresolved Examples

- `m131-pt-0139`: whether the incident OH4503 lacked virtual-COM capability, needed a driver/configuration profile, or was compatible but unsupported/misbound in RCS remains unresolved. No Device Manager capture, exact manual/supplier proof, RCS binding table, shipped topology record, replacement identity, or persistent retest is available.

## Specialist Routing

- Start with `scanner-integration` for transport profile, OS enumeration, source identity, and end-to-end station mapping.
- Add `workstation` for feeder-side ownership, UI scan mode, operator flow, and deployed topology.
- Add `embedded-software` for RCS adapter/config/build behavior and source-identity preservation.
- Add `vision-media` for exact label identity, physical port/device continuity, UI-side transitions, and audio/video boundaries.
- Add `scheduler-traffic` only after source-to-station mapping is proven and the wrong task/business object still receives the scan.
