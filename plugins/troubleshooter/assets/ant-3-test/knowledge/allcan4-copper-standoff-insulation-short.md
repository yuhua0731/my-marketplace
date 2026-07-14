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

## Fault Tree

1. Treat physical spark/smoke as a hardware safety branch first.
   - `ant-3-test-pt-0125`: power cabin smoked and ALLCAN-4 was confirmed burned.
   - A replacement ALLCAN-4 sparked again when lift motor rotation began during `init+move`.
2. Inspect board mounting and insulation before software or CAN protocol.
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

## Evidence Needed

- Close-up photo of ALLCAN-4 mounting hole, copper standoff, insulation damage, exposed trace, and burn point.
- Continuity/insulation-resistance measurement from standoff/frame to the exposed ALLCAN-4 trace or board ground.
- Oscilloscope or power-rail capture during `init+move` and lift motor start.
- CAN pcap/candump around the spark, including heartbeat/NMT/state before and after the event.
- NXP/system logs around lift homing, move command, reset markers, and ALLCAN communication state.
- Post-fix evidence: nylon standoff installed, repeated `init+move`/lift-motion retest, and same-batch fleet inspection result.

## Logs And Files To Inspect

- `cases/needs-assets/ant-3-test/0125-SpUjwlPGQiFKhbkSoK7cjhQPnxg-2026-05-18-蚂蚁3.0-ALLCAN-4元器件打火冒烟.md`
- `cases/accepted/ant-3-test/0127-XoSww5nrbillOYkU3M7cAdeknTh-2026-05-18-蚂蚁3.0-初始化时ALLCAN-4及相机掉电重启.md`
- `assets/ant-3-test-pt-0125/retry-source-MH3wbe8z8ojPu5xZ4NNcKxtLncc.mp4`
  - H.264/AAC, `5.710548752834467s`, `540x960`, `1299414` bytes.
  - QuickLook representative frame shows the power-cabin board/wiring area and a red/orange light or glow near the lower board area.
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
- Missing `image.png`: source alt text says the board is marked `V1.2.2`, `ID:0x10`, `Baud rate:1M`, and a black component is circled.
- Search terms: `K7A30AN`, `K7A24AN`, `ALLCAN-4`, `ALLCAN‑4`, `元器件打火`, `冒烟`, `烧毁`, `init+move`, `举升机构`, `原点对零`, `举升电机转动瞬间`, `初始化时ALLCAN-4及相机掉电重启`, `24.4V`, `8.8V`, `10ms`, `25.0V`, `铜螺柱`, `尼龙材质`, `绝缘层压破`, `漏出了内部走线`, `固定孔位`, `ALLCAN firmware version read fail`, `failed to get heartbeat status`.

## Likely Causes

- Copper standoff or metal mounting hardware compresses the ALLCAN-4 insulation layer and contacts or exposes internal routing.
- Motion, vibration, lift motor startup current, or board flex turns marginal insulation damage into visible spark/smoke.
- A brief CAN1 24V rail collapse during initialization can reset ALLCAN-4 and camera together when the local board/standoff short is active.
- Same-batch assembly with copper standoffs can create latent fleet-level fire/electrical risk even when robot function appears normal.

## Exclusion Checks

- Do not start with firmware, CANopen state, or ALLCAN protocol when there is visible spark/smoke and a recorded mounting-insulation cause.
- Do not classify shared ALLCAN-4/camera reset as camera decode failure when a 24V dip and mounting short evidence exist.
- Do not clear the issue only because ALLCAN-4 static input voltage is `25.0V`.
- Do not treat normal robot operation after sparking as proof of safety.
- Do not use a missing board photo as confirmed visual evidence; record it as a gap until downloaded.
- Do not merge this with ALLCAN-DM decode-speed/no-read cases unless evidence shows the same power or mounting short branch.
- Do not treat `tcpdump: UNSUPPORTED` as an evidence gap for SocketCAN
  linktype `227`; structurally decode CAN ID, DLC, payload, heartbeat, NMT,
  error flags, and timing.
- Do not infer a whole-bus outage from one node boot-up when the rest of the
  bus remains continuous and error-free.
- Do not close fleet risk until the suspected same-batch Ant robots are inspected or retested.

## Confirmed Examples

- `ant-3-test-pt-0125`: Ant 3.0 `K7A30AN` smoked in the power cabin after `init+move`; ALLCAN-4 was confirmed burned. After board replacement, ALLCAN-4 sparked again when the lift motor started rotating. Visible follow-up records the cause as a copper standoff pressing through the ALLCAN-4 insulation layer and exposing internal routing. The fix was replacing the copper standoff with nylon material.
- `ant-3-test-pt-0127`: Ant 3.0 `K7A24AN` showed ALLCAN-4 and Huaray camera communication errors during initialization. The ALLCAN-4 power indicator dropped/restarted and the camera bottom fill light turned off. Source oscilloscope evidence recorded CAN1 24V dropping from `24.4V` to `8.8V` for `10 ms`; final cause was exposed copper near the ALLCAN-4 mounting fixed-hole area shorting through a copper standoff. The recorded action was replacing ALLCAN-4 and replacing the copper standoff with nylon material.

## Unresolved Examples

- `ant-3-test-pt-0125`: missing original board image, raw CAN/NXP logs, oscilloscope/power-rail capture, before/after standoff photos, and same-batch fleet retest result.
- `ant-3-test-pt-0127`: pcap and both videos are fully decoded. Remaining
  gaps are raw oscilloscope export/synchronization, continuity or insulation
  measurement proving the contact path, before/after nylon-installation
  evidence, post-fix repeated `init+move` evidence, and same-batch fleet
  inspection results.

## Specialist Routing

- `can-bus`: confirm whether ALLCAN heartbeat/NMT/reset changes occur around the spark; inspect pcap/candump if available.
- `embedded-software`: check NXP/system logs for lift state, reset markers, and command timing, but only after physical safety branch is handled.
- `vision-media`: inspect board photos/videos for standoff, insulation, exposed trace, burn point, and post-fix nylon hardware.
