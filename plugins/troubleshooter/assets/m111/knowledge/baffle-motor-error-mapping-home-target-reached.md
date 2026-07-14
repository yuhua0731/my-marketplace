# Baffle Motor Error Mapping And Offset Homing Target-Reached Judgment

## Symptoms

- M111 Mini baffle motor alarm tests show UI popups with `异常: 未知错误` for robot `D002`.
- Background UI/log screenshots around the unknown error show `END_CMD_TIMEOUT_ERROR`, `END_COMMAND_EVENT`, and `D002 urgent stop fail retry`.
- After error mapping is fixed, the popup can show a specific alarm such as `恢复时电机初始化异常`.
- Source analysis says baffle homing is configured with an `offset`, so completion must judge `target reached`, not only origin-trigger state.

## Fault Tree

- Alarm-presentation branch: new motor-node errors exist but are not mapped.
  - Confirmed by source analysis: `机器人电机节点错误信息没有上报，原因是新增的错误没有映射`.
  - Confirmed by screenshots: pre-fix UI shows `未知错误`, later UI shows `恢复时电机初始化异常`.
  - Diagnosis: treat `未知错误` as a mapping coverage problem until the underlying motor/control code is recovered from logs.
- Motor/control evidence branch: the underlying event may still be a real motor-node or command failure.
  - Screenshots show `END_CMD_TIMEOUT_ERROR` and urgent-stop retries for `D002`.
  - Local NXP log repeatedly reports `CO_SDOclientUpload error: -11, index 6064 sub_index 0 node_id 1 abort code: 84148224`.
  - `0x6064` is position actual value; repeated timeout points to CANopen/motor-node state or transport failure, not merely UI display.
- Homing-completion branch: origin trigger is not enough when an offset is configured.
  - Source analysis says `挡板回原点设置offset，所以需要判断target reached，不能判断原点触发`.
  - If code closes homing on origin sensor alone, the baffle may still be short of the offset target and later recovery/init checks can alarm incorrectly.

## Diagnostic Rules

- Do not diagnose `未知错误` as a final root cause. First verify whether the event code exists but is missing from the alarm mapping table.
- Pair every UI popup with the closest backend/frontend log line and NXP log window. Use robot ID, occurrence time, and command sequence.
- If pre-fix screenshots show `未知错误` and post-fix screenshots show a specific alarm, classify the reusable lesson as error-mapping coverage plus the underlying motor-state branch.
- For M111 baffle homing with offset, require target-position reached after offset before declaring homing complete.
- If logs contain repeated `CO_SDOclientUpload error` on `index 6064 node_id 1`, inspect CANopen node state, object dictionary, heartbeat/SYNC, and motor drive fault state, but keep it separate from the UI mapping defect unless source/code evidence connects them.

## Evidence Needed

- Error-code enum/list and UI/API mapping table before and after the fix.
- Backend or frontend log showing the exact event code that became `未知错误`.
- NXP log window around the popup time, including motor-node state and command sequence.
- Homing code/config showing the baffle offset and the target-reached condition.
- CAN capture or object dictionary if repeated `0x6064` SDO timeout remains after mapping and homing-judgment fixes.
- Retest evidence for baffle homing, upward abnormality, and downward abnormality with readable alarm popups.

## Logs And Files To Inspect

- Case body: `cases/accepted/m111/0101-ElDgwPmQpiR76Tk2KgicnGS9nag-2026-04-28-M111-Mini拖链挡板机器人-挡板电机告警码测试.md`.
- Screenshots:
  - `assets/m111-pt-0101/001-image-a37a44509c2e.jpg`: `未知错误`, D002, `END_CMD_TIMEOUT_ERROR`, urgent-stop retries.
  - `assets/m111-pt-0101/002-image-be793b82216d.jpg`: end-command timeout and urgent-stop retries around `2026-04-28T15:29:19`.
  - `assets/m111-pt-0101/003-image-31ed95e2146a.jpg`: second `未知错误` popup.
  - `assets/m111-pt-0101/004-image-aa39efaf3b38.jpg`: mapped popup `恢复时电机初始化异常`.
- NXP log: `assets/m111-pt-0101/005-source-WTyObbyeNoRxnHxNcBOcw1tHnRd.log`; search `CO_SDOclientUpload error`, `index 6064`, `node_id 1`, `abort code: 84148224`, `BELT_HOME_SENSOR`, `MOVE START`, `Fault`, `IntoEmergency`, `Ack`, `operation enabled -> fault`, and `target reached`.
- Video: `assets/m111-pt-0101/006-source-IwEob3FWHoRoETxhP3ocRg9enyg.mp4`; representative thumbnail confirms the baffle/conveyor test environment only.

## Likely Causes

- Newly added motor-node error codes were not included in the alarm mapping table, so the UI displayed `未知错误`.
- Baffle homing completion logic used origin-trigger state where an offset target required target-reached judgment.
- CANopen motor-node state or transport instability can be the underlying event source when `0x6064` reads repeatedly timeout.
- Recovery/initialization alarm reporting can be misleading if mapping and homing completion are both wrong.

## Exclusion Checks

- Exclude pure hardware replacement as the main lesson if the symptom changes from `未知错误` to readable alarm after mapping update.
- Exclude origin-sensor-only homing success when the source or config says an offset is applied.
- Exclude generic CAN sync-loss boot failure unless the case has boot/orange-light evidence like `CAN同步帧丢失`; this case is an alarm-code and homing-judgment test.
- Exclude frontend-only display bug if backend/NXP logs show real motor command timeout, urgent stop retry, or node fault evidence.

## Confirmed Examples

- `m111-pt-0101`: M111 Mini baffle motor alarm-code test. Source states new robot motor-node errors were not mapped, producing UI `未知错误`; source also states baffle homing with offset must check `target reached`. Screenshots show `未知错误` before mapping and `恢复时电机初始化异常` after mapping; log evidence contains repeated `CO_SDOclientUpload error` for `index 6064 node_id 1` plus fault/emergency transitions.

## Unresolved Examples

- `m111-pt-0101`: exact source-code diff, mapping table, raw CAN capture, and complete frame-by-frame video evidence are not local, so the durable rule should remain mapping/homing-judgment focused rather than claiming a final motor hardware root cause.

## Specialist Routing

- Start with `embedded-software` for error enum/mapping, homing state machine, target-reached logic, and recovery/init alarm generation.
- Add `can-bus` when logs show `CO_SDOclientUpload error`, `index 6064`, `node_id 1`, heartbeat/SYNC, or drive state faults.
- Add `robot-motion` for baffle homing, offset target, and move completion semantics.
- Use `vision-media` only to confirm physical baffle/conveyor state and test environment from screenshots/video.
