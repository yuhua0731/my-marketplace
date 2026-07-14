# Node402 CANopen Tx Overrun With SyncDrive Fault Reaction

## Symptoms

- Mantis 3.1.0 or similar Mantis unit stops while running a MOVE command.
- A motor status light flashes red; field notes may report a blink count such as `22`.
- Logs contain `node402`, `PowerFsm`, `operation enabled -> fault reaction active -> fault`, `canopen tx overrun`, `SyncDrive fault event received`, or `NODE402 OVERTORQUE`.
- The source may describe a physical side such as ladder lower-left, while node402 history names one or more logical motor axes.

## Fault Tree

- Confirmed branch: earliest terminal evidence is node402 fault history.
  - In `mantis-test-pt-0178`, node402 emits `e.type 11` with `e.error_code 33041`.
  - The local code maps `0x8111` to `canopen tx overrun`.
  - The same fault burst records `FOOT_MOTOR_BOTTOM_RIGHT#canopen tx overrun` and `LIFT_MOTOR_LEFT#canopen tx overrun`.
- Confirmed branch: the drive state machine entered fault reaction.
  - `PowerFsm` transitions `operation enabled -> fault reaction active -> fault`.
  - Main HSM transitions `Move -> FaultReaction -> Fault`.
- Supported branch: SyncDrive already had timing/data-latency stress before the terminal event.
  - Repeated `Sensor 0/1/2/3 data delay too high` warnings appear in the move window.
- Supported branch: `SyncDrive fault event received` and `NODE402 OVERTORQUE` are companion or downstream signals unless they precede the node402 fault history.
  - In `mantis-test-pt-0178`, SyncDrive fault events and overtorque warnings follow the CANopen tx overrun history.
- Blocked branch: physical root cause requires CAN and wiring evidence.
  - Plausible causes include CAN bus load/timing overrun, node402 transmit queue saturation, physical-layer instability, node power transition, or drive-side communication overload.

## Evidence Needed

- Full log around the first node402 `e.type 11` line, including at least 5 seconds before and 10 seconds after the fault.
- CAN bus pcap/candump or driver counters showing bus load, arbitration loss, retransmission, bus-off, heartbeat, or TPDO timing.
- Exact motor/node mapping for the unit, including whether observed physical side matches `FOOT_MOTOR_BOTTOM_RIGHT`, `LIFT_MOTOR_LEFT`, or another logical axis.
- Drive manual or vendor fault table for the observed red-light blink count.
- Power/node event timeline for node power transitions around the fault.
- Retest after reducing command rate/load, checking CAN physical layer, or replacing suspected harness/drive.

## Logs And Files To Inspect

- `cases/needs-assets/mantis-test/0178-WQ66w8T79iFjJ5k1e9Tc2clxncc-2026-06-18-G楼螳螂3.1.0运行异常停止.md`: source body.
- `assets/mantis-test-pt-0178/retry-source-D8MnbTnSOokZCXxKVPicoh1Vndx.log`: 23917-line local log; primary window around lines `20680-20980`.
- `/Users/huayu/zephyr/new-pick-s/Mantis/common/inc/common_faults.hpp`: fault-code decoding for `0x8111` and `3001`.
- Search terms: `node402`, `e.type 11`, `error_code 33041`, `0x8111`, `canopen tx overrun`, `PowerFsm`, `fault reaction active`, `SyncDrive fault event received`, `0x00003001`, `NODE402 OVERTORQUE`, `Sensor data delay too high`.

## Likely Causes

- CANopen transmit queue overrun during synchronized Mantis motion.
- CAN bus timing pressure, bus load, arbitration delay, TPDO/heartbeat timing, or node-side communication backlog.
- Physical-layer instability on a shared CAN segment that appears as transmit overrun under motion.
- SyncDrive sensor-data latency or command timing pressure increasing the chance of a drive communication fault.
- Side-specific motor/drive issue only after node mapping and CAN evidence confirm a single-axis fault.

## Exclusion Checks

- Do not classify as Mantis CAN2 fork-arm belt harness intermittent CANL fault without resistance/continuity evidence tied to fork-arm movement.
- Do not classify as climb motor brake holding-margin fault without power-off or emergency-stop descent evidence.
- Do not classify as climbing gear-rack wear/noise without mechanical noise, wear photos, or gear/rack evidence.
- Do not treat `NODE402 OVERTORQUE` as primary if it starts after CANopen tx overrun and `PowerFsm` fault reaction.
- Do not translate a red blink count into a root cause unless the exact drive manual and node mapping are available.
- Do not replace the observed physical-side motor until log node names and wiring mapping agree.

## Confirmed Examples

- `mantis-test-pt-0178`: G-floor Mantis 3.1.0 stopped while running. Field note says the ladder lower-left motor status light flashed red 22 times and logs showed node402 errors. Local log shows a MOVE to `coordX 10235`, `coordZ 125`; repeated SyncDrive sensor-delay warnings; node402 `e.type 11` with `e.error_code 33041`; fault histories `FOOT_MOTOR_BOTTOM_RIGHT#canopen tx overrun` and `LIFT_MOTOR_LEFT#canopen tx overrun`; `PowerFsm` entered fault reaction and HSM entered `Fault`; subsequent SyncDrive fault events use `0x00003001`, and repeated `NODE402 OVERTORQUE` follows the fault reaction.

## Unresolved Examples

- `mantis-test-pt-0178`: original image and red-blink video are unavailable locally; CAN pcap/candump, physical node mapping, drive blink manual, and post-recovery retest are missing. The source-side observation says lower-left, while local node402 histories name bottom-right foot motor and left lift motor, so side-specific replacement is not proven.

## Specialist Routing

- `can-bus`: CANopen tx overrun, bus load/timing, TPDO/heartbeat, bus physical layer, node mapping.
- `embedded-software`: node402/HSM state transition, command scheduling, SyncDrive sensor-delay and fault reaction ordering.
- `mantis-handling`: Mantis axis mapping, motor/drive location, harness routing, drive replacement access.
- `vision-media`: red-light blink count, physical side confirmation, screenshot/video evidence.
