# Leisai Lift Homing Controlword Parse Loss

## Symptoms

- OmniSort lift homing continues downward into the physical limit, reverses after the high-torque phase, then intermittently stops before origin capture.
- Host CAN traces contain a complete reset/enable/homing/start sequence, while the drive does not consistently complete homing.
- The fault may follow a Leisai drive/motor unit across projects even when the destination project's known-good unit does not reproduce.

## Fault Tree

1. Separate command generation from command application.
   - Verify the host emits the complete controlword sequence and that CANopen SDO/PDO traffic is present.
   - Successful SDO write responses prove wire-level acceptance into the object dictionary, not that the drive's internal state machine consumed every transition.
2. Decode drive state only with an explicit mapping.
   - Preserve CAN IDs, bytes, timestamps, and source labels.
   - If the source identifies a standard CiA402 statusword, inspect `operation enabled`, `fault`, `target reached`, `homing attained`, and `homing error`; keep the decode provisional until EDS/DBC/PDO mapping confirms it.
3. Use a cross-swap matrix to localize the fault.
   - Record project, drive/motor serial, firmware checksum/build, retained parameter set, cables, and mechanical load for every swap.
   - If the symptom follows the moved unit to a known-good project, prioritize drive firmware, retained parameters, and unit hardware over host scheduling or project wiring.
4. Compare firmware and parameters independently.
   - A displayed version difference is a clue, not enough to separate firmware from parameter drift.
   - Compare full parameter exports, homing method, speeds, acceleration, torque threshold, retry limit, origin/limit polarity, firmware build, and checksum.
5. Correlate the physical sequence with state transitions.
   - Capture downward travel, hard-stop contact, torque threshold crossing, reverse, origin input transition, retry counter, statusword, and final stop.
   - Repeated torque snapshots without the transition window do not establish what triggered reverse or stall.
6. Verify closure.
   - After firmware correction or unit replacement, run repeated cold- and warm-start homing with synchronized CAN, embedded log, sensor, position, speed, and torque evidence.
   - Require no physical-limit impact, no mid-travel stall, homing-attained state, stable origin, and no hidden alarm.

## Evidence Needed

- Raw candump/pcap with EDS/DBC/PDO map and bus error counters.
- Exact host controlword writes, SDO responses, drive statusword, and homing bits in one synchronized timeline.
- Drive/motor serials, exact swapped-component inventory, firmware checksum/build, and complete parameter exports.
- Origin/limit inputs, position demand/actual, speed, current/torque, retry state, and physical video.
- Vendor defect report or firmware diff plus repeated post-fix homing results.

## Logs And Files To Inspect

- Search terms: `controlword`, `statusword`, `homing`, `home`, `origin`, `torque`, `exception_torque`, `max_homing_retry_count`, `general_functions.c`, `can0`, `40F`, `60F`, `58F`, `18F`, `28F`, `48F`, `0x6040`, `0x6060`, `0x6098`, `0x6099`, `0x609A`, `0x0737`, `0x001F`, `iSV2-CAN8075`, `Leisai`, `雷赛`, `控制字`, `解析丢失`, `回原点`, `物理限位`.
- Preserve visible bytes exactly. Do not infer PDO object names or engineering units without the mapping.

## Likely Causes

- Leisai drive firmware/state-machine controlword parse loss is high confidence when the host trace shows the complete sequence, vendor analysis identifies parse loss, and the symptom follows the suspect unit to a known-good project.
- Retained parameter mismatch or drive hardware remains a live alternative until the swapped components and full parameter/firmware identities are controlled.
- Mechanical binding or origin/limit input failure can mimic the physical symptom but is weakened when the fault follows the drive/motor unit across projects.

## Exclusion Checks

- Do not classify successful SDO acknowledgements as successful command application or successful homing.
- Do not blame the host for a missing command when the exact command and write response are visible in the relevant cycle.
- Do not classify all `回原点失败` cases as this fault; require the hard-stop/reverse/stall pattern plus command, version, vendor, or swap evidence.
- Do not interpret `Err000 / 没有报警` as a healthy homing state machine.
- Do not decode `0x18F/0x28F/0x48F` into engineering signals without EDS/DBC/PDO mapping.
- Do not conclude firmware alone from a swap test unless retained parameters and swapped hardware are controlled.
- Do not claim closure without exact fixed build identity and repeated post-fix homing evidence.

## Confirmed Examples

- `m129-pt-0055`: M129 No.1 lift intermittently hit the physical limit, reversed, and stopped mid-travel.
  - The source reports about one reproduction in ten M129 homing attempts.
  - The visible host sequence sends `0B -> 00 -> 80 -> 00 -> 06 -> 07 -> 0F -> 1F`; SDO writes receive successful responses.
  - The source labels `28F` bytes `37 07` as statusword `0x0737`; provisional CiA402 interpretation has no fault and no homing-attained bit.
  - Motion Studio shows `iSV2-CAN8075` firmware `1.06`; M123 is source-reported as `1.04` and did not reproduce in 50 attempts.
  - Installing the M129 unit on M123 reportedly reproduced the same issue, strongly localizing the problem to the moved unit/firmware/parameters.
  - Leisai personnel reported controlword parsing loss; the source proposes a vendor firmware fix or an M123-equivalent software version.

## Unresolved Examples

- `m129-pt-0055`: no raw capture, PDO map, full parameter comparison, exact swapped-component inventory, vendor defect artifact, fixed firmware build, or post-fix retest is available.
- `m129-pt-0055`: two visible cycles write homing method `0x17` and `0x1B`; the reason and expected behavior are undocumented.

## Specialist Routing

- `can-bus`: CANopen command/response timing, PDO mapping, statusword and homing-bit timeline.
- `embedded-software`: drive state-machine consumption, retry behavior, firmware/build and parameter comparison.
- `vision-media`: physical-limit impact, reverse, origin crossing, and mid-travel stop.
- `scheduler-traffic`: only when the homing request itself is absent, duplicated, or interrupted upstream.
