# Ant 3.0 ALLCAN-4 Copper Standoff Insulation Short

source_set: `ant-3-test-pt-0125`, `ant-3-test-pt-0127`
case_count: 2 focused Ant 3.0 ALLCAN-4 mounting-insulation short cases
status: runtime routing rules for ALLCAN-4 mounting-insulation short during initialization/lift movement or shared ALLCAN-4/camera power loss

## Symptoms

- Ant 3.0 ALLCAN-4 component sparks, smokes, or burns.
- ALLCAN-4 and Huaray camera communication errors occur together during initialization.
- ALLCAN-4 power indicator briefly drops/restarts and camera bottom fill light turns off.
- The first symptom can occur after `init+move`, after lift homing, or when the lift motor starts rotating.
- Static ALLCAN-4 input voltage may look normal, for example `25.0V`.
- CAN1 24V may dip only briefly, for example `24.4V` down to `8.8V` for `10 ms`.
- Robot function may still appear normal after visible sparking.
- Multiple same-batch Ant robots may show the same spark symptom without obvious functional alarms.
- Any visible arc, smoke, char, or burned PCB is a stop-use condition regardless
  of communication or motion behavior.

## Fault Tree

1. Treat physical spark/smoke as a hardware safety branch first and quarantine
   the affected robot and board.
   - `ant-3-test-pt-0125`: power cabin smoked and ALLCAN-4 was confirmed burned.
   - A replacement ALLCAN-4 sparked again when lift motor rotation began during `init+move`.
2. Inspect both PCB faces, board mounting, insulation, chassis clearance, and
   carbonized damage before software or CAN protocol.
   - The recorded cause says the ALLCAN-4 fixed-hole position used a copper standoff.
   - The copper standoff pressed through the ALLCAN-4 insulation layer and exposed internal routing.
   - The recorded fix was replacing the copper standoff with nylon material.
3. If ALLCAN-4 and camera reset together, check shared power before camera decode.
   - `ant-3-test-pt-0127`: ALLCAN-4 power indicator dropped/restarted and the camera bottom fill light turned off during initialization.
   - Oscilloscope evidence recorded CAN1 24V dropping from `24.4V` to `8.8V` for `10 ms`, while a normal Ant comparison stayed stable.
   - NXP showed camera `gvsp/gvcp poll timeout`, `failed to get heartbeat status`, and `ALLCAN firmware version read fail for node 10`; these are symptom alignment, not a replacement for the physical short evidence.
   - Full SocketCAN decode shows node `0x10` changing from pre-operational
     `0x7f` to boot-up `0x00`, then operational `0x05`, while wider CAN
     traffic remains continuous and no CAN error frame occurs.
   - Full video decode shows repeated camera fill-light bright/dark
     transitions. It supports device power-state loss but is not synchronized
     to CAN or the scope and cannot prove exact causality.
4. Separate static supply voltage from motion-coupled short.
   - Static input was recorded as `25.0V` and other electrical parts were reported normal.
   - A local short can still appear only during lift motor start, vibration, board flex, or harness movement.
   - Before powered reproduction, measure named board-to-standoff/chassis
     continuity and insulation resistance; then capture rail voltage and
     current at the triggering motion transition.
5. Treat "can run normally" as risk masking.
   - `ant-3-test-pt-0125` says another Ant sparked during initialization but could run.
   - The source suspected 10 recently debugged Ant robots might all have the same spark symptom.
6. Keep CAN evidence as confirmation/follow-up.
   - A node-local heartbeat `00` boot-up amid continuous traffic is reset
     evidence, not a generic CAN protocol failure.
   - In `pt-0127`, the node `0x10` firmware request is followed by boot-up,
     SDO timeout abort, NMT start, and operational recovery.
   - Do not route this primarily as a CAN protocol fault when the source rail
     dip and mounting-short evidence explain the local reset.
7. Separate corrective action from closure.
   - Replacing only ALLCAN-4 can reproduce the fault when the metal mounting
     mechanism remains.
   - Remove charred boards from service; carbonized material may remain
     conductive.
   - Nylon hardware must be followed by repeated loaded `init+move`, insulation
     and chassis-continuity, rail/current, board-temperature, and no-arc checks.

## Evidence Needed

