# Recover Command ACK Success But Physical Recovery Fails

source_set: `m123-pt-0130`
case_count: 1 M123 Pro recover-command acknowledgement mismatch case
status: runtime routing rules for cases where central control sends `recover_cmd`, receives a robot success/ACK response, but the physical or business fault state is not actually cleared

## Symptoms

- M123 Pro reports an error around `2026-05-11 11:50:15`.
- Operator clicks resume/recover; the UI reports recovery success.
- Actual equipment state does not recover.
- Subsequent report/event page shows `系统检测到未知异常`.
- The underlying loading error remains `装货时没有检测到商品` / `LOAD_NO_ITEM_DETECTED`.
- Logs show central control sent `recover_cmd` to robot `M003R` and later received a success/ACK-style response, but the load failure was still present.

## Fault Tree

1. Preserve the original fault before recovery.
   - UI event page shows repeated `机器人装货失败` for `M003R` at `2026-05-11 11:50:15`.
   - The report page also shows `装货时没有检测到商品` before the higher-level unknown error.
2. Confirm the recover command lifecycle.
   - Source log screenshot shows `recover_cmd payload` with `seq:363939` and `errorCodes:["LOAD_NO_ITEM_DETECTED"]`.
   - Later lines show `reply_seq:363939`, `END_COMMAND_EVENT`, `ack`, and `success/result true`.
3. Do not equate command ACK with physical recovery.
   - The same screenshot still shows `handleZigbeeErrors`, `M003R shuttle errorReturn: LOAD_NO_ITEM_DETECTED`, and `M003R check load fail`.
   - The UI later escalates to `系统检测到未知异常`.
4. Reconstruct the business state after ACK.
   - Check whether the original item/load condition was cleared, whether the robot/load FSM left the fault state, and whether queue/task state changed coherently.
   - In the screenshot, `current queue task info` and wall/grid state changes remain visible after the recover ACK window.
5. Decide the next diagnostic branch.
   - If physical item/load evidence still exists, branch to load sensor, light-curtain, or lift-feed investigation.
   - If command ACK is accepted but central-control state remains stale, branch to scheduler/central-control error-state cleanup.
   - If robot-side recovery reports success while robot FSM remains in fault, inspect robot-side recover semantics and event mapping.

## Evidence Needed

- UI event screenshots before and after recover, including timestamps and robot ID.
- Full central-control/zigbee logs around the same `recover_cmd` sequence:
  - `recover_cmd payload`;
  - `seq` / `reply_seq`;
  - `END_COMMAND_EVENT`;
  - ACK timeout/clear lines;
  - `LOAD_NO_ITEM_DETECTED`;
  - `check load fail`;
  - queue/task state after recover.
- Robot-side recovery logs proving whether the robot cleared its load fault state.
- Physical image/video showing whether the package was present, missing, stuck, or already transferred.
- Code path for mapping robot recover ACK to UI recovery success and central-control error cleanup.

## Logs And Files To Inspect

- Case body:
  `cases/accepted/m123/0130-AQIMwrXkAiLIO7kJEbAc3gt1nFe-2026-05-11-M123-Pro-错误恢复失败.md`.
- UI screenshots:
  - `assets/m123-pt-0130/retry-image-001-NODIbKEckol9wixpVfwcbj3anZg.png`;
  - `assets/m123-pt-0130/retry-image-002-SlK4bBLfSogH9uxEEvocvPXCnSh.png`.
- Log screenshot:
  `assets/m123-pt-0130/retry-image-003-MXRPb8vi6ooiwTxMqZJcmekynDh.png`.
- Search terms: `M003R`, `recover_cmd`, `seq:363939`, `reply_seq:363939`,
  `END_COMMAND_EVENT`, `ACK_TIMEOUT_ERROR`, `LOAD_NO_ITEM_DETECTED`,
  `check load fail`, `系统检测到未知异常`, `机器人装货失败`, `恢复成功`.

## Diagnostic Rules

- Treat `recover_cmd` success as command transport/protocol evidence only; it is not proof that the load fault, queue state, or physical state recovered.
- If `LOAD_NO_ITEM_DETECTED` remains after a successful recover ACK, inspect both the robot load FSM and central-control error-state cleanup.
- Match recovery by robot ID and sequence number. Do not use a generic UI "恢复成功" popup as proof unless the same `seq` has cleared the original fault state.
- Preserve the previous failure branch. In this case, the recovery problem sits on top of `装货时没有检测到商品`; diagnose the original load/no-item branch if physical evidence still supports it.
- Escalate to scheduler/central-control when robot ACK succeeds but UI/event state transitions to `系统检测到未知异常`.

## Likely Causes

- Recover command ACK reports only command receipt or robot-side completion, while the physical load condition remains unresolved.
- Central-control treats recover ACK as success before verifying downstream business state.
- Error cleanup clears the command wait state but not the underlying `LOAD_NO_ITEM_DETECTED` / load-failure state.
- Robot-side recover semantics return success even when the physical no-item condition is still true.

## Exclusion Checks

- Do not classify as pure robot communication failure when `reply_seq` and success/ACK evidence exists.
- Do not classify as pure UI false popup without checking the recover command log and downstream event state.
- Do not replace load sensors solely from recovery failure; first determine whether the no-item condition was physical, pre-triggered, or a state-cleanup issue.
- Do not merge with `load_end_ack_gate_lift_not_feed` unless the package-still-on-lift and `load_cmd` feed-permission evidence exists.

## Confirmed Examples

- `m123-pt-0130`: UI recovery reported success after `2026-05-11 11:50:15`, but equipment did not recover and later reported `系统检测到未知异常`. UI screenshots show repeated `机器人装货失败` and `装货时没有检测到商品`. Log screenshot shows `recover_cmd seq:363939` for `LOAD_NO_ITEM_DETECTED`, followed by `reply_seq:363939`, `END_COMMAND_EVENT`, ACK/success result, while load-failure lines persisted.

## Unresolved Examples

- `m123-pt-0130`: raw full logs, robot-side recovery logs, physical package state, central-control code path, and final fix are not local. The durable lesson is not to treat recover ACK success as physical/business recovery proof.

## Specialist Routing

- Start with `scheduler-traffic` for central-control recovery state, queue/task state, and UI event lifecycle.
- Add `embedded-software` for robot recover command semantics and load FSM state cleanup.
- Add `vision-media` for UI/log screenshot interpretation and any physical package evidence.
