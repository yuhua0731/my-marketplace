# WINS/WRS Integration Contract Drift And Effective Route Verification

## Symptoms

- Mini WRS product-master or product barcode/UPC synchronization fails after
  interface address, route, or request-body changes.
- Historical Wiki/Excel paths differ from current
  `WINS_ROUTES_SYNC_PRODUCT_*` values.
- Product-master synchronization may be reported normal after using a newer
  configured route while the barcode/UPC body remains unresolved.

## Fault Tree

- Split the incident into independent product-master and barcode transactions.
  - Bind each to environment, caller, request ID, timestamp, method, URL,
    payload, response, service log, persistence, and downstream effect.
  - Success of one contract does not validate the other.
- Establish contract provenance.
  - Record historical and current owner, version, effective date, environment,
    method/path/schema, deprecation window, and compatibility policy.
  - A stale document claim is not a runtime trace.
- Reconstruct configuration precedence.
  - Compare deployment environment, config file, secret/config service,
    target override, code default, and cached value.
  - Read back the running process's effective base URL, base path, and route.
    A screenshot of `.env` text proves file content only.
- Verify effective endpoint construction.
  - Join authoritative base URL, base path, and route with explicit slash,
    proxy/rewrite, method, headers, authentication, and content-type rules.
  - Capture the actual request URL rather than inferring it from red arrows or
    route-key names.
- Validate product-master and barcode schemas separately.
  - Preserve field casing, required fields, semantic mappings, multiplicity,
    identity/uniqueness, validation errors, response, persistence, and
    downstream consumption.
- Verify source-build-runtime identity.
  - Record config/source diff, commit, artifact, target, process start,
    restart/reload, effective-value readback, rollback, and test result.
- Protect sensitive evidence.
  - Redact credentials, tokens, and internal endpoints from reusable knowledge
    and externally shared output.

## Evidence Needed

- Sanitized running-config readback with environment, process, artifact, and
  config revision identity.
- Product-master request: method, effective URL, headers/auth context,
  content type, body, status/response, correlation ID, WINS/WRS logs,
  persistence, and downstream result.
- Barcode/UPC request with the same complete transaction evidence.
- Versioned owner-approved schemas for both contracts, including field casing,
  required fields, validation, idempotency, and error semantics.
- Config/source diff, deployment/reload record, rollback path, and
  stale/current-route negative and positive tests.
- Updated sanitized integration document with owner, effective date,
  environments, deprecation window, and compatibility statement.

## Logs And Files To Inspect

- Search for `WINS_ROUTES_BASE_PATH`,
  `WINS_ROUTES_SYNC_PRODUCT_BASIC_INFO`,
  `syncCommodityMessageFromWins`,
  `WINS_ROUTES_SYNC_PRODUCT_BARCODES`,
  `syncCommodityBarcodeMessage`, request/correlation IDs, validation errors,
  response statuses, and config-load/reload markers.
- Compare intended config with effective process values and actual request
  URLs. Do not copy secrets or internal endpoint values into case answers.
- Preserve both historical contract paths when correlating old callers:
  `/databus/api/publish/tjqcs/syncMatBasicInfo` and
  `/databus/api/publish/tjqcs/synMatAliasCode`.

## Likely Causes

- Contract/documentation drift between historical callers and current WINS/WRS
  route configuration.
- Deployment-specific config precedence or stale running process values.
- Correct route with an outdated or still-unknown payload schema.
- Proxy/rewrite, authentication, validation, or backend processing failure
  after endpoint construction.

## Exclusion Checks

- Do not classify this as scanner decode, feeder, robot, grid, same-SKU, or
  locked-sowing failure without their defining evidence.
- Do not call a pictured config file the effective running config.
- Do not treat a manual arrow as packet or causal evidence.
- Do not infer method, full URL, headers, authentication, or body from route
  values alone.
- Do not assume a historical path is invalid in every environment.
- Do not call differing endpoints a network outage without measured
  reachability or transport evidence.
- Do not call product-master success independently verified from a source
  statement alone.
- Do not call barcode/UPC fixed while its body and transaction result remain
  unconfirmed.
- Do not expose credentials or internal endpoints.

## Confirmed Examples

- `minisort-test-pt-0040`: one composite image visibly contains two historical
  POST/JSON contract panes and a `.env`-style pane with separate product-master
  and barcode route values. The source attributes the failure to not using the
  latest configured address and says the product-master request became normal.
  The image does not prove loaded runtime values or an HTTP transaction.

## Unresolved Examples

- `minisort-test-pt-0040`: barcode request-body confirmation remains
  explicitly pending. Product-master and barcode requests/responses, running
  config, schemas, logs, config/deployment identity, compatibility policy, and
  post-change acceptance evidence are absent.

## Specialist Routing

- `backend-application`: contract, transaction correlation, effective config,
  validation, persistence, and response semantics.
- `release-deployment`: config/source/artifact/process identity, reload,
  rollback, and post-deploy proof.
- `scheduler-traffic`: WRS/WINS business ownership and downstream sync
  semantics.
- `network-infra`: measured reachability, proxy, firewall, DNS/IP, timeout, or
  transport branch only.
- `vision-media`: screenshot transcription, annotation boundaries, and
  sensitive-evidence redaction.
