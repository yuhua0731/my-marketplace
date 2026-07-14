# Devtmpfs Daemon Log Leak Causing Shuttle Stop

Runtime area: `omnisort.m123.devtmpfs_daemon_log_leak_shuttle_stop`

## Symptoms

- M123/Mini Pro shuttle mode runs for a long time, then multiple robots stop with different-looking errors.
- Surface alarms can include `NODE402 ERROR`, `MOVE MARKER ERROR`, motor over-current, CANopen heartbeat consumer timeout, DM heartbeat loss, or `datamatrix decode failed`.
- The issue appears after deploying a test firmware/application version, especially one that changes filesystem layout or logging.
- Source or logs mention a daemon/app watchdog script writing logs into `/dev`, `/tmp`, or another memory-backed filesystem.

## Fault Tree

1. Confirm long-duration and multi-robot pattern.
   - If two or more robots fail after hours or days in shuttle mode with different surface errors, look for shared resource pressure.
2. Check version and filesystem changes.
   - Identify whether the robots run a test version, SquashFS/SQUAFS rootfs, or modified app daemon scripts.
3. Inspect memory-backed filesystems.
   - `/dev` is usually `devtmpfs`; log writes there consume memory.
   - Check `df -h`, `mount`, `du -sh /dev/*`, `free -m`, and `/proc/meminfo`.
4. Inspect daemon/logging behavior.
   - A loop that writes logs every second to `/dev` can fill memory during long unattended tests.
   - Confirm log path, rotation, cleanup, file descriptors, and write cadence.
5. Treat CAN/DM/motor errors as downstream until memory pressure is excluded.
   - Memory exhaustion can cause node heartbeat loss, process stalls, DM decode failure, or motion-control error handling.

## Evidence Needed

- Robot version/package list for all affected and unaffected shuttles.
- Mount table and filesystem usage, especially `/dev`, `/tmp`, and other tmpfs/devtmpfs paths.
- Memory state: `free`, `/proc/meminfo`, process RSS, OOM/kmsg, restart history.
- Daemon/app watchdog script source, log path, write cadence, and rotation/cleanup.
- Raw robot logs around the first error for each affected robot.
- Post-fix long-duration test showing stable memory/filesystem usage.

## Logs And Files To Inspect

- Screenshot/UI alarms: `NODE402 ERROR`, `MOVE MARKER ERROR`, robot ID, timestamp, voltage.
- Robot logs: `CO_EM_HEARTBEAT_CONSUMER`, `heartbeat timeout`, `over current`, `NODE402`, `dmenc`, `datamatrix decode failed`, MQTT disconnect/reconnect, process restart markers.
- OS shell: `mount`, `df -h`, `du -sh /dev/*`, `free -m`, `cat /proc/meminfo`, `dmesg`, daemon process list.
- Scripts/config: app daemon script, watchdog/service unit, log redirect path, log rotation config.

## Likely Causes

- Test-version daemon script writes logs into `/dev` every second.
- `/dev` is memory-backed devtmpfs, so logs consume RAM rather than persistent storage.
- Long unattended shuttle-mode operation fills memory and creates heterogeneous downstream symptoms across robots.
- Motor over-current, DM heartbeat loss, and decode failures are likely secondary surface symptoms when they occur together after long runtime on the same test version.

## Exclusion Checks

- Do not replace motor/driver for `NODE402 ERROR` until memory/filesystem pressure and daemon logging are checked.
- Do not replace DM camera or barcode components for `MOVE MARKER ERROR` until shared resource pressure is excluded.
- Do not treat two robots' different alarms as unrelated when they share the same test version and long-runtime window.
- Do not accept a short restart test as proof; the failure needs long-duration soak with filesystem/memory monitoring.
- Do not call the root cause confirmed without script/log-path evidence or resource-usage proof; if only screenshots exist, keep resource pressure as source-confirmed but locally evidence-limited.

## Confirmed Examples

- `m123-pt-0013`: Mini Pro was left in shuttle mode over the weekend. On Monday, M002L had `NODE402 ERROR` and M003R had `MOVE MARKER ERROR`. Source says both used a test version that changed filesystem to SQUAFS/SquashFS; an app daemon script bug wrote logs into `/dev` every 1 second; `/dev` is devtmpfs, so long-running operation filled memory. Screenshots show M002L `over current` / CANopen error, M003R `CO_EM_HEARTBEAT_CONSUMER` node 5 timeout, and later `datamatrix decode failed`. Source says the bug was fixed, long-duration tested, and deployed to M123.

## Unresolved Examples

- `m123-pt-0013`: local assets do not include raw robot logs, `df/free/meminfo`, daemon script source, OOM/kmsg logs, exact test-version checksum, or post-fix soak logs. The durable lesson is the shared devtmpfs log-leak diagnostic branch, not proof that every surface error was independently caused by a specific memory allocation failure.

## Specialist Routing

- `embedded-software`: robot OS filesystem, daemon/watchdog script, memory use, process behavior, CAN/DM secondary failures.
- `scheduler-traffic`: shuttle-mode long-run context, affected robot list, task state at stop, and soak-test acceptance.
- `can-bus`: only after resource pressure is separated, to inspect actual Node402/CANopen/motor error payloads.
- `robot-motion`: only if motor/marker errors persist after memory/filesystem issue is fixed.
- `vision-media`: screenshots of UI alarms and log snippets.
