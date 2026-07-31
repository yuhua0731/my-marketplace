# CS002 Fault Taxonomy

CS002 belongs to OmniFlow / 慧仓穿云箭. Classify by observed failure chain:
mechanical structure, fastener retention, lift transition, motion/CAN, or
scheduler symptoms.

## Throwing Mechanism And Structure

- `throwing_mechanism_fastener_fatigue_fracture`: throwing mechanism fixed-hole,
  formed sheet metal, screw group, or bracket fractures; classify fatigue only
  after fracture-surface/history evidence separates it from overload or process
  damage.
- `fastener_loosening_vibration_amplifier`: screw/nut preload loss may initiate
  or amplify joint motion, but post-fracture looseness can also be a consequence;
  establish chronology from witness marks, removal torque, locking state, and
  slot fretting.
- `lift_transition_impact_excitation`: lift reducer backlash or height mismatch
  between lift plate and horizontal rail is a candidate impact input; measure
  both separately and record the loaded crossing response before assigning cause.
- `baffle_light_curtain_bracket_wear_inspection`: light-curtain profile or
  adjacent baffle/fixed bracket has reported wear, transfer, polishing, debris,
  or impact marks; first separate regular design/coating lines from asymmetric
  damage using original images and a normal comparator, then localize the
  contact pair and measure the dynamic clearance before assigning cause.

## Lower Priority Branches

- `drive_or_can_contributor`: use only when same-window motor current, drive
  alarm, or CAN evidence appears before the mechanical failure.
- `material_or_process_defect`: use when fracture repeats after vibration,
  fastener retention, and geometry are corrected, or material/fracture analysis
  supports a part defect.

## Case Anchors

- `cs002-pt-0062`: original media confirms the formed-member break,
  fastener/long-slot context, and a visible lift/horizontal-rail gap/step. The
  source claims few fixing points, screw loosening, severe vibration, reducer
  backlash, and fatigue at a folded weak point; no measurement, chronology,
  fracture analysis, repair, or retest confirms that chain.
- `cs002-pt-0063`: current revision and all eight originals confirm a
  four-robot left/right inspection set after `1600` hours. The source labels
  several sides severe and `I39B71S` normal, while the regular orange/red edge
  line appears on the normal pair too; color and generated alt text are not
  severity proof. Contact pair, clearance, cause, repair, safety test, and
  recurrence remain unconfirmed.
