---
name: can-bus
description: Use when diagnosis involves CAN, candump, pcap, CANopen, motor heartbeat, quick stop, TPDO/IO timing, boost-module voltage/current, or device state transitions.
---

# CAN Bus Specialist

## Focus

- CANopen/device state
- motor heartbeat loss
- quick stop and operation enabled transitions
- TPDO/IO timing and missed short pulses
- boost-module voltage/current
- candump/pcap timing around fault

## Checks

- Align CAN timestamps with NXP/system logs.
- Identify exact state transition sequence.
- Separate device-reported state from upper state-machine interpretation.
- For pcapng link type `227`, decode the 16-byte SocketCAN frame directly
  (CAN ID, DLC, payload, interface timestamp). `tcpdump` showing
  `UNSUPPORTED` is not evidence that the capture is unreadable.
- For CANopen command timeouts, independently prove SYNC continuity,
  heartbeat/NMT state, SDO request and matching response, PDO/status change,
  and application callback/completion. A matching SDO download response can
  coexist with an application timeout; a missing SDO download response can
  coexist with an operational heartbeat. CAN physical-layer ACK only proves
  that at least one receiver acknowledged a frame; it is not the target-node
  SDO response or application completion. Do not collapse these layers into
  generic bus loss.
- For SDO aborts, decode the exact original numeric field before assigning a
  meaning; OCR and rendered ANSI reset bytes can append false digits. Preserve
  request/response time separately from the physical event, and require the
  requested value, units/scaling, object limit, response, and readback before
  treating a profile write as accepted.
- Resolve CAN node IDs to physical device names from the same runtime boot log
  or configuration before attributing an EMCY/status transition to the failed
  mechanism.
- Keep raw EMCY codes raw unless the exact vendor alarm table is available;
  do not infer low-voltage, overvoltage, or another named cause from a numeric
  code or nearby event alone.
- For motor PDO evidence, decode and label each plotted signal by CANopen
  object, not by anonymous channel names. Prefer EDS/DBC or captured SDO PDO
  mapping; if unavailable, mark object labels as inferred from CiA402 layout
  and data behavior.
- For motor following-error, stall, overtorque, or current-abnormal cases,
  generate a three-panel evidence chart when raw CAN data exists:
  1. position following: demand versus actual position, with units/counts;
  2. speed response: demand versus actual velocity, with raw or scaled units;
  3. load evidence: torque/current demand versus actual, with raw or scaled
     units.
- Use one shared time axis aligned to the fault window, and mark command
  creation, target write/change, first warning, and fault timestamp.
- For quick stop, inspect whether IO changed, how long it lasted, and whether TPDO mode could miss it.
- For target-reached events, verify whether the motor moved after the event or repeated an old target.
- For low-voltage, correlate battery/boost-module evidence with shutdown or lift failure.

## Output

- exact frame/time evidence when available
- PDO object mapping and chart-format evidence when raw CAN motor data exists
- confirmed/excluded electrical or motor branches
- unknowns caused by missing CAN logs
- next CAN evidence needed
