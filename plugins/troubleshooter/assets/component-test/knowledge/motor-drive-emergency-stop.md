# Component Test Motor Drive Emergency Stop Knowledge

source_set: `component-test-pt-0077`, `component-test-pt-0079`
case_count: 2 focused 1000W climb/vertical motor emergency-stop cases
status: runtime rules for braking, holding, CANopen disable, and loaded safety
runtime_area: `omniflow.component_test.motor_drive_emergency_stop`
runtime_knowledge: `component-test/knowledge/motor-drive-emergency-stop.md`

## Symptoms

- Mantis/Spider vertical mechanism descends under load and continues falling or overspeeding after physical E-stop.
- Drive may report overvoltage during regenerative descent, fail to hold immediately, or show application-level controlword timeout.
- `component-test-pt-0077`: Flowser/Xinliu 1000W motor, 30KG descent, overvoltage and about 4cm slide.
- `component-test-pt-0079`: WECON 1000W, E-stop near 2201rpm, source-reported rise to 4153rpm and lower-limit impact.

## Fault Tree

1. Preserve physical safety evidence first.
   - Record load, direction, speed, acceleration, trigger point, fall distance, lower-limit clearance, and brake/holding state.
   - An E-stop input or quick-stop state is not proof that a loaded vertical axis stopped safely.
2. Separate drive brake-command parameter behavior from CAN/application behavior.
   - For WECON 34.57, capture `605A:00`, `Pn00A`, `Pn00B`, and `PnA87.13` from the tested drive.
   - In `component-test-pt-0079`, baseline `Pn00A=2000`, `Pn00B=120`, `PnA87.13=enabled`; chat says `605A:00=0` and recommends mode `2` plus `Pn00B=10ms`.
   - `Pn00B=10` alone still had delayed empty-load stopping and a visible minimum near `-4247rpm`.
   - `Pn00A=3000`, `Pn00B=10` had the best visible empty-load result: E-stop near `-2447rpm`, minimum near `-2580rpm`, source-reported immediate stop.
   - Returning to `Pn00A=2000` with later firmware again showed delayed stop and minimum near `-4091rpm`. This makes `Pn00A` a high-value controlled variable, not a loaded safety conclusion or a confirmed direct root cause.
   - Preserve the exact WECON UI labels: `Pn00A` is `旋转时，电磁制动器抱闸解除时速度设定`; `Pn00B` is `伺服ON时制动器指令松开延迟时间`. They are electromagnetic-brake release parameters, not braking-resistor power/resistance.
3. Decode CAN before accepting an application timeout string.
   - The four pt-0079 pcapng files are SocketCAN link type `227`, not unusable payloads.
   - During all four event windows, SYNC continues at about 10ms and nodes 1-6 retain heartbeat state `0x05`; complete bus loss is excluded.
   - The same NXP boot log maps nodes 1-4 to `FOOT_MOTOR_BOTTOM/TOP/LEFT/RIGHT` and nodes 5/6 to `ARM_MOTOR_RIGHT/LEFT`.
   - Shutdown SDO `0x6040=0x0006` is sent sequentially to FOOT nodes 1-4. Nodes 1-3 return matching SDO download responses within 0.34ms; FOOT_RIGHT node 4 returns no matching SDO download response in the next second in any capture, although its heartbeat remains operational.
   - NXP still logs `failed to set control word timeout` for nodes 1-3 despite their SDO download responses. Inspect SDO transaction matching, callback/event delivery, expected post-write state, and timeout ownership separately from CAN physical-layer ACK and protocol response.
4. Keep ARM quick-stop faults separate from FOOT vertical evidence.
   - ARM nodes 5/6 transition from a statusword-like `0x0037` to `0x0017`, then emit CANopen EMCY error code `0x3121` (decimal `12577`) and reach `0x0538` roughly 3.1s later.
   - This is a concurrent ARM branch. Do not label it as the FOOT_RIGHT node-4 root cause without a causal link.
   - The vendor meaning of `0x3121` is not proven by the available assets. Do not label it low-voltage, overvoltage, or another named drive fault without the exact WECON alarm table.
5. Time-align reset and power evidence.
   - pt-0079 log `023` contains `Reset cause: External pin reset`, but it follows an earlier INIT failure and occurs about 134s before the later E-stop event in that file.
   - Treat it as a separate power/reset branch, not proof that the later E-stop immediately rebooted the controller.
