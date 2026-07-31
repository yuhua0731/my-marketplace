# CS002 Throwing-Mechanism Fixed-Joint Fracture

## Scope

Use this when a CS002 / OmniFlow baffle robot has a throwing-mechanism fixed
hole, formed sheet-metal member, bracket, or screw connection fractured during
operation.

Start with mechanical evidence and the upstream lift/rail transition. Route to
embedded software or CAN only when same-window control evidence precedes the
mechanical impulse; absence of logs does not make those branches impossible.

## Evidence Boundary From cs002-pt-0062

Directly reviewed evidence shows:

- a full-width separation in a formed black member near the fixed joint;
- a small fastener group, elongated adjustment slots, and the surrounding load
  path;
- a visible gap/step and imperfect alignment at the lift-plate/horizontal-rail
  joint;
- handheld close-ups of the joint and fasteners, but no loaded robot crossing,
  stable-reference displacement, torque test, or vibration measurement.

The source, not the direct media evidence, claims that fixing points were too
few, reducer backlash and rail height difference caused severe vibration,
screws loosened, and repeated bending caused fatigue at a microcracked fold.
Keep those statements as hypotheses until measurements, chronology, fracture
evidence, and a successful correction are recorded.

## Symptoms

- Throwing-mechanism fixed hole, formed member, bracket, or screw connection is
  cracked, torn, or fully separated during operation.
- Fracture is near a small fastener group, elongated slot, folded edge, or bend.
- A lift-plate/horizontal-rail joint has a visible step/gap or a measured
  transition impulse.
- Fasteners appear loose or shifted, with chronology still unproven.

## Fault Tree

### Failure Mode And Origin

- Formed-member fatigue at a bend or fixed hole.
- Single-event overload or impact tear.
- Fastener pull-through, missing hardware, or slot slip.
- Material, bend-radius, weld, forming, thickness, or surface/process defect.

Inspect the fracture surface, initiation site, deformation direction, edge
distance, bend radius, material/thickness, and matching marks on nearby parts.

### Fastener Retention And Chronology

- Under-torque or lost preload.
- Missing/incorrect washer, locking hardware, or thread-locking process.
- Elongated-slot slip or fretting under cyclic load.
- Vibration loosening that amplifies joint motion.
- Apparent looseness created after bracket deformation or fracture.

Loose fasteners can be cause, amplifier, or consequence. Decide with witness
paint, removal torque/preload, slot wear/fretting, locking state, maintenance
history, and comparison with an unaffected unit.

### Lift/Horizontal-Rail Excitation

- Rail/plate height step, gap, or alignment error.
- Lift reducer backlash.
- Loaded crossing speed, wheel contact, or current/torque impulse.
- Structural resonance or insufficient damping/stiffness.

A visible step prioritizes measurement; it does not quantify severity or prove
causation. Measure height/alignment and reducer backlash separately, then record
fixed-reference video, acceleration, or motor current/torque during loaded
crossings.

### Local Load Path

- Too few fixing points for the actual dynamic load.
- Long-slot direction, edge distance, or fastener spacing concentrates bending.
- Thin formed sheet, small bend radius, or low bracket stiffness cycles at the
  fracture origin.

These geometries are risk indicators, not root causes by themselves. Compare
the drawing, tolerance, stiffness, fastener pattern, unaffected robots, and
measured strain/crack origin.

### Control Contribution

Check drive, trajectory, CAN, and software only when timestamps/logs show an
abnormal command, current/torque event, speed, or communication state before the
mechanical shock. Do not call control primary from a mechanical fracture alone.

## Diagnostic Sequence

1. Preserve robot ID, location, load, speed, runtime/cycles, event timestamp,
   failed part, fastener state, and the fracture before disassembly.
2. Classify the break: fixed-hole tear, formed-member fracture, fastener
   pull-through, weld/bend crack, overload, or progressive fatigue.
