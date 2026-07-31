# M111 WRS Lift No Action After Rapid Second Scan

source_set: `m111-pt-0039`
case_count: 1 focused M111 WRS exception-fallback and lift no-action case
status: runtime rules for locating the first missing gate between scan, service command, module acknowledgement, and physical action

## Symptoms

- A parcel is rerouted to another-layer exception slot because the configured layer has no robot.
- A second parcel is scanned almost immediately; the lift receives it but appears not to act.
- A system-unresponsive popup appears after roughly one minute.
- The module table may show normal voltage, not restarting/not locked, and a completed-throw state despite the no-action report.

## Fault Tree

1. Keep the two parcel transactions separate.
   - Correlate the first unscanned/fallback parcel and the rapid second scan by barcode, container, parcel, task, destination, exception-slot, robot, and lift-command IDs.
   - A two-second interval makes busy/queueing contract, ownership release, and cross-transaction race plausible, not confirmed.
2. Locate the first missing gate.
   - Gate 1: did WRS/RCS emit the second D002 action after destination and resource selection?
   - Gate 2: did D002 acknowledge and enter the expected controller state?
   - Gate 3: did motor/IO/sensor and the physical parcel execute the acknowledged action?
   - If Gate 1 is absent, stay in task/reservation/exception-slot logic. If Gate 2 is absent, inspect controller/RF/CAN. If Gate 3 is absent, inspect interlock, motor, IO, sensor, and parcel seating.
3. Audit fallback resource state.
   - Verify target exception-slot occupancy/capacity, eligible robot set, reservations, and release of the previous parcel's ownership.
   - Determine whether a second scan is allowed, queued, rejected, or raced while the first fallback/throw remains active.
4. Interpret UI state narrowly.
   - `完成抛送货品`, a green status icon, normal-looking voltage, and not-restarting/not-locked prove only the displayed row at an unknown refresh time.
   - Without timestamp and transaction identity, the row cannot prove module health, module failure, the no-action moment, or stale backend state.
5. Localize the one-minute timeout.
   - Preserve popup text and request ID, then map the deadline and retry to frontend, WRS, RCS, gateway, module command, or another service.
   - One minute is not automatically a module or CAN timeout.

## Evidence Needed

- WRS/RCS/SAS/frontend/gateway timeline from first scan through popup, with stable parcel/task/request IDs.
- Both parcel barcodes/containers, destinations, exception slots, robot candidates/reservations, and ownership transitions.
- D002 command send, ack, state transition, retry, timeout, controller, motor, IO, and sensor records.
- RF/CAN heartbeat, command/response, state and error evidence only after command issuance is proved.
- Screenshot or exact log text of the timeout popup and its request/service identity.
- Timestamped physical video or sensor trace showing lift receipt, parcel seating, motor action, release, and final disposition.
- Documented back-to-back scan/busy contract, implemented fix, and repeated controlled two-parcel retest.

## Logs And Files To Inspect

- WRS scan and parcel-creation logs for both transactions.
- RCS destination, exception fallback, robot/slot reservation, ownership, command issuance, and release logs.
- D002 controller command/ack/state and motor/IO/sensor logs.
- RF/CAN trace filtered by D002 command and acknowledgement timestamps when Gate 1 exists.
- Frontend/API request trace for the reported one-minute popup.
- Module-status screenshot fields: D002, RF `020416169969`, layer 2, 56.1V, `完成抛送货品`, restart `否`, lock `否`; require screenshot time and transaction ID before correlation.
- Search terms: `M111`, `WRS`, `不扫描商品条码`, `未读异常口`, `第三层没有机器人`, `第二层异常口`, `连续扫码`, `提升模组接包后无动作`, `系统未响应`, `D002`, `020416169969`, `完成抛送货品`, `command`, `ack`, `reservation`, `parcel ownership`, `module busy`, `timeout`.

## Likely Causes

- WRS/RCS does not issue the second action because previous parcel ownership, module-busy state, exception-slot state, or robot/slot reservation remains unresolved.
- The second action is issued but D002 does not acknowledge because of controller or RF/CAN transport failure.
- D002 acknowledges but motor/IO/sensor/interlock or physical parcel state prevents action.
- UI/backend/physical state diverges or the screenshot reflects another transaction/refresh.
- The one-minute popup belongs to an upstream request deadline rather than the module itself.

These are candidate branches. No branch is confirmed without the cross-service IDs, command gates, timeout identity, and physical evidence.

## Exclusion Checks

- Do not diagnose CAN from `system_area: CAN`, an RF address, or module name alone.
- Do not call the module healthy because voltage, restart, lock, or green status looks normal.
- Do not call the module faulty because the row says `完成抛送货品`.
- Do not claim stale ownership, reservation, or busy state without correlated WRS/RCS evidence.
- Do not blame operator timing before the documented busy/queueing contract is known.
- Do not treat the popup as visually confirmed when only source prose reports it.
- Do not claim jam, sensor failure, or mis-seated parcel without physical/controller evidence.
- Do not claim closure without an implemented fix and repeated two-parcel retest.

## Confirmed Examples

- `m111-pt-0039`: source reports an unscanned parcel at 15:13:47 rerouted from a layer-3 unread exception slot to layer 2 because layer 3 had no robot; at 15:13:49 another parcel was scanned/delivered, the lift received it but did not act, and a popup appeared about one minute later. A separate untimestamped screenshot shows D002 on layer 2 at 56.1V with `完成抛送货品`, restart `否`, and lock `否`; it cannot be assigned to either parcel.

## Unresolved Examples

- `m111-pt-0039`: command issuance, acknowledgement, physical action, timeout owner, parcel/task identities, resource state, recovery, root cause, fix, and controlled retest are all missing.

## Specialist Routing

- Start with `scheduler-traffic` for the two-parcel transaction, exception fallback, ownership, reservation, resource selection, command issuance, and timeout request.
- Add `vision-media` for timestamped UI and physical parcel/lift state.
- Add `embedded-software` when D002 controller command/state evidence exists.
- Add `can-bus` only after a command was issued and RF/CAN acknowledgement, heartbeat, state, or error evidence is relevant.
