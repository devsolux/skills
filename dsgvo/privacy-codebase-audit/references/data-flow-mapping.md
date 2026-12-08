# Data-Flow Mapping — From Code and Infrastructure to the VVT

Method for building a data-flow map from a codebase plus its infrastructure configuration. The map is the audit's central artefact: it feeds the VVT (Art. 30 DSGVO), the DPIA screening (Art. 35 DSGVO) and the Datenschutzerklärung (Art. 13 DSGVO). Build it from evidence (scan results, code locations, config), not from architecture slides.

## 1. What a flow record contains

Every flow is one path personal data takes, from collection to final deletion. Record these seven fields per flow:

| Field | Question | Evidence source |
|---|---|---|
| Data categories | What is collected? Any Art. 9 data (health, biometrics, …)? Hidden fields (UTM, `gclid`, referrer)? | Form fields in code, DB schema, API payloads |
| Entry point (source) | Where does it enter? Form, API route, webhook, file upload, auth flow, URL parameter? | Handlers (`req.body`, `formData`, `request.json()`) |
| Stores | Where does it sit along the way? Database, object storage, logs, caches, backups, staging copies? | DB client calls, config, logging calls |
| Recipients | Who receives it, and in which role — Auftragsverarbeiter (Art. 28 DSGVO), gemeinsam Verantwortlicher (Art. 26 DSGVO), eigener Verantwortlicher? | SDK calls, mailers, webhooks, provider list |
| Transfers | Which country per recipient and hop? What mechanism (Art. 45 adequacy, Art. 46 Garantien, Art. 49)? | Region config, provider documentation, AVV |
| Retention | How long per hop? What deletion mechanism exists in code? | Cron/TTL code, provider terms, client statement |
| Legal basis | Art. 6 DSGVO basis per purpose; § 25 TDDDG for any device access | Purpose analysis + client confirmation |

## 2. Hop-by-hop tracing

Trace each pipeline through the system layers; the layer determines which questions to ask:

1. **Browser** — third-party loads before consent, device storage, form fields (incl. hidden ones), client SDKs with their own requests, URL parameters carrying personal data (they land in server logs and referrers).
2. **Edge / middleware / CDN** — where does it run geographically? What cookies or headers does it set? WAF/bot protection with fingerprints? CDN logs and log drains (each drain target is another recipient)?
3. **API routes / server actions** — what does each handler store, forward and log? Error tracking with request bodies? Region of serverless functions and background jobs?
4. **Database / storage** — provider and region, encryption at rest, backup region (a backup outside the EEA is a transfer), access control, staging with production data.
5. **Third parties (server-side)** — transactional mail, AI APIs, CRM/booking, automation/webhooks, payment (usually an independent controller for the payment itself), consent-protocol storage at the CMP provider.
6. **Observability, ops, CI** — error tracking (scrubbing, region, retention), application and CDN logs, server-side analytics, build logs and preview deployments.
7. **People and processes** — who has access (dashboards, mailboxes, admin panels)? Who answers a Betroffenenrechte request (Art. 15-22 DSGVO) within one month — and can they find the data in every hop? Deletion on contract end or account deletion: does it reach all hops?

A contact form is the standard example: one field set, but the pipeline typically hits the database, a mail API, the mailbox provider, error tracking and server logs — five recipients, each needing AVV, disclosure and possibly a transfer mechanism.

## 3. Notation example

One line per flow keeps the map readable in reports and reviews:

```text
F-03 | entry: POST /api/contact (form: name, email, message, hidden utm_source)
     | store: db eu-central-1, table contact_requests (delete job: 6 months)
     | recipients: mail API (US — SCC 2021/914 Mod. 2 + TIA), mailbox host (EU, AVV),
     |             error tracking (EU, AVV, body scrubbing on)
     | logs: reverse proxy 7 days (IP), app log 30 days (no bodies)
     | basis: Art. 6 Abs. 1 lit. b/f DSGVO (inquiry handling) | device access: none
     | evidence: E-04, E-07, E-11 | flows into: VVT Nr. 2, DSE module "Kontaktaufnahme"
```

Conventions: `entry` = ingress point, `store` = where it rests + retention, `recipients` = role + country + mechanism, `basis` = legal basis per purpose, `evidence` = E-IDs. Mark Art. 9 data inline (`data: … [ART. 9]`).

## 4. Mapping table template

The same content as the report's data-flow overview (one row per flow):

| Flow | Data categories | Entry point | Store + retention | Recipient (role) | Country + mechanism | Legal basis | Evidence |
|---|---|---|---|---|---|---|---|
| F-01 | IP, URL, timestamp, User-Agent | any request | proxy logs, 7 days | hoster (Auftragsverarbeiter) | [LAND] / [MECHANISMUS] | Art. 6 Abs. 1 lit. f | E-01 |
| F-02 | name, email, message [ART. 9 prüfen] | contact form | db [REGION], 6 months | mail API (Auftragsverarbeiter), mailbox host | [LAND] / [MECHANISMUS] | Art. 6 Abs. 1 lit. b | E-04, E-07 |
| F-03 | pseudonymous ID, page URLs | page load, gated | analytics provider, [X] days | analytics (Auftragsverarbeiter) | [LAND] / [MECHANISMUS] | Art. 6 Abs. 1 lit. a + § 25 TDDDG | E-09 |

Fill every `[PLATZHALTER]`-style gap with either evidence or the explicit note "client statement pending" — an empty cell hides a finding.

## 5. Completeness checks

Before freezing the map, cross-check:

- **Ingress list vs. handler list** — every route/form/webhook that accepts input appears as a flow (grep the handler patterns from the scan catalog).
- **Store list vs. retention list** — every store named in a flow has a deletion mechanism or an explicit finding for its absence.
- **Recipient list vs. contract list** — every recipient has a role classification and an AVV/Art. 26 agreement status; "unknown" is an open question, not a status.
- **Transfers vs. reality** — an EU region selection does not answer where support access, parent-company access, backups and log aggregation happen; check the AVV and provider docs before writing "no third-country transfer".
- **Hidden data** — URL parameters, analytics event payloads, file uploads (EXIF metadata), and error tracker payloads often carry data nobody listed.

## 6. How the map feeds the deliverables

- **VVT (Art. 30 DSGVO)** — one Verarbeitungstätigkeit per flow (or per coherent group of flows sharing purpose and recipients): purpose (Art. 30 Abs. 1 lit. b), categories of Betroffene(r) and data (lit. c), recipients (lit. d), Drittlandtransfer incl. Garantien (lit. e), Löschfristen (lit. f), TOM summary (lit. g). See the VVT template `assets/vvt-vorlage.md` that ships with this skill.
- **DPIA screening (Art. 35 DSGVO)** — flows with Art. 9 data, systematic monitoring, scoring/profiling, large-scale processing or new technology (AI features) are candidates; the map supplies the "systematic description" of Art. 35 Abs. 7 DSGVO.
- **Datenschutzerklärung (Art. 13/14 DSGVO)** — every recipient and every third-country transfer in the map must appear in the disclosure; a recipient in the map but not in the Datenschutzerklärung is a transparency finding.
- **Remediation plan** — flows without legal basis, without AVV, without retention or without transfer mechanism become findings with severity and effort.

## 7. Maintenance

Re-map on trigger: new dependency or vendor, new form or API endpoint, provider region change, new data category, contract end with a provider. Diff the new map against the old one — additions feed the VVT update and re-check what the change means for disclosure and consent. Review the whole map at least annually (Art. 5 Abs. 2 DSGVO accountability).