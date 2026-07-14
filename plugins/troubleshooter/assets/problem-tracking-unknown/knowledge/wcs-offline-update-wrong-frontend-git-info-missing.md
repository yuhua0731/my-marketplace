# WCS Offline Update Wrong Frontend And Missing Git Info

source_set: `problem-tracking-unknown-pt-0054`
case_count: 1 WCS offline update / service-status version metadata case
status: runtime routing rules for WCS offline update cases where the script
reports success but deploys the wrong frontend artifact, or service-status
breaks because backend version metadata is missing

## Symptoms

- Offline WCS frontend update reports success, but Sort-WCS page version does
  not match the intended updated version.
- A later repair/update can make `/server-status` show a blank page while other
  Sort-WCS pages still load.
- The environment can involve Jenkins jobs such as `Azure_OmniSortWCSFrontend`
  and target host `10.0.64.108:4000`.

## Fault Tree

1. Validate artifact/project identity before trusting update success.
   - In `problem-tracking-unknown-pt-0054`, source analysis says the update
     script judged the project incorrectly and updated RCS frontend instead of
     WCS frontend.
   - Video evidence shows Jenkins `Azure_OmniSortWCSFrontend`, but the terminal
     copies `release-v2-d2eb5fd5-rcs-frontend.update.run` to
     `deployer@10.0.64.108`.
2. Compare visible version with deployment provenance.
   - Jenkins console shows `release-v2` and commit/package `d2eb5fd5`.
   - Sort-WCS service-status frame shows version
     `refs/tags/v12.0.0-31-ga37dcc4d`.
   - A mismatch should route to artifact selection, package metadata, and
     deployment target checks before UI-only debugging.
3. Diagnose service-status blank page separately.
   - Source resolution says WCS backend update lacked `git_info.json`, causing
     the `服务状态` API to error and the page to fail.
   - Video shows `/pda` can load while `/server-status` becomes blank, so this
     is not necessarily a whole frontend unreachable problem.
4. Preserve product ownership uncertainty.
   - Source metadata says OmniFlow, while inspected artifacts say Sort-WCS /
     Azure_OmniSort WCS.
   - Keep this branch in `problem-tracking-unknown` until product/project
     ownership is confirmed.

## Diagnostic Rules

- Check the package basename copied to the target: WCS frontend updates should
  deploy a WCS frontend package, not `rcs-frontend.update.run`.
- Reconcile Jenkins job, branch, commit/package ID, copied artifact, deployed
  host, and UI service-status version after every offline update.
- Treat a script success line as incomplete proof; it only proves the script
  reached a success branch, not that the intended project was deployed.
- If `/server-status` is blank but other routes load, inspect backend
  service-status API logs and required metadata files such as `git_info.json`.
- Ensure backend packaging scripts always include `git_info.json` or equivalent
  version metadata used by the service-status endpoint.
- Keep WCS frontend/backend and RCS frontend/backend offline packages separated
  in project-detection logic.

## Evidence Needed

- Jenkins job configuration and full console log for the failed update.
- Offline update script source or patch showing the project-selection bug.
- Package directory listing before deployment proving which artifact was copied.
- Browser console/network trace and backend API log for `/server-status`.
- Deployed filesystem evidence showing `git_info.json` missing before the fix
  and present after the fix.
- Post-fix verification log/video showing the intended WCS package and healthy
  service-status page.

## Logs And Files To Inspect

- Case body:
  `cases/accepted/problem-tracking-unknown/0054-NHlGwv0oWinJqakCFbrcIr5Mn3o-2026-03-24-WCS前端离线更新失败问题.md`.
- First video:
  `assets/problem-tracking-unknown-pt-0054/001-source-Lpp6beDb6olRtTxwSPScJ1REnRe.mp4`.
  - H.264, about `1914 x 1076`, duration `142.167s`.
  - Inspect Jenkins frames for `Azure_OmniSortWCSFrontend`, `OFFLINE=yes`,
    `release-v2`, `d2eb5fd5`, and terminal copy commands.
- Second video:
  `assets/problem-tracking-unknown-pt-0054/002-source-SM5TbDWkKoBQ8Sxmo16curNUnqe.mp4`.
  - H.264, about `1910 x 1076`, duration `5.8s`.
  - Inspect `/pda` loaded state and `/server-status` blank state.
- Search terms: `Azure_OmniSortWCSFrontend`, `rcs-frontend.update.run`,
  `wcs-frontend.update.run`, `git_info.json`, `服务状态`, `/server-status`,
  `版本号不一致`, `项目判断错了`, `脚本提示更新成功，实际上更新失败`.

## Likely Causes

- Offline update script selected the wrong frontend project/package family.
- Success reporting checked script completion rather than verifying deployed
  project identity and UI version.
- Backend offline package generation omitted `git_info.json`, breaking the
  service-status endpoint that renders version/status information.
- WCS/RCS project names are similar enough that branch/package naming and
  target selection require explicit guard checks.

## Exclusion Checks

- Exclude generic browser cache as primary cause while package/project mismatch
  evidence exists.
- Exclude whole-site frontend failure when pages such as `/pda` load and only
  `/server-status` is blank.
- Exclude robot/device/network root causes unless service reachability, ping,
  backend availability, or device logs independently point there.
- Exclude product-line reassignment from metadata alone; preserve
  problem-tracking-unknown when source metadata and inspected Sort-WCS evidence
  disagree.

## Confirmed Examples

- `problem-tracking-unknown-pt-0054`: CS003/WCS offline update showed page
  version mismatch. Source analysis says the script updated RCS frontend
  instead of WCS frontend; video shows Jenkins WCS frontend context but terminal
  copy of `rcs-frontend.update.run`. After a later update, `/server-status`
  became blank; source resolution says WCS backend package lacked
  `git_info.json`, causing service-status API failure.

## Unresolved Examples

- `problem-tracking-unknown-pt-0054`: no Jenkins configuration, script diff,
  backend API error log, deployed package listing, or post-fix verification
  artifact is local.

## Specialist Routing

- Start with `embedded-software` for release script logic, package content, and
  backend service-status metadata.
- Add `network-infra` only for Jenkins host, deployment host, or service
  reachability checks.
- Add `scheduler-traffic` only if WCS business-service state or API behavior is
  needed after deployment is confirmed.
- Use `vision-media` to inspect screen recordings and compare visible job,
  artifact, host, route, and version strings.
