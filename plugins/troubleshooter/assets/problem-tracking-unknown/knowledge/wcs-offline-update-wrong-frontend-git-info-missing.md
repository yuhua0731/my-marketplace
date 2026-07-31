# OmniSort WCS Offline Update Artifact Identity And Version Metadata

source_set: `problem-tracking-unknown-pt-0054`
case_count: 1 reviewed OmniSort WCS offline-update case
status: runtime guidance for wrong component artifacts, misleading deployment
success, version provenance, and route-specific failure caused or suspected to
be caused by missing build metadata

## Symptoms

- A WCS frontend offline update reports success, but the intended WCS revision
  is not reflected after deployment.
- A WCS/RCS or frontend/backend package name does not match the selected CI job,
  repository, build parameters, or target.
- `/server-status` is blank while another Sort-WCS route still loads.
- Packaging or the service-status API reports missing `git_info.json` or
  equivalent version metadata.

## Fault Tree

1. **Requested identity is ambiguous or lost.**
   - Capture product, project, component, layer, repository, branch/tag, commit,
     package type, target host, and deployment directory as one intended tuple.
   - In the reviewed case, the CI context is OmniSort WCS frontend:
     `Azure_OmniSortWCSFrontend`, repository
     `OmniSortApplication/_git/wcs-frontend`, `APP_NAME=hc_sort_wcs`, branch
     `release-v2`, commit `d2eb5fd5`, and `OFFLINE=yes`.
2. **Build output belongs to the wrong component.**
   - The same WCS frontend workspace emits
     `release-v2-d2eb5fd5-rcs-frontend.update.run` and the corresponding tarball.
   - This is a confirmed identity mismatch before transfer or activation.
3. **Deployment succeeds for the wrong artifact.**
   - The reviewed target receives and executes the RCS frontend package, then
     prints `前端更新完成: rcs-frontend d2eb5fd5`.
   - The success line proves that script path completed; it does not prove the
     requested WCS frontend was updated.
4. **Version comparison mixes component ownership.**
   - Sort-WCS `/server-status` displays
     `refs/tags/v12.0.0-31-ga37dcc4d` after the wrong frontend deployment.
   - Establish whether a displayed value belongs to frontend, backend, API, or
     package metadata before comparing it with a build commit. A frontend commit
     and a backend-owned version field are not a valid like-for-like check.
5. **Service-status metadata pipeline fails.**
   - A second recording proves `/pda` loads and `/server-status` remains blank.
   - The source says the WCS backend package omitted `git_info.json`, making the
     service-status API fail. That causal explanation is a source claim because
     no package listing, deployed file check, API response, browser console, or
     backend log is available.
6. **Verification reports closure without proving both failures are fixed.**
   - Validate intended artifact identity and service-status behavior separately.
   - A healthy route, green CI job, or source statement that verification passed
     cannot substitute for component-specific package and endpoint checks.

## Diagnostic Sequence

1. Freeze the intended deployment tuple and assign an owner to every field.
2. At build completion, compare the job and repository with package basename,
   embedded manifest, unpacked payload, and component label.
3. Reject before transfer if WCS/RCS or frontend/backend identity differs at any
   stage; do not allow a success branch to normalize the mismatch.
4. On the target, hash and inspect the exact received file, then record the
   executed filename, extracted component, activation step, and running identity.
5. Attribute each UI/API version field to its component and compare it only with
   the matching build/package provenance.
6. For `git_info.json`, trace generation, package inclusion, extraction,
   permissions/path, backend read, API response, and UI rendering separately.
7. If only `/server-status` is blank, capture its browser network response and
   console error together with the backend endpoint log; compare with a working
   route such as `/pda` from the same session.
8. Retest with an independently captured package identity, running version, and
   both route/API outcomes. Preserve rollback and restart requirements.

## Reusable Rules

- **R1: Fail closed on artifact identity.** A WCS frontend request must not
  produce, transfer, or execute an RCS frontend package.
- **R2: Success is intent-relative.** Script completion for a different
  component is a failed requested deployment even if every command exits zero.
- **R3: Use a signed or hashed component manifest.** Include product, component,
  layer, branch/tag, commit, build ID, and package type; verify it in CI and again
  on the target before activation.
- **R4: Compare versions like for like.** Frontend bundle metadata, backend/API
  metadata, and deployment package identity are separate provenance channels.
- **R5: Treat metadata as a pipeline.** File generation, package inclusion,
  extraction, API read, and UI rendering need separate evidence.
- **R6: Route-local failure is not whole-site failure.** A working `/pda` with a
  blank `/server-status` prioritizes that route's API and metadata dependencies.
- **R7: Verify both the intended update and the secondary repair.** Closure needs
  the correct WCS artifact plus a healthy, correctly versioned service-status
  route after the backend metadata fix.

