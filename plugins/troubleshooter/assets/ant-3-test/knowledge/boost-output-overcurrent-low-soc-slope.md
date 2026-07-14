# Ant 3.0 Boost Output Overcurrent Under Slope Load And Low SOC

source_set: `ant-3-test-pt-0128`
case_count: 1 focused Ant 3.0 slope-load boost-protection case
status: runtime rules for event-aligned low-SOC boost output-overcurrent diagnosis

## Symptoms

- Ant 3.0 carries 30 kg on a 3 degree slope at up to 2 m/s and 0.5 m/s^2.
- The source reports five boost-board beeps and calls the event output
  overcurrent.
- Six of ten units complete 30 kg; four are limited to 27.5 kg.
- Failure probability increases as the battery discharges; source follow-up
  names SOC below 70% as the operational risk region.

## Confirmed Evidence Pattern

- Video audio contains five approximately 2.6 kHz tonal episodes at
  22.58-22.85, 23.07-23.33, 23.57-23.85, 24.07-24.33, and 24.68-24.79
  seconds. This confirms only the sequence; it does not identify the emitting
  component or the official code meaning.
- Short K17A27/K17A21 captures show repeated climbs. Motor torque approaches or
  exceeds 100% while node-123 boost telemetry shows roughly 10-20 A output
  current and simultaneous output/battery-voltage sag.
- K17A30 linked data records 112 climbs and output overcurrent at 4.77 V/62%.
  Raw data at 19:37:50 shows 29.648 V output, 15.800 A output current, 4.772 V
  source-labeled battery voltage, and 61.5% SOC; CAN sync loss and node boot-up
  sequences follow.
- K17A13 reaches 23.391 A at 20:40:09 without immediate restart. Its final
  20:42:55 load/transition includes 15.118 A followed by a 18.381 A sample
  whose recovered battery voltage and near-zero battery current show it is not
  steady-state power balance; CAN sync loss and node restart/pre-operational
  sequences follow.
- K17A30 likewise survives an earlier 19.879 A sample, while its final
  restart-adjacent load sample is 15.800 A. Instantaneous current magnitude is
  therefore not a decoded trip flag or threshold in this evidence.
- The source labels K17A30 normal, but its linked sheet and tail contain a
  protection/restart event. Static whole-file labels are therefore not clean
  controls; compare event windows and SOC instead.

## Proven Node-123 Mapping

This mapping exactly reproduces source plots in the reviewed captures. Confirm
the same producer/firmware before reusing it:

- `0x1FB[0:2]` little-endian unsigned /1000: output voltage V.
- `0x1FB[2:4]` little-endian signed /1000: output current A.
- `0x1FB[4:6]` little-endian unsigned /10: PCB temperature C.
- `0x2FB[0:2]` little-endian signed /10: source-labeled battery current A.
- `0x2FB[2:4]` little-endian unsigned /1000: source-labeled battery voltage V.
- `0x2FB[6:8]` little-endian unsigned /10: SOC percent.
- `0x2FB[4:6]` is unmapped and must remain unnamed.
- `0x481/0x482` first two signed words /10 track source motor-torque
  percentages; exact actual/target word semantics remain unconfirmed.

## Logs And Files To Inspect

- Case pack: `training/ant-3-test/case-packs/ant-3-test-pt-0128.md`.
- Short SocketCAN captures: `assets/ant-3-test-pt-0128/*.pcap` for K17A27 and
  K17A21 CAN1/CAN2 event alignment.
- Long candump logs: `assets/ant-3-test-pt-0128/*.log` for K17A30 and K17A13
  low-SOC tails and restart sequences.
- Original motor/boost plots: `assets/ant-3-test-pt-0128/*.png`.
- Original video and audio: `assets/ant-3-test-pt-0128/*.mp4`.
- Linked sheet snapshot: token `UHN5wsrroivwHIktd8OcAyJYn7d`, sheet
  `abde41`, range `A1:G22`.

## Fault Tree

1. Battery sag/internal resistance branch.
   - Compare terminal voltage under the same current pulse, SOC, battery age,
     temperature, and battery identity.
2. Boost limit/threshold/calibration branch.
   - Retrieve output-current threshold, blanking time, firmware, ADC/current
     calibration, and protection-state transition.
3. Downstream drive-demand branch.
   - Align motor torque with boost current and output-voltage sag. Reviewed
     cycles approach or exceed 100% motor torque.
