# Emergency-stop Button Harness Pinout Reversed

source_set: `m135-pt-0169`
case_count: 1 reported M135 emergency-stop harness/drawing case
status: runtime diagnosis for inverted RCS emergency-stop indication with unverified connector/drawing cause and unverified re-crimp remedy

## Symptoms

- M135 source text reports that pressing the emergency-stop button produces no RCS emergency-stop alarm.
- It reports that release/reset leaves RCS continuously reporting emergency stop.
- The source says the feeder-button harness mating connector side was abnormal, a harness drawing error was found, and the terminal connector was re-crimped.
- No evidence shows whether hazardous motion/torque stopped, whether restart was inhibited, what both safety channels did, or whether RCS reads an auxiliary diagnostic path. Keep the exact defect and remedy unconfirmed.

## Fault Tree

1. Separate safety action from diagnostic indication.
   - Verify hazardous-energy removal/STO or contactor action and restart inhibition independently from the RCS alarm.
   - Correct stopping does not prove channel diagnostics or RCS mapping; a missing RCS alarm does not prove the safety stop failed.
2. Test contact selection.
   - Verify exact button/contact-block model and approved contact semantics before assigning NO/NC expectations.
   - Wrong contact pair or orientation can invert the state, but the reported pattern alone does not prove it.
3. Test connector cavity and terminal mapping.
   - Preserve keyed orientation, manufacturer cavity marks, mating-face versus wire-side view, terminal insertion, retention, endpoints, and pin definitions.
   - Connector fit, wire color, or copied label is not identity proof.
4. Test both safety channels.
   - Check channel 1/2 for swap, cross-connect, common short, wrong safety input, wire break, and discrepancy detection.
   - A machine may stop while losing required short, break, or channel-discrepancy diagnostics.
5. Test harness integrity.
   - Isolate poor crimp, open/intermittent conductor, insulation fault, short, and connector retention under safe controlled conditions.
6. Test the safety controller and reset chain.
   - Verify input mode, discrepancy timing, reset, EDM, STO/contactor, restart interlock, and power-cycle behavior.
7. Test auxiliary DI/RCS mapping.
   - Trace any auxiliary contact or standard DI through controller/NXP9352/CAN mapping, polarity, and RCS interpretation only after the physical safety chain is measured.
8. Test the device.
   - Retain welded/damaged contact, incompatible block, or mechanical latch/reset failure until isolated.
9. Test design/change control.
   - Diff copied source/target drawings and reconcile approved design, harness/BOM, physical build, work instruction, fixture, WIP, inventory, and field units.

## First Checks

1. If safe stop, restart inhibition, or channel fault detection is unproven, contain the equipment and use only an authorized safety test plan.
2. Identify the approved safety function, risk assessment, schematic, button/contact block, safety controller, connector pin views, harness/BOM revisions, and expected state matrix.
3. Preserve as-found button, contact, connector orientation/cavities, terminals, crimp, wire endpoints, labels, and drawing revisions before reseating or rework.
4. Trace each channel end to end under lockout; record released, pressed, latched, and reset continuity/voltage plus safety-controller and RCS states.
5. Independently record three vectors: physical safety action, safety-controller channel diagnostics, and auxiliary DI/RCS indication.
6. Validate required wire-break, short/cross-short, channel discrepancy, EDM/reset, restart prevention, and power-cycle behavior without bypassing or jumpering the safety circuit.
7. After correction, update drawing/BOM/work instruction and containment scope, then independently repeat worst-case controlled safety validation.

## Evidence Needed

- Approved safety specification/risk assessment, schematic, harness drawing, connector pinout, old/new diff, BOM, and work instruction.
- Original button/contact-block, connector, terminal, crimp, cavity, orientation, and as-built photos.
- Per-channel continuity/insulation/voltage matrix from button through each connector to safety input and any auxiliary diagnostic branch.
- Safety relay/PLC channel, discrepancy, reset, EDM, STO/contactor, restart-inhibit, and fault-detection records.
- Controller DI, NXP9352/CAN mapping, and synchronized RCS alarm evidence where that auxiliary path exists.
- Exact rework record and repeated post-change tests for press, latch, reset, restart, wire break, short/cross-short, channel discrepancy, power cycle, and correct RCS indication.
- Affected drawing revision, harness lot, unit serials, WIP/inventory, and field containment evidence.

## Logs And Files To Inspect

- Safety relay/PLC diagnostics; controller DI and RCS alarm chronology; NXP9352/CAN frames only where the mapped diagnostic path uses them.
- Approved drawings/BOM/work instructions and copied source/target diffs; harness tester/first-article records and rework/containment logs.
- Search terms: `M135`, `急停按钮线束角位错误`, `急停信号逻辑反转`, `按下无RCS急停报警`, `松开持续上报急停`, `急停回路`, `供包机急停按钮线束`, `对接插件`, `图纸错误`, `重新压接`, `脚位定义`, `NO/NC`, `dual channel`, `EDM`, `STO`, `restart inhibition`, `connector cavity`.

## Diagnostic Rules

- Never infer emergency-stop safety integrity from an HMI/RCS alarm alone; prove physical stop/restart inhibition, channel diagnostics, and display independently.
- Never invert RCS/DI logic to compensate for an unverified physical safety-circuit defect.
- Never bypass, jumper, short, or force a safety circuit outside an authorized test procedure.
- Use approved design and manufacturer cavity views, not wire color, connector fit, or copied labels, to establish identity.
- Re-crimping is an intervention, not proof of root cause or closure without before/after measurement and complete safety validation.
- Correct both physical product and controlled design artifacts, then contain all affected revisions/lots/units and update harness-test coverage.

## Likely Causes

- Leading source claim: copied harness drawing pin definition caused an abnormal mating-connector terminal arrangement and was addressed by re-crimping.
- Open alternatives: wrong contact block/pair, cavity-view inversion, cross-wired safety channels, poor crimp/open/short, button failure, safety-controller input/reset configuration, or auxiliary DI/RCS polarity/mapping.
- No root-cause branch is confirmed by the body-only evidence.

## Exclusion Checks

- Do not call connector pinout reversal confirmed from the RCS symptom or source narrative.
- Do not equate no RCS alarm with failed safe stop, or successful stopping with correct channel diagnostics/RCS indication.
- Do not assume generic normally-closed semantics without the approved design and exact contact block.
- Do not merge with copied IO-table residue unless approved/physical point inventory and controller-effective mapping support that branch.
- Do not replace the button before contact, connector, harness, and safety-input isolation.
- Do not call re-crimp, drawing correction, or prevention text a deployed and safety-validated fix.

## Confirmed Examples

- `m135-pt-0169`: confirmed only as a revision-130 source record reporting pressed/no-RCS-alarm and released/continuous-RCS-emergency-stop behavior. The same body claims connector abnormality, drawing error, and terminal re-crimp; this heading does not confirm those claims or the actual safety response.

## Unresolved Examples

- `m135-pt-0169`: actual safe-stop behavior, channel states, exact pin/contact defect, drawing/as-built diff, rework implementation, affected scope, and post-rework safety validation remain unknown.

## Specialist Routing

- Start with `hardware` for safety architecture, contact/connector/harness verification, dual-channel fault detection, and design/build containment.
- Add `embedded-software` for safety-controller and auxiliary DI/RCS state correlation after the physical chain is measured.
- Add `can-bus` only when NXP9352/CAN transport evidence exists, and `vision-media` for original drawings, connector views, and as-built photos.
