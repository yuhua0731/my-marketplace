# Boost Module Protection With CANopen Pre-op And Stale Battery

source_set: `test-floor-traffic-pt-0109`
status: runtime rules for Ant boost telemetry divergence, node/channel-specific CANopen state, and unverified power-off causes

## Symptoms

- Ant abnormal power-off is reported while RMS/Kafka still shows `ONLINE`,
  `IDLE`, `errors:[]`, and a normal-looking battery value such as `58`.
- Raw boost telemetry shows much lower SOC, voltage sag, or load-current spikes.
- NXP CAN2 can remain `7f` Pre-operational while the boost producer continues
  sending `0x1FB/0x2FB` frames, leaving the NXP/RMS battery value unchanged.
- Auxiliary health scripts may also be stale if they repeatedly parse one old
  capture file instead of the current bus stream.

## Fault Tree

1. **Establish telemetry freshness before diagnosing power.**
   - Compare raw producer frames, NXP-consumed battery, Wormhole/helper output,
     and RMS/Kafka with timestamps and source-file identity.
   - `pt-0109`: raw CAN2 SOC falls `18.9 -> 0%`; NXP/RMS stays `58`; Wormhole
     stays `19.0%` while citing one older `04:27:09.pcap`.
2. **Separate CAN interfaces and producer/consumer roles.**
   - Full CAN1 decode: node `0x50` heartbeat `05` in all `13,770` samples.
   - Full CAN2 decode: node `0x50` heartbeat `7f` in all `2,696` samples.
   - CAN2 boost `0x1FB/0x2FB` frames continue at about 5 Hz. A transmitting
     producer does not prove the Pre-operational NXP consumer processes PDOs.
3. **Treat the overflow transition as a claim until the edge is captured.**
   - Embedded code analysis maps `CO_CAN_ERRTX_OVERFLOW` ->
     `CO_EM_CAN_TX_OVERFLOW` -> `0x8110`, error register `0x10`, and with
     `NMT_CONTROL=0x2011`, `05 -> 7f`.
   - The reviewed PCAPs contain no EMCY `0x8110`, NMT command, boot-up, error
     frame, or state transition. CAN2 begins and ends in `7f`.
4. **Keep the physical power/protection branch open.**
   - Very low SOC plus output-voltage sag and high battery current support a
     depleted-energy, battery/BMS, or boost-protection risk.
   - Source says voltage below `3.2V` triggered protection, but available
     logs/PCAPs stop before the reported shutdown and contain no protection
     state or reset reason.
5. **Treat network/media clues as side branches.**
   - 4G power cycling and `ttyS2` overrun are not CANopen overflow evidence.
   - A brief red robot state light without identity or blackout is not
     electrical shutdown proof.

## Proven CAN2 Boost Mapping

This mapping reproduces the reviewed `ANT BATTERY (id:123)` chart. Confirm the
same producer/firmware before reusing it elsewhere:

- `0x1FB[0:2]` little-endian unsigned /1000: output voltage V.
- `0x1FB[2:4]` little-endian signed /1000: output current A.
- `0x1FB[4:6]` little-endian unsigned /10: PCB temperature C.
- `0x2FB[0:2]` little-endian signed /10: source-labeled battery current A.
- `0x2FB[2:4]` little-endian unsigned /1000: source-labeled battery voltage V.
- `0x2FB[6:8]` little-endian unsigned /10: SOC percent.
- `0x2FB[4:6]` remains unnamed.

## Diagnostic Rules

- Raw producer frames outrank cached UI/helper values for freshness, but only
  after validating producer mapping and timestamp coverage.
- Keep interface names with every heartbeat. The same node ID on CAN1 and
  CAN2 represents independent state machines.
- `7f` heartbeat plus continuing producer PDO traffic points to a consumer
  state/processing gap, not bus silence.
- Decode pcapng SocketCAN linktype `227`; never infer EMCY from raw byte-pattern
  counts because the same bytes can occur inside unrelated frames.
- Code analysis proves a possible state-machine path, not that the event
  occurred. Require EMCY ID/payload and heartbeat transition evidence.
