# M002 ALLCAN Node Reboot And SDO Timeout Knowledge

source_set: `m002-pt-0131`
case_count: 1 M002 single-depth Mantis CAN case
status: runtime routing rules for ALLCAN node heartbeat loss and SDO timeout

## Symptoms

- ALLCAN communication failure causes Mantis abnormal stop.
- NXP reports motor communication failure or SDO timeout.
- CAN evidence shows an ALLCAN node in pre-operational state or missing heartbeat.
- Example `m002-pt-0131`: `2026-05-12T02:56:23Z` 5号电机通讯失败，SDO超时; `2026-05-12T15:25:09Z` same issue recurred.

## Fault Tree

1. Align NXP SDO failure time with CAN node state.
   - `m002-pt-0131`: source says NXP SDO send failed at `2026-05-12T15:25:09Z`.
   - CAN log starts around `2026-05-12T15:25:07Z`; node 16 has no visible
     heartbeat before the SDO failure, and its first visible heartbeat at
     `15:25:32.083Z` is `0x710=7f` pre-operational.
   - Proof pack `training/m002/case-packs/m002-pt-0131.md` reviewed two local NXP logs and six local pcapng captures. `LmFs...log` shows the first window enters `FutureCheck`, then three `failed to sdo client upload (sdo_ret -9)` lines at `2026-05-12T02:56:21Z` to `02:56:23Z`, followed by `failed to verify gpio pin 0x2` and `FaultReaction -> Fault`. `Smr0...log` repeats the same pattern at `2026-05-12T15:25:10Z` to `15:25:11Z`.
   - Pcapng metadata identifies the failing interface as `can2`. In both fault windows, three `0x610 4000600100000000` upload requests for object `0x6000:01` receive no `0x590` response and are followed by three `0x610 8000600100000405` client aborts. The little-endian abort code is `0x05040000` (SDO protocol timed out), matching the three application `sdo_ret -9` failures.
   - `can2` heartbeat is `0x710=7f` (pre-operational). Before the second fault, `Obe...pcap` contains 2,388 successful request/response pairs and `Xy7...pcap` contains 942 successes followed by two timeouts; in `RgMs...pcap`, responses disappear during the fault and the first visible `0x710=7f` heartbeat is at `15:25:32.083Z`.
   - Therefore `0x710=7f` is not sufficient proof of SDO failure: 3,330 successful `can2` uploads occur while that same heartbeat state is present. Diagnose the event from the request/no-`0x590`/timeout-abort sequence, not heartbeat state alone.
   - The simultaneous `can1` comparison is healthy: `ENY...pcap` has six immediate `0x590 4f00600100000000` responses and 60 `0x710=05` operational heartbeats. `VFQ...pcap` likewise has 60 operational heartbeats. Preserve the interface split rather than treating the two captures as contradictory node state.
2. Treat missing heartbeat as a node-health signal, not only a bus-noise signal.
   - If a single node has no heartbeat while adjacent nodes continue, inspect that ALLCAN board, its 24V supply, connector, and reset history.
3. If PDO is invalid after reboot, expect SDO fallback or stale upper state.
   - Visible source conclusion for `m002-pt-0131`: node had likely rebooted earlier, PDO was invalid, and state could only be read through SDO.
   - This is a likely branch, not a fully confirmed root cause: local captures start near the event and do not include the exact reset trigger, board boot trace, or power/connector evidence.
   - Current source revision `132` reports no open circuit or poor contact in a static CAN2-loop check and terminal resistance of `59.2Ω`. Treat these as source claims, not closure: no meter capture, movement/vibration check, board-rail trace, or post-repair retest is attached.
4. Compare repeated events.
   - Multiple recurrence windows in the same day should be treated as board/power/wiring instability until proven otherwise.

## Evidence Needed

- NXP logs covering SDO timeout and node402/CANopen state.
- CAN pcap/candump covering at least 30 seconds before and after the first SDO timeout.
- Heartbeat sequence for node 16 and adjacent nodes, plus `0x610` request, `0x590` response, and SDO abort payloads for object `0x6000:01`.
- Reset/boot frame or board log immediately before the first missing SDO response.
- ALLCAN board power input and 24V rail measurement during initialization and movement.
- Connector photos and board mounting/wiring inspection under movement or vibration; record raw meter values rather than only a pass/fail statement.

## Logs And Files To Inspect

- `assets/m002-pt-0131/retry-source-LmFsbdjllodS9qxQrjqc5XLunQg.log`
- `assets/m002-pt-0131/retry-source-Smr0bvjINo7XSwxJ9nBcwyDbnm1.log`
- `assets/m002-pt-0131/retry-source-*.pcap`
- `training/m002/evidence-frames/m002-pt-0131/image-contact-sheet.png`
- `training/m002/case-packs/m002-pt-0131.md`

## Likely Causes

- ALLCAN-4 or related node reboot before the observed SDO failure.
- Node 16 heartbeat loss or pre-operational state after reset.
- PDO invalid after node reboot, forcing unreliable SDO reads.
- Board power, connector, mounting, or wiring instability.

## Exclusion Checks

- If all nodes lose heartbeat together, inspect shared bus/power before blaming node 16.
- If node 16 heartbeat is normal before and after the event, do not use the reboot/PDO branch.
- If SDO timeout appears before CAN capture starts, mark exact reboot timing as unknown.
- If `0x610` upload requests have no `0x590` response and end with abort `0x05040000`, classify the immediate mechanism as node-response timeout; do not infer the electrical or firmware trigger without reset evidence.
- Do not use `0x710=7f` alone as the timeout cause. This case has long pre-operational periods with 2,388 and 942 successful SDO uploads before response loss.
- Do not treat a normal static termination reading (`59.2Ω` here) or a static no-open-circuit check as proof against transient board-power, connector/harness, reset/watchdog, or firmware-state faults.
- Do not treat pre-operational state as root cause by itself; determine why the node rebooted or failed to enter operational.
- Do not merge pcap interfaces. This case resolves them through pcapng metadata: `can2` is pre-operational/failing, while `can1` remains operational and answers SDO requests. The source maps `can2` node 16 to ALLCAN-4; physical wiring should still be checked when hardware identity matters.
- Do not diagnose mechanical obstruction from `m002-pt-0131` alone; both reviewed windows show motor actual position close to demand before post-motion SDO/GPIO verification fails.

## Confirmed Examples

- `m002-pt-0131`: both fault windows show `FutureCheck -> three failed SDO uploads -> failed gpio pin 0x2 -> FaultReaction/Fault`. On `can2`, each `0x610` upload request lacks a `0x590` response and ends in abort `0x05040000`, while `0x710=7f` marks pre-operational state. The companion `can1` capture answers the same object successfully and remains `0x710=05` operational.
- `m002-pt-0131`: before the second fault, `can2` remains `0x710=7f` while 3,330 uploads succeed across two captures; pre-operational state is context, not a sufficient explanation for the later missing responses.

## Unresolved Examples

- `m002-pt-0131`: exact reboot trigger is unresolved because the capture starts near the event and does not show the full reset cause.
- `m002-pt-0131`: the trigger behind the `can2` node-response loss/pre-operational state remains unresolved; no board reset reason, boot trace, power measurement, connector result, or replacement retest is available.

## Specialist Routing

- `can-bus`: heartbeat, pre-operational state, SDO timeout, PDO validity.
- `embedded-software`: NXP CANopen stack and state-machine interpretation.
- `mantis-handling`: finger motor target/state mismatch and physical load check.
- `network-infra`: not primary unless evidence shows host-side communication loss beyond CAN.