- As-found mounting-face and board-underside photos showing copper standoff,
  screw/washer stack, insulation damage, exposed trace, and chassis clearance.
- Continuity/insulation-resistance measurement from standoff/frame to the exposed ALLCAN-4 trace or board ground.
- Oscilloscope or power-rail capture during `init+move` and lift motor start.
- CAN pcap/candump around the spark, including heartbeat/NMT/state before and after the event.
- NXP/system logs around lift homing, move command, reset markers, and ALLCAN communication state.
- Post-fix evidence: nylon standoff installed, repeated `init+move`/lift-motion retest, and same-batch fleet inspection result.
- Schematic, PCB layout, BOM, and readable component marking for the damaged
  part and exact short-current path.

## Logs And Files To Inspect

- `cases/needs-assets/ant-3-test/0125-SpUjwlPGQiFKhbkSoK7cjhQPnxg-2026-05-18-蚂蚁3.0-ALLCAN-4元器件打火冒烟.md`
- `cases/accepted/ant-3-test/0127-XoSww5nrbillOYkU3M7cAdeknTh-2026-05-18-蚂蚁3.0-初始化时ALLCAN-4及相机掉电重启.md`
- `assets/ant-3-test-pt-0125/retry-source-MH3wbe8z8ojPu5xZ4NNcKxtLncc.mp4`
  - SHA-256 `2563c83d728be1c01b97fc0ea98c8cff1a4986c2f20b792dfde93305a1745ddd`;
    H.264/AAC, `5.71055s`, `540x960`, `1,299,414` bytes, `171` decoded frames.
  - All frames across `0.000-5.667s` show the energized robot interior,
    lift-drive hardware, wiring, and board indicators. They do not
    unambiguously show an arc, smoke, standoff contact, or insulation puncture.
- `assets/ant-3-test-pt-0125/source-Ad3qbnlv6oxvRnxwBQicoUj9n4d.png`
  - SHA-256 `67599d635e9c7ab22765c24cb99753217f5efd67126d3a103517af65223b74c3`;
    original PNG, `3072x4096`, `15,343,228` bytes.
  - The component-side ALLCAN-4 board is marked `V1.2.2`, `ID:0x10`, and
    `Baud rate:1M`; the red-boxed area contains localized visible blackening
    and damage. The image does not show the standoff, board underside,
    punctured insulation, exposed internal trace, or exact electrical path.
- `assets/ant-3-test-pt-0127/`
  - `retry-image-002-LqvXbcKHuo8E4nxnOFycA7Y7nDh.jpg`: oscilloscope screenshot for the `24.4V` to `8.8V`, `10 ms` CAN1 24V dip.
  - `retry-image-004-ElYTbClWvokcKExpLrRcgdienYc.png`: board photo with arrow at the ALLCAN-4 mounting fixed-hole area.
  - `retry-source-YK7kbyCuFoB8JlxmfQjcbGzmnmg.log`: NXP log with camera heartbeat/poll failures and `ALLCAN firmware version read fail for node 10`.
  - `retry-source-NiuxbuqbpotDXcxYoP7cWETmnzt.pcap`: all `73,472`
    linktype-227 `can1` frames decoded. Node `0x10` boot-up occurs at
    `13:01:36.397337Z`; SDO timeout abort follows, then NMT start and
    operational recovery. Maximum capture gap is `29.706717 ms`; CAN error
    frames are zero.
  - `retry-source-DtxZbwnJcoot7hx3frwc73RrnKx.mp4`: all `606` frames across
    `20.1985 s` decoded; board indicators and wiring context reviewed.
  - `retry-source-HpuLbVH3xob7A6x4zlHcA02bnlf.mp4`: all `436` frames across
    `14.5307 s` decoded; 71 targeted `0.1 s` samples show repeated camera
    fill-light loss and recovery before it remains dark.
- Search terms: `K7A30AN`, `K7A24AN`, `ALLCAN-4`, `ALLCAN‑4`, `元器件打火`, `冒烟`, `烧毁`, `init+move`, `举升机构`, `原点对零`, `举升电机转动瞬间`, `初始化时ALLCAN-4及相机掉电重启`, `24.4V`, `8.8V`, `10ms`, `25.0V`, `铜螺柱`, `尼龙材质`, `绝缘层压破`, `漏出了内部走线`, `固定孔位`, `ALLCAN firmware version read fail`, `failed to get heartbeat status`.

