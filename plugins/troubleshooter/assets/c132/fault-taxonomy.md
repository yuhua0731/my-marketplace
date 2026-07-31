# C132 Fault Taxonomy

C132 belongs to OmniFlow / 慧仓穿云箭. Classify Mantis/fork cases by the observed
failure chain and evidence, not by the generic presence of a Mantis device.

## Fork And Rail Mechanical Interference

- `fork_cover_deformation_rail_wear`: fork cover or guard plate deforms toward
  the rail, causing localized rail-top wear, powder, discoloration, or scratches
  during fork movement. Static geometry is branch support; dynamic contact,
  measured clearance loss, paired witness marks, or intervention plus
  station-registered non-progression determines confirmation strength. The area
  name is a candidate family, not confirmation of cover deformation.
- `post_rework_clearance_or_alignment`: after repair/rework, cover, rail, screw,
  bracket, or fork parallelism tolerance creates marginal clearance that only
  appears under dynamic stroke or load.
- Primary specialists: `mechanical-structure`, `mantis-handling`,
  `vision-media`; add embedded/CAN only for synchronized motion evidence.

## Lower Priority Branches

- `rail_material_or_surface_defect`: use when wear recurs without a nearby
  interference source or when material/coating evidence points to rail quality.
- `drive_or_can_contributor`: use only when same-window logs show motor current,
  torque, drive alarm, or CAN fault associated with fork movement.
- `lifecycle_closed_without_resolution_proof`: `已解决/问题关闭` with no named
  cause, intervention, or equivalent-condition retest remains diagnostically
  unresolved.

## Case Anchors

- `c132-pt-0174`: cover bottom deformation rubbed A-side inner fork rail top;
  source-reported repair/replacement plus rail surface repair was followed by
  `90h` and `198h` reports of no new wear. Static/follow-up photos support but do
  not independently prove dynamic contact or same-station non-progression.
- `c132-pt-0005`: A-side inner fork rail top scratches/debris after `87h`
  `35kg` pull/return on `J38A07SP` and `J38A11SP`; no noise or obvious
  interference was found in the visible source. Revision `115` adds only a
  closed status; no action or retest is supplied, and the first image caption
  conflicts as `J38A08SP`. The case remains an unresolved recurrence requiring
  identity, dynamic clearance, paired-interface, material/lubrication, and
  closure-proof checks.