3. Record witness marks and removal torque before retightening; inspect washers,
   locking hardware, thread locker, slot fretting, missing parts, and comparison
   units.
4. Measure lift-plate/horizontal-rail height and alignment plus reducer backlash
   independently.
5. Run loaded crossings with a fixed reference and record acceleration or motor
   current/torque; correlate the transition impulse with local joint motion.
6. Compare the drawing and actual fixing-point count, slot direction, edge
   distance, bend radius, material thickness, and bracket stiffness.
7. Inspect the fracture surface/history before calling fatigue, overload, or a
   process defect.
8. After correction, repeat loaded crossings and verify lower transition input,
   retained torque/witness marks, no new deformation/crack, and no recurrence.

## Evidence Needed

- Original fracture-surface macro/micrographs before cleaning or repair.
- Fixed-reference slow-motion video of the loaded transition crossing.
- Lift/rail height, gap, alignment, and reducer-backlash measurements.
- Acceleration and/or motor current/torque over the crossing window.
- Fastener removal torque, witness paint, slot fretting, washers/locking parts,
  thread-locker process, and post-run retention.
- Part drawing, tolerance, material/thickness, bend radius, weld/forming record,
  and comparison with unaffected units.
- Same-window drive/CAN/software logs when control contribution is suspected.
- Exact repair and repeated loaded-crossing acceptance results.

## Logs And Files To Inspect

- Original fracture photos and fixed-reference transition videos.
- Fastener torque/witness-paint records, locking specification, drawing, and
  material/forming records.
- Height/alignment, reducer-backlash, acceleration, current/torque, and loaded
  crossing measurements.
- Same-window drive/CAN/trajectory logs only when a control contribution is
  suspected.
- Repair configuration, repeated crossing data, post-run retention, and crack
  inspection records.

## Likely Causes

Keep these as ranked hypotheses until their required evidence is present:

- transition excitation plus retention loss causing cyclic local bending;
- a poor local load path at the fastener/slot/formed-member geometry;
- single-event overload or impact;
- material, thickness, bend-radius, weld, or forming-process damage;
- a control-induced impulse only when same-window logs precede the event.

## Exclusion Checks

- Do not call screw looseness the initiating cause from a post-failure image or
  caption alone.
- Do not call fatigue confirmed without fracture-surface/history evidence.
- Do not call a visible rail step the root cause without measurements and a
  loaded crossing response.
- Do not call few fixing points or long slots defective without drawing,
  retention, load-path, and comparison evidence.
- Do not call CAN/software primary without preceding same-window evidence; do
  not claim it impossible when logs are absent.
- Replacing the fractured part or screws is not closure. Stop only after the
  correction, transition input, retention, crack inspection, and repeated
  recurrence result are documented.

## Confirmed Examples

`cs002-pt-0062` concerns CS002 baffle robots `I39B67S` and `I39B45S`.
Revision `231` and all five source-visible assets were reviewed. The images
confirm the fracture location and fastening/slot context; complete video decode
and sampled visual review confirm the rail-joint gap/step and close-up geometry,
but not vibration magnitude, reducer backlash, screw-loosening chronology, or
fatigue. The source solution is empty, so the case remains a verified diagnostic
pattern rather than a confirmed root-cause or repair example.

## Unresolved Examples

- `cs002-pt-0062`: initiating cause, fatigue mechanism, fastener-loosening
  chronology, backlash/height/vibration magnitude, audio narration, exact
  repair, repeated loaded-crossing result, post-run retention, and recurrence
  remain unverified.

## Specialist Routing

- `mantis-handling`: joint structure, throwing mechanism, fastener retention,
  lift transition, reducer backlash, and loaded crossing.
- `vision-media`: fracture origin, witness marks, slot wear, alignment, fixed
  reference, and motion chronology.
- `embedded-software` / `can-bus`: conditional same-window drive, trajectory,
  current/torque, and communication evidence.
