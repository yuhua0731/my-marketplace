# C140 Fault Taxonomy

## Inbound Work And Robot Eligibility

- `omniflow.c140.inbound_work_stalled_after_first_task_logs_expired`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: consecutive inbound work is submitted, one work progresses, but the next remains created or delayed while robots appear to charge/rest; it may later start without known intervention.
  - Lifecycle branches: submission, creation, candidate inventory/rejection, assignment/reservation, command/acknowledgement, physical start, terminal/cleanup, and wake/retry generation.
  - Primary evidence: immutable work generation, container/workstation/source/destination identities, one event-time predicate and rejection reason per robot, charging/rest/fault transitions, exact wake source, and time-aligned RMS/RCS/robot logs.
  - Primary specialists: `scheduler-traffic`, `robot-motion`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/inbound-work-stalled-after-first-task-logs-expired.md`.

## Evidence Status

- If C140 task logs are already overwritten, do not claim root cause. Mark the case as reproduction-required and preserve the work/robot evidence checklist.
- A screenshot showing `已创建 Work` proves only persistence in that UI category. It must be correlated with candidate decisions, assignment/command stages, physical action, and the exact reevaluation generation.
- Charging/rest/production labels do not prove scheduler eligibility. Treat recent `FUTURE_STATE_NOT_MATCH` / `MOVER_MOTOR` notifications as historical clues until the same work generation proves their effect.
- Later autonomous pickup proves eventual progression, not a retry timer, state-change wake source, root cause, or fix.