4. Mechanical margin branch.
   - Check actual load, slope, tires/contact, rolling resistance, axle/bearing
     drag, and unit-to-unit assembly variance.
5. Restart/power-consequence branch.
   - CAN sync loss plus node boot-up proves a restart sequence after the load
     event. Without a protection-state log it does not prove boost protection,
     power loss, manual cycling, or which upstream branch initiated it.

## Likely Causes

- Battery terminal sag caused by SOC, battery internal resistance, age,
  temperature, or cell inconsistency.
- Boost output-current threshold, blanking time, firmware policy, or current
  calibration with insufficient margin for the slope transient.
- Downstream motor demand or mechanical rolling resistance increasing the load
  pulse beyond the intended acceptance envelope.
- A combined-margin failure rather than one defective part.

## Diagnostic Rules

- Preserve the exact test envelope; do not generalize to flat or no-load motion.
- Segment by climb event and SOC. Never compare complete logs solely by their
  normal/abnormal labels.
- Align motor torque, node-123 telemetry, CAN sync loss, and boot-up frames.
- Use `<70%` as a source-derived risk boundary for reproduction, not as a
  proven causal threshold. Instantaneous SOC may dip during a load pulse.
- A final sample with high output current and near-zero source-labeled battery
  current is a shutdown-edge transition, not steady-state power balance.
- Treat output current as one event feature, not a trip flag. The logs survive
  19.879 A and 23.391 A; require threshold, blanking, calibration, and
  protection-state evidence before naming overcurrent cause.
- Compare the same battery on pass/fail robots and the same boost board with a
  known-good battery/robot before replacing hardware.
- Preserve the audio/code gap: five tones are observed, but their source and
  output-overcurrent meaning remain source attribution until component-local
  evidence and the official code table are read.

## Exclusion Checks

- Do not route to ALLCAN-DM/camera diagnosis without camera or decode evidence.
- Do not declare measured 15-23.391 A samples to be above threshold without
  the specification; higher samples occurred without immediate restart.
- Do not infer a board defect from low SOC correlation alone.
- Do not call K17A30 a clean normal control after its documented 62% event.
- Do not treat pre-event heartbeat/state `05` as exclusion of transient
  overcurrent protection.
- Do not say the beeps came from the boost board based on audio alone.
- Do not say a protection action caused the restart based only on CAN sync loss
  and boot-up; those frames prove sequence, not initiating mechanism.
- Do not name `0x2FB[4:6]` or transfer this mapping across firmware without
  validation.

## Evidence Needed

- Official beep-code table, current threshold, blanking time, firmware, and
  protection-state log.
- Calibrated board-input and board-output voltage/current waveform at shutdown.
- Battery identity, age, internal resistance, cell consistency, temperature,
  and controlled battery/board/robot swap matrix.
- Mechanical resistance and exact load/slope verification.
- Corrective action and repeated post-fix acceptance test above and below 70%.

## Confirmed Examples

- No component-level root cause is confirmed. The reviewed evidence does
  confirm the event pattern: high motor demand and boost load transient at low
  SOC, followed by CAN restart sequences in the long sessions.

## Unresolved Examples

- `ant-3-test-pt-0128`: the source calls the five-beep event boost output
  overcurrent and records increased risk below 70% SOC, but battery, boost
  threshold/calibration, downstream demand, and mechanical margin remain
  unresolved without controlled swaps and calibrated waveforms.

## Search Terms

`ant-3-test-pt-0128`, `蚂蚁3.0`, `30KG`, `27.5KG`, `3°`, `升压板输出过流`,
`蜂鸣5声`, `SOC<70%`, `K17A27AN`, `K17A21AN`, `K17A30AN`, `K17A13AN`,
`0x1FB`, `0x2FB`, `0x481`, `0x482`, `output current`, `battery sag`,
`CAN boot-up`, `pre-operational`.

## Specialist Routing

- `boost-module`: primary for threshold, calibration, UVLO/overcurrent policy,
  battery sag, and controlled swaps.
- `can-bus`: decode and align 0x1FB/0x2FB, motor torque, sync loss, and boot-up.
- `embedded-software`: protection state, firmware, ADC, and restart policy.
- `robot-motion`: exact slope/load/acceleration and drive-demand comparison.
- `vision-media`: verify load/ramp context and audible indication.
