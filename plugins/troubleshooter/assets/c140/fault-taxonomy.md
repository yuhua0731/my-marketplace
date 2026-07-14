# C140 Fault Taxonomy

## Inbound Work And Robot Eligibility

- `omniflow.c140.inbound_work_stalled_after_first_task_logs_expired`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: two consecutive inbound tasks are created, one completes or progresses, but the next `TOTE_INBOUND` work remains created or delayed while robots enter charging/rest or show recent motion/future-state notifications.
  - Primary evidence: work ID/status, container IDs, workstation/source/destination criteria, robot candidate selection/rejection, robot charging/rest/fault state, and time-aligned RMS/RCS/robot logs.
  - Primary specialists: `scheduler-traffic`, `robot-motion`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/inbound-work-stalled-after-first-task-logs-expired.md`.

## Evidence Status

- If C140 task logs are already overwritten, do not claim root cause. Mark the case as reproduction-required and preserve the work/robot evidence checklist.
- For consecutive inbound work stalls, a screenshot showing `已创建 Work` is only a state snapshot. It must be correlated with assignment attempts, candidate rejection, and robot eligibility state.
- Treat robot charging/rest and recent `FUTURE_STATE_NOT_MATCH` / `MOVER_MOTOR` notifications as candidate-exclusion clues until scheduler logs prove whether they affected assignment.