6. Check regenerative energy independently.
   - pt-0077 source attributes its alarm to descending-load back EMF/DC-bus voltage above threshold and records `90V` without versus `82V` with a protection module.
   - Treat both voltages as source-reported values until probe location, instrument bandwidth, grounding, scaling, waveform, peak duration, and repeated identical-condition runs are available.
   - An 8V reduction is about 8.9%, but it does not establish safe margin: the source says the overvoltage warning remained and gives no drive limit, alarm threshold, insulation limit, clamp behavior, or module rating.
   - Identify the protection device before naming it a brake resistor, chopper, clamp, capacitor, or suppressor. Verify connection node, polarity/isolation, pulse-energy and peak-power rating, clamp voltage, duty cycle, thermal rise, fuse/protection coordination, mounting/retention, creepage, failure mode, and effect on the safety chain.
   - Separate energy absorption from stop/hold sequencing. Align E-stop input, STO/enable, quick-stop/controlword, commanded/actual speed, DC-link voltage/current, brake command, coil current and mechanical engagement.
   - Do not raise an overvoltage threshold merely to remove the warning; prove the physical peak, component margin and stopping behavior remain acceptable under vendor-approved settings.
   - The reported 4cm travel is a safety metric. Compare calibrated travel and stop time against a risk-assessed clearance envelope; a supplier statement that some slide is normal is not acceptance evidence.
   - pt-0079 does not prove a calibrated WECON overvoltage alarm or DC-bus peak. Do not import the pt-0077 cause solely because both cases involve descending E-stop.

## Evidence Needed

- Synchronized video showing physical trigger and vertical-axis motion in one view.
- Repeated loaded post-change tests at the original speed/acceleration, with fall distance and lower-limit clearance.
- Raw drive export with signal definitions, parameter export, firmware version, statusword, torque/current, speed, and DC-link voltage.
- CAN pcap/candump around the trigger, including `0x6040` request/response, heartbeat, EMCY, and PDO/status transitions.
- NXP event window plus SDO client transaction/callback traces and expected statusword condition.
- Node-4 wiring/connector/termination checks under motion and a controlled node/drive swap if permitted.
- For regenerative cases, protection-module rating, wiring, clamp/dissipation data, alarm threshold, and repeated waveform captures.
- For regenerative cases, preserve identical load, start height, direction, speed, acceleration/deceleration, supply voltage, trigger point, ambient/temperature, instrument/probe setup, and firmware/parameter export for each A/B run.
- Calibrated stop time/distance, minimum clearance, risk-assessed acceptance limit, brake command/coil/engagement timing, and repeated worst-case loaded results.

## Logs And Files To Inspect

- NXP: `014-source-T750...log`, `020-source-EvHW...log`, `023-source-OyAD...log`, `026-source-AZL...log`.
- CAN: `015-source-VdF...pcap`, `019-source-XB3...pcap`, `022-source-Smgs...pcap`, `025-source-JVg...pcap`.
- WECON images: recovered baseline speed plot `027-image-SjH...png`, parameter images `002/003/007/009`, and follow-up plots `008/010/011`.
- Video: original loaded-looking movement `013`, button close-up `018`, empty-load follow-ups `021/024`.

## Likely Causes

- These are investigation branches, not a confirmed or ranked root cause. The evidence does not justify naming `Pn00A`, node 4, application timeout handling, or ARM EMCY as the single initiating cause.
- Unsafe or mismatched drive stop/braking parameters for the tested load and firmware.
- FOOT_RIGHT node-4 SDO/control path that does not return the matching SDO download response even while heartbeat/PDO traffic remains active.
- NXP SDO completion or post-write state handling that times out despite valid node 1-3 responses.
- Mechanical brake/holding torque margin insufficient for loaded descent.
- Separate ARM-node quick-stop/EMCY behavior during whole-machine E-stop.
- In regenerative cases, DC-bus energy above drive/protection limits.
- Measurement-path error or non-equivalent A/B runs can make apparent peak reduction non-causal; validate the measurement chain before sizing or declaring margin.
- Protection device may be electrically effective but unsuitable because of pulse-energy, thermal, insulation, mounting, retention, or safe-failure limitations.

## Exclusion Checks

