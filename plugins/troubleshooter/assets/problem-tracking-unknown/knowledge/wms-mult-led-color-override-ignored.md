# WMS mult-led Color Override Ignored

source_set: `problem-tracking-unknown-pt-0026`
case_count: 1 WMS/WCS batch light-strip color override case
status: runtime routing rules for `/wms/common/mult-led` requests that return success while the physical wall light-strip color stays on the default/green path instead of the requested color

## Symptoms

- WMS sends `POST /wms/common/mult-led`.
- Request body includes target wall/cell data and `color`.
- HTTP/API response succeeds.
- Physical wall light-strip color remains green or otherwise does not follow the requested color.
- Source context says M123 installed an M131 version.

## Fault Tree

1. Confirm request success is not command correctness.
   - Video frame shows a successful response for `/wms/common/mult-led`.
   - HTTP 200 only proves request handling, not the final light command color.
2. Confirm physical symptom.
   - Video frames show multiple wall light strips lit green after the request; only a small segment appears red/non-green.
   - This is wrong-color behavior, not total light-strip outage.
3. Inspect version/config context.
   - Source says M123 installed M131 version.
   - Check whether the version changes WMS color constants, wall layout, actuator mode, or full-box override behavior.
4. Inspect actuator color resolution code.
   - Screenshot shows the relevant branch under `businessInstance.isActuator && !throwFail`.
   - It sets `twinkle = isTwinkleByWms`.
   - The visible color path includes `isColorByWms || colorInfo.DOWN`.
   - Full-box override can set color to `colorInfo.FULL`.
5. Confirm generated device command.
   - Compare request `color`, resolved runtime `color` / `_color_`, and actual payload sent to WLED/HLED controller.

## Diagnostic Rules

- For `/wms/common/mult-led` color-not-effective symptoms, inspect WMS/WCS color resolution before replacing light strips or chasing CAN/network.
- Preserve request body fields `systemId`, `wallId`, `index`, `color`, and `isTwinkle`, plus response body and observed light color.
- Capture runtime values for `isColorByWms`, `color`, `_color_`, `colorInfo.DOWN`, `colorInfo.FULL`, `isFull`, and `isCoverFullBoxColorWhenActuatorMode`.
- Verify whether `isColorByWms || colorInfo.DOWN` collapses an explicit WMS color into a boolean/default value or lets `colorInfo.DOWN` win.
- Treat project-version mismatch as a configuration branch: compare M123/M131 color constants and actuator/full-box feature flags.

## Evidence Needed

- WMS/WCS logs around request parsing and light command generation.
- Runtime variable dump or debug logs for the color resolution block.
- Device-side WLED/HLED command payload and acknowledgement.
- Full source diff and test case for `/wms/common/mult-led` color override.
- Post-fix video showing requested color changes all intended wall cells.

## Logs And Files To Inspect

- Case body: `cases/accepted/problem-tracking-unknown/0026-XdAYwsDnHibDO7kmDXkcELddnuf-2026-04-14-灯带批量控制接口-wms-common-mult-led-其-color-不生效.md`.
- Local image: `assets/problem-tracking-unknown-pt-0026/001-image-12578a05140d.png`.
  - 2012 x 380 PNG.
  - Shows code diff around `businessInstance.isActuator`, `isTwinkleByWms`, `isColorByWms || colorInfo.DOWN`, `_color_`, `colorInfo.FULL`, and `isCoverFullBoxColorWhenActuatorMode`.
- Local video: `assets/problem-tracking-unknown-pt-0026/002-source-QLcJboa9BoryHQxnPCpchcjrnth.qt`.
  - QuickTime/H.264/AAC, 19.267 seconds, 960 x 540, 3,076,681 bytes.
  - Representative frames show the `/wms/common/mult-led` request with `color: 1`, success response, and wall light strips remaining mostly green.
- Search terms: `problem-tracking-unknown-pt-0026`, `M123`, `M131`, `灯带批量控制接口`, `/wms/common/mult-led`, `mult-led`, `color不生效`, `isColorByWms`, `colorInfo.DOWN`, `colorInfo.FULL`, `_color_`, `isFull`, `isCoverFullBoxColorWhenActuatorMode`, `businessInstance.isActuator`, `throwFail`.

## Likely Causes

- WMS-requested `color` is overwritten by default/down color logic in actuator mode.
- Full-box override or version-specific configuration applies after WMS color parsing.
- M123 running an M131 version exposes a mismatch in color constants or feature-flag defaults.

## Exclusion Checks

- Do not diagnose robot `ALLCAN-LED` firmware/state mapping unless the evidence is robot body lights and robot runtime states.
- Do not diagnose workstation WLED reboot/power loss when the lights stay illuminated and only color selection is wrong.
- Do not diagnose network/API transport when `/wms/common/mult-led` returns success; continue into command payload/color mapping.
- Do not close on UI/API success without comparing requested color, generated command color, and physical light output.

## Confirmed Examples

- `problem-tracking-unknown-pt-0026`: M123 installed M131 version. `/wms/common/mult-led` `color` does not take effect; after changing to another color, wall grid lights remain green. Source analysis says code bug, action/resolution says modify code, and the screenshot points to actuator color assignment around `isColorByWms || colorInfo.DOWN`.

## Unresolved Examples

- `problem-tracking-unknown-pt-0026`: no raw logs, runtime variable dump, device command payload, full source diff, or post-fix retest is local.

## Specialist Routing

- Start with `workstation` for WLED/HLED wall light behavior and visible color verification.
- Add `embedded-software` for color mapping/code-path review.
- Add `scheduler-traffic` only for WMS/WCS API integration and wall/cell targeting.
- Add `vision-media` for video/frame inspection of actual light color.