## Likely Causes

- The source concludes that a copper standoff compressed the ALLCAN-4
  insulation layer and exposed internal routing. Current media confirms board
  damage but does not independently prove that contact path.
- Motion, vibration, lift motor startup current, or board flex turns marginal insulation damage into visible spark/smoke.
- A brief CAN1 24V rail collapse during initialization can reset ALLCAN-4 and camera together when the local board/standoff short is active.
- Same-batch assembly with copper standoffs can create latent fleet-level fire/electrical risk even when robot function appears normal.

## Exclusion Checks

- Do not start with firmware, CANopen state, or ALLCAN protocol when there is visible spark/smoke and a recorded mounting-insulation cause.
- Do not classify shared ALLCAN-4/camera reset as camera decode failure when a 24V dip and mounting short evidence exist.
- Do not clear the issue only because ALLCAN-4 static input voltage is `25.0V`.
- Do not treat normal robot operation after sparking as proof of safety.
- Do not claim that the current video visibly proves the arc or smoke.
- Do not use the recovered component-side board image as proof of the
  standoff-to-trace path or exact component identity.
- Do not reuse a visibly charred board merely because it still functions.
- Do not treat nylon replacement as verified closure without post-fix
  insulation, chassis-continuity, loaded-motion, current, and thermal checks.
- Do not merge this with ALLCAN-DM decode-speed/no-read cases unless evidence shows the same power or mounting short branch.
- Do not treat `tcpdump: UNSUPPORTED` as an evidence gap for SocketCAN
  linktype `227`; structurally decode CAN ID, DLC, payload, heartbeat, NMT,
  error flags, and timing.
- Do not infer a whole-bus outage from one node boot-up when the rest of the
  bus remains continuous and error-free.
- Do not close fleet risk until the suspected same-batch Ant robots are inspected or retested.

## Confirmed Examples

- `ant-3-test-pt-0125`: Ant 3.0 `K7A30AN` smoked in the power cabin after `init+move`; ALLCAN-4 was found burned. After board replacement, the source reports another spark at lift-motor start. The original image independently confirms localized board damage, while the fully reviewed video does not visibly resolve the reported arc. Follow-up records the copper-standoff insulation-puncture mechanism and nylon replacement as the source conclusion and action, not independently measured electrical closure.
- `ant-3-test-pt-0127`: Ant 3.0 `K7A24AN` showed ALLCAN-4 and Huaray camera communication errors during initialization. The ALLCAN-4 power indicator dropped/restarted and the camera bottom fill light turned off. Source oscilloscope evidence recorded CAN1 24V dropping from `24.4V` to `8.8V` for `10 ms`; final cause was exposed copper near the ALLCAN-4 mounting fixed-hole area shorting through a copper standoff. The recorded action was replacing ALLCAN-4 and replacing the copper standoff with nylon material.

## Unresolved Examples

- `ant-3-test-pt-0125`: both current-source assets are recovered and reviewed.
  Remaining gaps are as-found mounting-face/underside evidence, schematic/BOM,
  continuity or insulation measurement proving the contact path, rail/current
  capture, raw CAN/NXP logs, nylon-installation evidence, repeated post-fix
  loaded-motion and thermal checks, and same-batch fleet inspection results.
- `ant-3-test-pt-0127`: pcap and both videos are fully decoded. Remaining
  gaps are raw oscilloscope export/synchronization, continuity or insulation
  measurement proving the contact path, before/after nylon-installation
  evidence, post-fix repeated `init+move` evidence, and same-batch fleet
  inspection results.

## Specialist Routing

- `hardware`: own containment, both-face PCB/mounting inspection, standoff and
  chassis isolation measurements, carbonized-board disposition, rail/current
  capture, and post-fix electrical safety criteria.
- `vision-media`: distinguish visible board damage from unproven standoff
  contact; review original mounting-face/underside and post-fix media.
- `can-bus`: confirm whether ALLCAN heartbeat/NMT/reset changes occur around the spark; inspect pcap/candump if available.
- `embedded-software`: check NXP/system logs for lift state, reset markers, and command timing, but only after physical safety branch is handled.