- If SYNC and all node heartbeats remain operational, do not diagnose total CAN loss.
- If a node returns an immediate SDO response but the application reports timeout, do not describe it as wire-level no-response; inspect client/state handling.
- If node 4 lacks the matching SDO download response but heartbeat remains `0x05`, do not call it fully offline; isolate SDO server/config/state and physical-path causes.
- Do not map node 5/6 ARM EMCY `0x3121` onto the FOOT vertical mechanism without the boot-time device map and a causal trace.
- Do not assign vendor semantics such as low-voltage or overvoltage to `0x3121` without the exact drive alarm table.
- Do not use `tcpdump: UNSUPPORTED` as proof that SocketCAN pcapng cannot be decoded.
- Do not call `Pn00B=10` a fix when the empty-load plot still overspeeds.
- Do not call `Pn00A=3000` safe from one empty-load run; repeat the original 30KG condition.
- Do not call `Pn00A` mismatch the direct root cause while loaded proof is absent and the node-4/application branches remain unresolved.
- Do not reinterpret `Pn00A/Pn00B` as regenerative-braking resistor power/resistance. Use the original UI labels and keep the pt-0077 overvoltage branch separate.
- Do not associate a reset with an event unless timestamps place it in that event sequence.
- Firmware/config files prove contents, not installation; require runtime version evidence.
- Do not import the pt-0077 overvoltage cause into pt-0079 without calibrated WECON alarm/voltage evidence.
- Do not call `82V` controlled or safe from the source statement alone; the source also says the warning remains and provides no rating or repeated waveform.
- Do not treat `90V -> 82V` as a fix. It is a source-reported reduction without same-condition proof, waveform duration, or final loaded closure.
- Do not infer the protection-module topology from its name, and do not reinterpret it as a braking resistor without exact part/wiring data.
- Do not raise alarm thresholds to hide the symptom without proving drive/component margin and the physical safe-stop envelope.
- Do not accept the reported 4cm travel as normal solely from a supplier statement; compare it with a documented hazard-clearance and stopping-distance limit.

## Confirmed Examples

- `component-test-pt-0077`: revision 303 source reports 30KG descending E-stop overvoltage, about 4cm slide, and `90V` versus `82V` with a protection module. The source contains no media/log assets, asks for comparison evidence, says the warning remains, and gives no module/drive/measurement specification; only the bounded investigation pattern is confirmed.
- `component-test-pt-0079`: current Feishu revision 673 and all 27 visible evidence items were reviewed. Baseline drive settings and speed plot confirm unsafe behavior; four NXP/CAN pairs reproduce the same node-specific shutdown sequence.
- `component-test-pt-0079`: all four CAN captures show continuous bus operation, immediate SDO download responses from FOOT nodes 1-3, no matching shutdown response from FOOT_RIGHT node 4, and ARM-node 5/6 EMCY `0x3121`.

## Unresolved Examples

- `component-test-pt-0077`: exact drive/motor/brake/module identity and ratings, measurement method, A/B condition equivalence, E-stop/STO/brake timing, waveform, parameter change, calibrated stop-distance acceptance, final mounting, and repeated loaded post-change result remain missing.
- `component-test-pt-0079`: cause of node-4 SDO no-response and the application timeouts despite node 1-3 SDO responses remains unresolved.
- `component-test-pt-0079`: no synchronized trigger/motion video, official parameter semantics for the exact firmware, or repeated 30KG post-change safety result exists.

## Operational Conclusion

- Root cause is not confirmed. The operationally sufficient conclusion is that the original loaded E-stop behavior is unsafe and remains unclosed.
- `Pn00A=3000` is the strongest empty-load parameter lead, while node-4 SDO no-response and NXP timeout handling are independently confirmed abnormal branches. Current evidence cannot rank one as the initiating cause.
- Final closure requires a synchronized, repeated 30KG test with the actual parameter/firmware export and aligned drive/CAN/application traces.
- For pt-0077 specifically, `82V` plus a remaining warning is not closure. Final acceptance also requires a qualified protection-device installation, calibrated safe stopping distance, and repeated worst-case electrical/thermal tests.

## Specialist Routing

- `hardware`: DC-link measurement, regenerative-energy path, drive/module ratings, protection topology, thermal/insulation/mounting and electromagnetic-brake electrical timing.
- `mantis-handling`: vertical load, brake/holding margin, lower-limit clearance, calibrated stop distance and loaded retest.
- `embedded-software`: E-stop/STO/enable/quick-stop sequence, SDO callback/state handling, timeout ownership, reset alignment and firmware/runtime version.
- `can-bus`: SocketCAN decode, SDO request/response, heartbeat, EMCY, node-4 isolation.
- `vision-media`: synchronized E-stop/motion review and drive plot evidence boundaries.
