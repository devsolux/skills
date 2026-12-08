# Review checklist

Use this checklist when a changed contract connects multiple components.

| Surface | Evidence to collect |
| --- | --- |
| Entry points | Call sites, inputs, caller assumptions, and current error behavior |
| Data | Existing rows and fixtures, null or missing values, partial writes, and rollback |
| Concurrency | Ownership of locks and transactions, retries, deduplication, and visible partial state |
| Authorization | Server-side check at the boundary, failure behavior, and defensive regression test |
| Deployment | Minimum supported versions, migration order, and behavior across mixed versions |

When a claim depends on execution, record a relevant existing test or trace. A
diff alone can also establish a precise divergence from a documented contract.
