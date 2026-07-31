# Conveyor External Error Replay Force Unload

## Symptoms

- Mini / MiniSort feeder or conveyor keeps force-unloading after reboot or system reset.
- The operator did not click the force-unload popup before resetting the system; after reboot the popup disappears.
- After one delivery error, pressing pause can leave the feeder stopped while the robot belt keeps running.
- The system may report `向机器人发送暂停命令响应超时`.

## Fault Tree

- Observed branch: feeder/conveyor disconnect and recover context.
  - The only image directly shows `2026-06-03T11:45:51.262000+0800..11:45:55.280000+0800`, including `K16A28MN` force-unload/status and dispatch lines, `M143-SITE-1-CONVEYOR: disconnect`, `recover`, `set errorCode by server: CONVEYOR_RECONNECTED`, and a yellow door-bulb change.
  - It does not show external error `0x06`, the 13:15 reset, boot replay, popup action, non-ending force unload, pause timeout, or a fix result.
- Source-claimed branch: central reset clears an error state retained by the feeder.
  - Source says staff reset at `13:15` without handling the force-unload popup.
  - Source analysis says central control cleared the disconnect-associated `外部错误0x06`, then feeder replayed it after startup into a consumer that no longer had a matching record.
- Source-claimed branch: unmatched recovery cannot close the force-unload lifecycle.
  - Source analysis says error recovery started force unload but could not end it because the live matching disconnect record was absent.
  - Confirm with event identity, boot/session epochs, producer/consumer state, acknowledgements, and force-unload end-condition logs.
- Protocol-design branch: stale/duplicate/live event classification across independent resets.
  - Give every external error a source equipment identity, generation/event ID, boot/session epoch, active/cleared state, and acknowledgement lifecycle.
  - Duplicate delivery must be idempotent; consumer reset must not silently discard a live fault; previous-boot suppression must not hide a still-active fault.
- Candidate-fix branch: the source lists three options but proves none as deployed.
  - Default-code substitution can create an unexplained popup.
  - Automatic five-second force unload can wrongly discard startup parcels or blur abnormal-chute behavior.
  - Embedded suppression of a previous-boot event is safer only if a current live fault is still detected, reported, and recoverable.

## Evidence Needed

- Raw central-control log around `11:45`; the screenshot is right-cropped and does not expose complete payloads.
- Central reset/boot log around `13:15`, including error-state cleanup and boot/session identity.
- Feeder embedded persistence/replay log for `外部错误0x06`.
- End-to-end event identity: equipment, generation/event ID, boot/session epoch, acknowledgement, active/cleared state, and complete payload.
- UI operation record for popup bypass and the later recovery command.
- Complete force-unload start/progress/end-condition and pause request/response logs.
- Code/config/deployment version identifying the selected candidate solution.
- Controlled regression for central-only reset, feeder-only reboot, simultaneous reboot, live reconnect, first-five-second parcel, abnormal chute, duplicate delivery, and delayed acknowledgement.

## Logs And Files To Inspect

- Central-control error registry, popup/recovery, force-unload state machine, dispatch, and pause-command logs.
- Feeder external-error persistence, publish/retry, acknowledgement, boot/session, disconnect/reconnect, and active-fault logs.
- Image `AuSfbQAdhoJPNyxAXKKc0V8PnNd`: full 808x316 original, SHA-256 `9fa9c6c3737c0d5093ae084ac195ff0884fb67376a5f7ba771c5cbf8809c58c5`.
- Search terms: `外部错误0x06`, `供包机断连`, `CONVEYOR_RECONNECTED`, `M143-SITE-1-CONVEYOR`, `forceUnloadActionBase`, `finish unload force`, `DISPATCHING_SHUTTLE_TO_SITE_HAS_ERRORS_FAIL`, `向机器人发送暂停命令响应超时`, `状态会清除`, `重启后不再推送回来`, `开机后5秒自动强排`, `stale external error`, `error generation`, `boot epoch`, `idempotent recovery`.

## Likely Causes

- Source-claimed producer/consumer split brain: feeder retained an external error while central reset removed the matching state.
- Stale or duplicate external-error delivery into a new consumer epoch without generation identity or idempotent handling.
- Force-unload recovery tied to an unscoped code lookup instead of the current event generation and explicit clear acknowledgement.
- A live feeder/command fault remains possible until synchronized reset, replay, force-unload, and pause logs are available.

## Exclusion Checks

- Do not route to generic M111 conveyor-recovery race only from `Mini`, `供包机`, `恢复`, and `强排`; this is a MiniSort Test stale external-error replay case.
- Do not call the cross-reboot replay/root-cause chain observed; it is source analysis without reset/boot logs.
- Do not equate `CONVEYOR_RECONNECTED` with `外部错误0x06`; the image shows only the former.
- Do not treat the vanished popup as recovery; it can indicate consumer-state cleanup.
- Do not diagnose feeder motor or belt hardware before aligning the current event generation, recovery state, and command/ACK logs.
- Do not choose central-control auto force-unload as a final fix without checking abnormal-mouth force-unload behavior, because source warns parcels delivered within 5 seconds after startup can be force-unloaded incorrectly.
- Do not choose a default-error-code popup fix as final if product behavior requires no unexplained popup after normal reboot.
- Do not suppress all previous-boot errors; prove a genuinely active fault remains visible and recoverable.
- Do not call any candidate deployed or durable without version and regression evidence.

## Confirmed Examples

- `minisort-test-pt-0070`: source reports force unload after a reset boundary and analyzes it as central cleanup plus feeder replay of old `0x06`. The image independently confirms only a short `M143-SITE-1-CONVEYOR` disconnect/recover/`CONVEYOR_RECONNECTED` and dispatch context around `11:45:51..11:45:55`.

## Unresolved Examples

- `minisort-test-pt-0070`: exact replay, error ownership, event generation, force-unload end failure, pause-timeout linkage, selected fix, deployment, and regression remain unproven.

## Specialist Routing

- Start with `scheduler-traffic` for central-control error state, force-unload lifecycle, popup/recovery behavior, and dispatch failure propagation.
- Add `embedded-software` for feeder-side external-error retention/replay across startup.
- Add `network-infra` only for the feeder disconnect/reconnect transport evidence.
- Add `vision-media` only to inspect screenshots; this case is not primarily visual.
