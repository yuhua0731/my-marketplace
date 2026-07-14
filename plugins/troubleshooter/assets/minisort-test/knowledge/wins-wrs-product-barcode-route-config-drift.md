# WINS/WRS Product And Barcode Route Configuration Drift

## Symptoms

- Mini WRS product master sync or product barcode/UPC sync fails after interface address or request-body changes.
- Old Wiki/Excel interface document paths no longer match the deployed service.
- Product master sync may work after using the config file's latest route, while barcode/UPC request body remains uncertain.

## Fault Tree

- Confirmed branch: stale interface documentation.
  - `minisort-test-pt-0040` source says old product master and barcode/UPC sync addresses and request content became invalid.
  - The screenshot shows old paths `/databus/api/publish/tjqcs/syncMatBasicInfo` and `/databus/api/publish/tjqcs/synMatAliasCode`.
- Confirmed branch: active route keys are in WINS/WRS config.
  - The screenshot shows `WINS_URL=http://10.66.140.244:10021` and `WINS_ROUTES_BASE_PATH=/`.
  - Product master route is `WINS_ROUTES_SYNC_PRODUCT_BASIC_INFO=syncCommodityMessageFromWins`.
  - Barcode route is `WINS_ROUTES_SYNC_PRODUCT_BARCODES=syncCommodityBarcodeMessage`.
- Confirmed branch: product master endpoint can be restored from current config.
  - Source resolution says querying the config file's latest address made product master request normal.
- Blocked branch: barcode/UPC payload schema.
  - Source explicitly says barcode information request-body content still needs confirmation.

## Evidence Needed

- Current deployed `.env` or config source for WRS/WINS integration.
- Product master and barcode/UPC HTTP method, path, body, response status, and response body.
- Backend logs for both sync routes.
- Version/deployment record showing when route names or request schemas changed.
- Updated external interface document or WINS owner confirmation for barcode/UPC payload.

## Logs And Files To Inspect

- `cases/accepted/minisort-test/0040-EKKWwZgDeijY1qkRdaAcULzcnfb-2026-04-11-Mini-WRS商品主档同步信息和条码UPC下发失败.md`: source body.
- `assets/minisort-test-pt-0040/001-image-672dcfe83c84.png`: screenshot of stale interface document and current `.env` WINS route keys.
- Search terms: `WINS_URL`, `WINS_ROUTES_BASE_PATH`, `WINS_ROUTES_SYNC_PRODUCT_BASIC_INFO`, `syncCommodityMessageFromWins`, `WINS_ROUTES_SYNC_PRODUCT_BARCODES`, `syncCommodityBarcodeMessage`, `商品资料同步接口`, `条码信息接口`, `UPC`.

## Likely Causes

- Runtime route names changed while external interface documentation still points to older `/databus/api/publish/tjqcs/...` paths.
- Integration owner updated product master route but barcode/UPC body schema was not yet confirmed or documented.
- Environment-specific `WINS_URL` and `WINS_ROUTES_*` values differ from historical documentation.

## Exclusion Checks

- Do not diagnose robot, feeder, scanner, grid, same-SKU, or locked-sowing logic when the evidence is only WINS/WRS interface configuration drift.
- Do not call barcode/UPC sync fixed after only product master sync succeeds.
- Do not compare old path names alone; resolve the effective endpoint from `WINS_URL`, `WINS_ROUTES_BASE_PATH`, and the route key.
- Do not publish internal IP/port values outside internal troubleshooting material.

## Confirmed Examples

- `minisort-test-pt-0040`: Mini WRS product master sync and barcode UPC sync failed because old document addresses/request content changed. Screenshot links old product master `/databus/api/publish/tjqcs/syncMatBasicInfo` and barcode `/databus/api/publish/tjqcs/synMatAliasCode` to current WINS route config. Product master now routes through `syncCommodityMessageFromWins`, barcode through `syncCommodityBarcodeMessage`; source says product master request is normal after checking config, while barcode request body remains pending confirmation.

## Unresolved Examples

- `minisort-test-pt-0040`: no raw HTTP logs, request/response bodies, code diff, deployment record, or confirmed barcode/UPC payload schema is local.

## Specialist Routing

- `scheduler-traffic`: WRS/WINS business integration, return/order/product sync ownership, route and endpoint semantics.
- `embedded-software`: only if backend service code or deployment config must be reviewed.
- `network-infra`: only if `WINS_URL` reachability, service port, DNS/IP, or firewall behavior is implicated.
- `vision-media`: screenshot evidence of config/document mismatch.
