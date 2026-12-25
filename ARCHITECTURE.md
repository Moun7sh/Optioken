# Architecture

```text
Description -> FastAPI /parse -> reserve UTC quota -> Luna JSON -> Intake schema
                                                                     |
Manual inputs <---------------- editable browser draft <-------------+
   | confirm
   v
POST /reports -> Work validation -> pricing engine -> SQLite snapshot
                                                      |         |
                                                 /r/{id}   /image/{id}
                                                      |
                                     /lead/{id} -> private leads -> Resend
```

FastAPI provides runtime schemas and Python typing. Server rendering gives crawlers the same totals as humans. Vanilla JS keeps deployment to a single service. SQLite serializes conditional increments, including concurrent requests. One persistent volume is required.

AI attempts consume a slot before dispatch even on failure. A dedicated key permits only the configured Luna call through this process. Assume at most 15,000 input tokens (1,800 Unicode characters plus the fixed schema and overhead) and 1,800 output. Even using double short prices, 100 attempts cost at most 100 × (15000 × 0.20 + 1800 × 1) / 1M = $0.48 per UTC day. Recheck before changing rates or model. Use a provider-side cap where available. No retries. HTTP timeout is 12 seconds per operation. On error use the manual form. AI and lead requests each allow 12 per IP per hour, reports 90. Limit payloads at the proxy to 16 KB as well.

Each candidate uses list price, then batch where supported, then an assumed one write per nine hits on the synchronous remainder. A separate 25% routing pilot competes with the best full switch. The chart reconciles to net savings. The fictional commitment is separately priced to avoid assuming a contract. No workloads are executed.

At 10,000 reports/day move snapshots and quotas to shared Postgres, use atomic reservations across replicas, expire IP buckets, queue idempotent email jobs and cache public images. Measure peak writes and tail latency before scaling workers. Add report deletion and contact retention rules before broad distribution.