- If a sub-`3.2V` sample lasts one 200 ms period, adjacent voltage returns
  immediately, and output stays stable, keep transient/invalid-sample and real
  undervoltage branches separate.
- If evidence ends before power-off, do not infer shutdown order, restart
  initiator, or protection source.

## Evidence Needed

- Pre-event CAN2 capture containing the asserted EMCY and `05 -> 7f` edge.
- CAN2/NXP/Wormhole logs through and after the reported shutdown.
- Raw BMS/pack voltage and current, calibrated terminal waveform, boost
  protection state/threshold, and charging-pile electrical state.
- Exact NXP and CANopen source/firmware revision matching the code analysis.
- Video or physical evidence identifying the target robot and charging state.
- Repair/change record, repeat reproduction, and long recurrence-free test.

## Likely Causes

- High confidence for the telemetry discrepancy: NXP CAN2 remains
  Pre-operational and does not refresh the battery value consumed by RMS.
- High confidence that Wormhole's fixed `19.0%` is stale because it repeatedly
  cites one old PCAP while raw CAN2 SOC changes.
- Plausible but unproved: a prior CAN TX overflow caused the CAN2 state change.
- Open: depleted battery, BMS action, boost protection, charging contact, or
  another power-path event caused the final shutdown.

## Exclusion Checks

- Do not claim `0x8110` from byte search when no decoded EMCY frame exists.
- Do not use CAN1 `05` to clear CAN2 `7f`.
- Do not call raw `0x1FB/0x2FB` presence proof that the NXP consumer updated.
- Do not call a constant Wormhole value current when every line references one
  old source file.
- Do not call RMS online/battery state proof of physical power health.
- Do not attribute the shutdown to boost protection, BMS, battery, charging
  pile, scheduler, collision, or 4G without event-aligned evidence.
- Do not declare fixed without a recorded change and post-change acceptance.

## Confirmed Examples

- `test-floor-traffic-pt-0109`, Ant 3.0 `K17A31AN`:
  - source-reported power-off at local `13:17:33`;
  - RMS at `13:17:19`: K1731 online, idle, no errors, battery `58`;
  - NXP: 552 battery reports all `58`, ending `13:16:11` local;
  - Wormhole: 93 reports all `19.0%`, each from old `04:27:09.pcap`;
  - raw CAN2: SOC `18.9 -> 0%`, node `0x50` always `7f`, boost frames continue;
  - raw CAN1: node `0x50` always `05`;
  - both captures: no `0x8110`, NMT edge, boot-up, or CAN error frame;
  - source protection and overflow causes remain unverified because event data
    and post-fix evidence are missing.

## Unresolved Examples

- `test-floor-traffic-pt-0109`: the initiating `0x8110`/state edge, final
  shutdown sequence, protection state, electrical cause, repair, and
  acceptance remain unresolved.

## Logs And Files To Inspect

- Case pack: `training/test-floor-traffic/case-packs/test-floor-traffic-pt-0109.md`.
- Inspect raw `can1` and `can2` independently; decode linktype `227` frames
  rather than searching byte strings.
- Compare NXP and Wormhole log source timestamps/file identities with raw bus
  telemetry and RMS/Kafka event time.
- Search: `K17A31AN`, `K1731`, `batteryCharge:58`, `Battery:19.0%`, `0x1FB`,
  `0x2FB`, `0x750`, `7f`, `0x8110`, `CO_EMC_CAN_OVERRUN`,
  `CO_CAN_ERRTX_OVERFLOW`, `NMT_CONTROL`, `Pre-operational`, `PDO`,
  `升压模块保护`, `异常断电`, `充电桩`.

## Specialist Routing

- `boost-module`: power path, producer mapping, protection thresholds, battery/BMS/boost separation.
- `can-bus`: interface-aware heartbeat/EMCY/NMT/PDO decode.
- `embedded-software`: NXP CANopen state, consumer freshness, uptime/reset evidence.
- `network-infra`: RMS/Kafka/Wormhole freshness and 4G side branches.
- `vision-media`: target identity, charging contact, state-light, blackout, collision, or operator action.
