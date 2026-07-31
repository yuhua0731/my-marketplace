# Long-run Memory-backed Log Growth And Heterogeneous Shuttle Stops

Runtime area: `omnisort.m123.devtmpfs_daemon_log_leak_shuttle_stop`

source_set: `m123-pt-0013`
status: runtime diagnosis with directly observed mixed long-run alarms and a source-reported devtmpfs logging cause; resource causality, fix, deployment, and soak closure remain unverified

## Symptoms

- Multiple M123/Mini Pro robots on one test build stop after hours or days of unattended shuttle-mode operation.
- Surface errors differ by robot: `NODE402 ERROR`, `MOVE MARKER ERROR`, raw CANopen error fields, rendered `over current`, node heartbeat timeout, or `datamatrix decode failed`.
- Logs show large `UPTIME` values, while the source mentions a daemon or watchdog writing frequent files under `/dev`, `/tmp`, or another memory-backed mount.
- Restart/cleanup appears to recover the system, but no monitored long-duration closure exists.

## Fault Tree

1. Freeze build, runtime, and event identity.
   - Inventory affected and control robots, package/script/config hashes, activation time, uptime, shuttle workload, first alarm, physical stop, restart/cleanup, and recovery.
   - Source placement can associate a screenshot with a robot, but the pixels may not carry robot ID or synchronized wall time.
2. Prove or exclude memory-backed log growth.
   - Capture `/proc/self/mountinfo` or `mount`, resolved log path, file count/bytes/inodes and growth cadence, `MemAvailable`, shmem/slab, process RSS/FDs, OOM/kmsg, CPU/load, and restart counters.
   - `/dev` being devtmpfs is not itself a defect. The fault requires inappropriate unbounded writes and demonstrated resource pressure.
3. Identify the writer and retention policy.
   - Record daemon/service identity, deployed script hash, command line, open file descriptors, one-second loop evidence, file naming, rotation, caps, cleanup, and write-error behavior.
4. Correlate the first resource threshold to each failure.
   - Align file/memory growth with allocation failures, process stalls/restarts, heartbeat gaps, decoder failures, motion transitions, and RCS alarms.
   - Later screenshots are compatible with a common cause but do not prove initiation.
5. Preserve independent robot branches.
   - M002L: map node 1 and raw CANopen fields, command/actual position, velocity, torque/current, load/obstruction, drive state, and power.
   - M003R: map node 5, heartbeat producer/consumer, CAN/power/process state, decoder input and marker image/quality, then align with `MOVE MARKER ERROR`.
6. Verify the correction and fleet scope.
   - Use an approved bounded log destination, rate/size/inode/retention controls, backpressure, and fail-safe handling.
   - Soak beyond the original failure window with affected/control comparison and post-restart readback.

## Diagnostic Rules

- For several robots on one test build failing after long runtime, test shared version and resource pressure before replacing independent components, while keeping each direct hardware/CAN/DM branch open.
- Preserve evidence before rebooting or deleting files: mount state, file list/size/mtime/hash, memory/process metrics, logs, package/script identity, and robot/task state.
- Resolve the actual log destination mount; a path string or SquashFS rootfs label does not prove where writable data lands.
- Sample a resource vector at fixed intervals: file bytes/count/inodes, `MemAvailable`, shmem/slab, process RSS/FDs, OOM/kmsg, CPU/load, uptime, heartbeat/decode/motion success, and task throughput.
- Require a first-threshold chronology. Coincident mixed alarms and a later recovery are not a causal chain.
- If M002L over-current repeats with normal resources, continue drive/load/mechanical/current/CAN analysis. If M003R heartbeat/decode fails with normal resources, continue DM power/node/CAN/process/image-quality analysis.
- Static UI voltage does not prove rail integrity or alarm cause without synchronized voltage/current evidence.
- Close only after fix diff and artifact deployment are proven and a monitored soak exceeds the original accumulation window without unbounded growth or recurrent symptoms.

## Evidence Needed

