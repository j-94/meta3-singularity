# OpenAPI Request Examples (One Engine)

This page is copy/paste friendly. Swagger UI is the **reference explorer**, while the `/ui/` dashboard is the **guided experience** (Showcases, Nudges, receipts).

## Base URL

Local:

```bash
BASE='http://127.0.0.1:8080'
```

If you’re using your Cloudflare tunnel, set:

```bash
BASE='https://<your-subdomain>.trycloudflare.com'
```

## Where to find the schema + examples

- Swagger UI: `${BASE}/swagger-ui`
- Raw OpenAPI JSON: `${BASE}/api-docs/openapi.json`

The request-body examples you see in Swagger are populated from `#[schema(example = ...)]` on request structs.

```bash
curl -s "${BASE}/api-docs/openapi.json" | jq '.components.schemas.RunReq.example'
curl -s "${BASE}/api-docs/openapi.json" | jq '.components.schemas.ChatReq.example'
curl -s "${BASE}/api-docs/openapi.json" | jq '.components.schemas.ValidateReq.example'
```

## GET /version

```bash
curl -s "${BASE}/version" | jq
```

## POST /run (primary interface)

### demo.ping (fast “is it alive?” + writes a receipt)

```bash
curl -s "${BASE}/run" \
  -H 'content-type: application/json' \
  --data-binary '{
    "goal_id": "demo.ping",
    "inputs": {"message": "hello"},
    "policy": {"gamma_gate": 0.5, "time_ms": 8000, "max_risk": 0.3, "tiny_diff_loc": 120},
    "run_id": "ping-docs-example"
  }' | jq '{run_id:.manifest.run_id, ok:.manifest.evidence.actual_success}'
```

Receipt:

- `${BASE}/runs/receipts/ping-docs-example/RECEIPT.md`

### wiki.generate (creates a browsable static wiki page)

```bash
curl -s "${BASE}/run" \
  -H 'content-type: application/json' \
  --data-binary '{
    "goal_id": "wiki.generate",
    "inputs": {},
    "policy": {"gamma_gate": 0.5, "time_ms": 300000, "max_risk": 0.2, "tiny_diff_loc": 120},
    "run_id": "wiki-docs-example"
  }' | jq '{run_id:.manifest.run_id, ok:.manifest.evidence.actual_success, view:(.manifest.evidence.static_html_url // .manifest.evidence.index_html_url)}'
```

After it completes:

- Receipt: `${BASE}/runs/receipts/wiki-docs-example/RECEIPT.md`
- Wiki (static page): `${BASE}/runs/wiki/wiki-docs-example/static.html`

## SSE: GET /progress.sse (live beacons per run_id)

In one terminal:

```bash
curl -N "${BASE}/progress.sse?run_id=wiki-docs-example"
```

In another terminal, trigger the run (example above). You’ll see events like `init` → `plan` → `act` → `verify` → `done`.

## POST /validate

```bash
curl -s "${BASE}/validate" \
  -H 'content-type: application/json' \
  --data-binary '{"suite":"easy"}' | jq
```

## Multi-tenant: POST /users/{user_id}/chat

Requires `x-api-key`:

```bash
curl -s "${BASE}/users/demo/chat" \
  -H 'content-type: application/json' \
  -H 'x-api-key: demo-key-123' \
  --data-binary '{"message":"hello"}' | jq '{user_id, run_id, reply}'
```

## Browse / artifacts

- UI dashboard: `${BASE}/ui/`
- HTML index: `${BASE}/browse`
- JSON index (used by UI): `${BASE}/browse.json`
- Nudges HTML: `${BASE}/nudges`
- Nudges JSON: `${BASE}/nudges.json`