## Evidence Boundary

Confirmed from reviewed recordings:

- OmniSort WCS frontend build `#102` uses `release-v2` / `d2eb5fd5`,
  `APP_NAME=hc_sort_wcs`, and offline mode.
- Its workspace generates an `rcs-frontend` package; that exact package is
  transferred, executed, and reported successful on the CS003 target.
- `/server-status` still displays `refs/tags/v12.0.0-31-ga37dcc4d` after that
  deployment.
- In the second recording, `/pda` loads and `/server-status` is blank.

Source claims, not independently confirmed causes:

- Project-selection logic in the update script selected RCS frontend.
- A WCS backend package omitted `git_info.json`, causing the service-status API
  error.
- Both script defects were fixed and final verification passed.

Still required for root-cause and repair closure:

- update-script/Jenkins configuration and exact fixes;
- package manifests and before/after package contents;
- deployed filesystem and running-component identity;
- browser network/console output and backend service-status API logs;
- component ownership of the displayed `version` field;
- independent post-fix WCS package and `/server-status` verification.

## Evidence Needed

- Intended deployment tuple and owner for every field.
- Jenkins job configuration, build parameters, and raw console output.
- Offline-update script source plus the exact WCS/RCS selection fix.
- Generated package manifest, hashes, and unpacked before/after contents.
- Target-side received hash, extracted payload, running identity, and rollback
  state.
- Version-field ownership contract and component-specific provenance.
- Browser network/console output and backend service-status API logs.
- Independent post-fix package, route, API, and version verification.

## Logs And Files To Inspect

- CI job configuration and build console for job, repository, branch, commit,
  parameters, package naming, and exit status.
- Offline build/update scripts and project/component mapping tables.
- Package manifest, tar/update-run contents, `git_info.json`, checksums, and
  signatures.
- Transfer command/output and target-side hash/listing before execution.
- Deployment log, extracted directory, service/static-bundle identity, process
  environment, and activation/restart result.
- Browser developer-tools network/console trace for `/server-status` and a
  working comparison route such as `/pda`.
- Backend endpoint logs and the exact metadata file path/read result.

## Likely Causes

- Confirmed at mechanism level: WCS frontend build context generated and
  deployed an RCS frontend artifact because component identity was not enforced
  across build, package, transfer, and success checks.
- Source-claimed but not independently confirmed: WCS backend packaging omitted
  `git_info.json`, causing the service-status API and page to fail.
- Contributing control gap: update success did not assert the requested
  component and version provenance end to end.

## Exclusion Checks

- Do not start with browser cache while the build/deploy chain contains a
  confirmed WCS-to-RCS artifact mismatch.
- Do not infer a whole-site or network outage when `/pda` loads in the same
  application session.
- Do not compare a frontend commit with a backend-owned version field unless the
  ownership contract proves they should match.
- Do not use `git_info.json` visible in a frontend CI workspace as proof that a
  backend package or deployed backend contains it.
- Do not treat Jenkins green, `scp` success, executable permission, or a generic
  update-success line as proof of the requested component.
- Do not call the repair verified without the script diff, package/deployment
  evidence, endpoint result, and component-specific version check.

## Confirmed Examples

- `problem-tracking-unknown-pt-0054`: an OmniSort WCS frontend job with
  `APP_NAME=hc_sort_wcs`, `release-v2`, and `d2eb5fd5` generated, transferred,
  executed, and reported success for `rcs-frontend`; a later recording shows
  `/pda` working and `/server-status` blank.

## Unresolved Examples

- `problem-tracking-unknown-pt-0054`: the exact project-selection code defect,
  version-field ownership, backend `git_info.json` omission, API failure, final
  fixes, and post-fix verification remain unavailable.

## Search Terms

`Azure_OmniSortWCSFrontend`, `OmniSortApplication`, `APP_NAME=hc_sort_wcs`,
`OFFLINE=yes`, `release-v2`, `d2eb5fd5`, `rcs-frontend.update.run`,
`wcs-frontend.update.run`, `前端更新完成`, `/server-status`, `/pda`,
`git_info.json`, `版本号不一致`, `项目判断错了`, `脚本提示更新成功`.

## Specialist Routing

- Start with `release-deployment` for CI identity, package provenance, target
  activation, success semantics, and version ownership.
- Add `embedded-software` for backend metadata generation/read logic and API
  process behavior.
- Use `vision-media` to transcribe the exact job, parameter, package, command,
  success, route, and version strings from recordings.
- Add `network-infra` only when transfer, reachability, proxy, or response-path
  evidence exists.
- Add `scheduler-traffic` only after the intended WCS build is proven deployed
  and the remaining fault is in WCS business-service behavior.