- Affected/control robot package, firmware, script, config, and deployment hashes plus process start/uptime.
- Mount table and resolved log destination for `/dev`, `/tmp`, overlay, and persistent log storage.
- Timestamped file count/bytes/inodes and memory/process/OOM/resource trajectory before first fault.
- Daemon/watchdog source or deployed script, service unit, open files, write cadence, rotation/retention, cleanup, and failure behavior.
- Raw robot logs aligned to the first M002L and M003R fault, not only later screenshots.
- Node-to-device mapping, CAN trace/object dictionary, motor current/torque/position/load data, and DM heartbeat/image evidence.
- Fix diff, deployed inventory, rollback test, and monitored soak exceeding the original window.

## Logs And Files To Inspect

- OS: `/proc/self/mountinfo`, `mount`, `df -h`, `du`, `find ... -printf`, inode counts, `free`, `/proc/meminfo`, slab/shmem, `dmesg`/kmsg, process RSS/FDs, and restart history.
- Writer: daemon/watchdog service, deployed script/hash, stdout/stderr redirection, resolved log directory, rotation/retention, and open file descriptors.
- Robot: `UPTIME`, `NODE402 ERROR`, `MOVE MARKER ERROR`, `CO_EM_HEARTBEAT_CONSUMER`, `node 5 heartbeat timeout`, `IIT over current`, `datamatrix decode failed`, timer expiry, MQTT liveness, and state-machine transitions.
- Validation: file/memory trend, heartbeat/decode/motion pass rate, task throughput, alarm counts, package/script readback, restart, and rollback.

## Likely Causes

- Source-reported branch: a SQUAFS/SquashFS test build's app daemon writes log files into `/dev` every second; unbounded growth on devtmpfs consumes memory and degrades processes.
- Other shared-resource branches: file-descriptor leak, process RSS leak, another tmpfs/overlay path, inode/storage exhaustion, OOM, CPU starvation, or daemon restart loop.
- Independent M002L branch: genuine drive/current/load/mechanical or CANopen fault.
- Independent M003R branch: DM power, node heartbeat/CAN transport, decoder process, or marker/image-quality fault.

## Exclusion Checks

- Do not call the devtmpfs cause confirmed from source solution text and screenshots alone; require writer, growth, resource, and chronology evidence.
- Do not treat mixed alarms on two robots as proof of one common cause.
- Do not treat devtmpfs or SquashFS itself as defective; prove the writable destination and unbounded behavior.
- Do not label every CAN/motor/heartbeat/decode event secondary before resource correlation excludes independent faults.
- Do not assume node 5 is DM without an authoritative runtime mapping.
- Do not equate generic `NODE402 ERROR` or raw numeric CANopen fields with the separate untimestamped `over current` output without synchronized identity and vendor mapping.
- Do not accept restart, cleanup, or a short run as fix proof for a multi-day accumulation fault.
- Do not claim fleet deployment from “已在M123上线” without artifact identity, activation/readback, scope, and monitored results.

## Confirmed Examples

- `m123-pt-0013`: revision 263 and six original images show two Sunday alarms: M002L `NODE402 ERROR` at `12:08:33`, and M003R `MOVE MARKER ERROR` at `12:24:35`. Source-associated screenshots show a node-1 CANopen error and motion-to-idle sequence, an untimestamped `IIT over current` protocol result, node-5 heartbeat timeout at `2026-03-23T01:40:46Z`, and `datamatrix decode failed` at `2026-03-22T14:55:56+0800`. Large UPTIME values support long runtime; none of the images shows memory or filesystem state.

## Unresolved Examples

- `m123-pt-0013`: the source attributes both stops to one-second daemon logs under `/dev` on a SQUAFS test build and says the fix passed a long test and went live. No mount, file-growth, memory/OOM, writer script, raw fault timeline, exact build, fix diff, deployment, or soak evidence is attached. Keep the common-cause branch high priority but unconfirmed, and retain independent M002L drive/motion and M003R DM/heartbeat branches.

## Specialist Routing

- `embedded-software`: primary for version, mount/log sink, memory/process resource trajectory, writer behavior, fix deployment, and soak proof.
- `scheduler-traffic`: unattended shuttle workload, affected/control fleet, task-state/throughput timeline, and reproducible soak conditions.
- `can-bus`: node 1/node 5 mapping, raw CANopen fields, heartbeat, and drive evidence.
- `robot-motion`: M002L command/actual motion, current/load, obstruction, and physical stop if the branch persists under normal resources.
- `vision-media`: original UI/log screenshots and future DM/marker imagery.
