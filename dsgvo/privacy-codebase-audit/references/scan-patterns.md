# Static-Scan Pattern Catalog

Ready-to-run patterns for the evidence phase of a codebase data-flow audit. Each block gives the command, what a match means for the DSGVO/TDDDG analysis, and how to triage it. Adapt paths and languages to the stack; the classes of evidence stay the same.

## Tool rules (read first)

- `grep --include` takes **one glob per flag** and does **not** expand `{a,b}` brace sets — `--include='*.{ts,tsx}'` matches nothing, silently. Use one `--include` per extension, or ripgrep, which supports brace sets (`rg -g '*.{ts,tsx}'`).
- Always exclude build and vendor output: `--exclude-dir=node_modules --exclude-dir=dist --exclude-dir=build --exclude-dir=.next --exclude-dir=.astro` (grep) or `-g '!node_modules' -g '!dist'` (rg).
- A missing match is evidence of nothing: tag managers, dynamic `import()`, `<script is:inline>` blocks and runtime-injected tags escape static search. Note the coverage limit with the result.
- Record what you ran (command, directory, date) so the scan is reproducible.

## 1. Dependency manifests — which processors are even installed

```bash
# JavaScript / TypeScript (classify by class: analytics, tracking, AI, mail, payment, CRM, captcha, fonts, auth, DB)
grep -nE '"(@?[a-z0-9._/-]*(analytics|gtag|gtm|posthog|sentry|clarity|hotjar|matomo|plausible|openai|anthropic|mistral|groq|resend|nodemailer|sendgrid|postmark|mailgun|brevo|stripe|paypal|mollie|hubspot|pipedrive|recaptcha|hcaptcha|turnstile|supabase|prisma|drizzle|firebase|auth|sendgrid)[a-z0-9._/-]*)"' package.json

# Python, PHP, Ruby, Go — same idea, one line per ecosystem
grep -nEi 'sentry|openai|anthropic|stripe|sendgrid|mailgun|supabase|firebase|hubspot|boto3|posthog' requirements.txt pyproject.toml composer.json Gemfile go.mod 2>/dev/null
```

**Meaning.** Each installed SDK is a *potential* recipient of personal data and a candidate for an AVV (Art. 28 Abs. 3 DSGVO) and a Datenschutzerklärung module. The manifest proves presence, not use — confirm with the code scan where the SDK is initialised and what it receives.

## 2. Third-party origins and tags — what the client can contact

```bash
# rg version (brace sets work here)
rg -n -i 'googletagmanager|google-analytics|gtag\(|fonts\.googleapis|fonts\.gstatic|gstatic|googleapis|recaptcha|hcaptcha|challenges\.cloudflare|facebook\.net|connect\.facebook|linkedin\.com|tiktok|hotjar|clarity\.ms|matomo|plausible|posthog|sentry\.io|calendly|youtube(-nocookie)?\.com|vimeo|typekit|fontawesome|cdnjs|jsdelivr|unpkg|usercentrics|cookiebot|consentmanager|js\.stripe\.com|paypal\.com|maps\.google|preconnect|dns-prefetch' \
  -g '*.{ts,tsx,js,jsx,mjs,html,astro,vue,svelte,php,css,scss,mdx}' -g '!node_modules' -g '!dist' -g '!build' .

# grep equivalent — one --include per extension, no braces
grep -rnEi 'googletagmanager|google-analytics|gtag\(|fonts\.googleapis|sentry\.io|youtube(-nocookie)?\.com|js\.stripe\.com|preconnect|dns-prefetch' \
  --include='*.ts' --include='*.tsx' --include='*.js' --include='*.html' --include='*.astro' --include='*.vue' --include='*.php' --include='*.css' \
  --exclude-dir=node_modules --exclude-dir=dist --exclude-dir=build .
```

**Meaning.** Loading a third-party script or iframe transfers at least IP address, User-Agent and Referrer before any processing decision. If the load is not gated behind an Einwilligung, this is a finding under § 25 TDDDG (device access where cookies/storage are involved) and Art. 6 Abs. 1 DSGVO (the transfer itself). `preconnect`/`dns-prefetch` to a foreign origin is already a connection. Fonts and CDN assets: self-hosting is the practical fix (see the Google Fonts case law, LG München I, 3 O 17493/20).

## 3. Device storage and identifiers — § 25 TDDDG territory

```bash
rg -n 'localStorage|sessionStorage|document\.cookie|cookies\(\)|setCookie|Set-Cookie|indexedDB|fingerprint|navigator\.(hardwareConcurrency|deviceMemory)|canvas\.toDataURL' \
  -g '*.{ts,tsx,js,jsx,astro,vue,svelte}' -g '!node_modules' .

# What exactly is written? Show context around each write
rg -n 'localStorage\.setItem|sessionStorage\.setItem|Cookies\.set|document\.cookie\s*=' -g '*.{ts,js}' -A2 -g '!node_modules' .
```

**Meaning.** Every write or read on the end device needs consent under § 25 Abs. 1 TDDDG unless strictly necessary for the service requested (§ 25 Abs. 2 TDDDG — session/CSRF cookies, a consent cookie itself, load balancing). Fingerprinting attributes are personal data even without cookies. For each match classify: essential (justify it), consent-required (gate it), or unjustified (finding).

## 4. Server-side PII egress — where data leaves the application

```bash
# Recipients: mailers, webhooks, automation, CRM, AI APIs, alert channels, payment
rg -n -i 'resend|nodemailer|sendgrid|postmark|mailgun|brevo|webhook|zapier|make\.com|n8n|slack\.com/api|hooks\.slack|discord|telegram|openai|anthropic|generativelanguage|mistral|groq|replicate|hubspot|pipedrive|stripe|paypal|mollie|twilio' \
  -g '*.{ts,js,mjs,py,php,rb}' -g '!node_modules' app src pages server api lib functions 2>/dev/null

# PII in logs — bodies, payloads, error handlers
rg -n 'console\.(log|error|warn|info)\(.*(body|payload|email|name|user|req\.)|logger\.(info|debug)\(.*(body|payload)' \
  -g '*.{ts,js,py,php}' -g '!node_modules' .

# PII-bearing handlers: what receives personal data at all
rg -n 'req\.body|request\.json\(\)|formData|\$_POST|request\.form' -g '*.{ts,tsx,js,py,php}' -g '!node_modules' -l .
```

**Meaning.** Each match names a recipient or a logging path. The recipient needs a role classification (Auftragsverarbeiter Art. 28, gemeinsam Verantwortlicher Art. 26, eigener Verantwortlicher), an AVV where it is a processor, disclosure in the Datenschutzerklärung (Art. 13 DSGVO), and — if non-EEA — a transfer mechanism (Art. 44-46 DSGVO). PII in logs is a finding under Art. 5 Abs. 1 lit. f and Art. 32 DSGVO: logs are stores with their own retention, access and transfer questions. An alert channel like a Slack or Telegram bot receiving names and message content is a full recipient, not a debugging aid.

## 5. Config, env and CI — regions, secrets, build-time leaks

```bash
# Which config files exist at all
ls -1 next.config.* vercel.json netlify.toml wrangler.toml astro.config.* nuxt.config.* svelte.config.* angular.json middleware.* supabase/config.toml docker-compose*.yml 2>/dev/null

# Env key NAMES related to third-party services — names only, never values
grep -hoE '^[A-Z_]*(GA|GTM|ANALYTICS|SENTRY|OPENAI|ANTHROPIC|RESEND|SUPABASE|STRIPE|PAYPAL|RECAPTCHA|TURNSTILE|HUBSPOT|MAILCHIMP|BREVO)[A-Z_]*=' .env* 2>/dev/null | sort -u

# CI: accidental dumps of secrets or env into build logs
rg -n 'printenv|echo.*(TOKEN|SECRET|KEY)|curl.*-H "Authorization|secrets\.' .github/workflows .gitlab-ci.yml 2>/dev/null
```

**Meaning.** Region config decides where processing happens (function regions, database regions, backup regions, edge placement) and therefore whether a Drittlandtransfer occurs. Env key names show which services run server-side even when the SDK scan missed them. CI findings are Art. 32 DSGVO issues (secrets in build logs, committed `.env` files) and often reveal undocumented recipients. **Never copy a secret value into a report, a chat answer or an evidence file — record the key name and the file only.**

## 6. Retention and deletion hooks — Art. 5 Abs. 1 lit. e DSGVO

```bash
rg -n 'cron|schedule\(|pg_cron|ttl|expire(s|At)?|retention|older_than|deleteMany|DELETE FROM|onDelete|softDelete|deleted_at' \
  -g '*.{ts,js,sql,prisma,py,php}' -g '!node_modules' .
```

**Meaning.** Matches are candidates for the deletion concept, not proof of one. A cron that purges the contact table does not touch provider-side copies, logs or backups — map every hop before claiming a retention period is implemented.

## Evidence-record format

Number every piece of evidence as you collect it (E-01, E-02, …, stable order = order of collection). One record per entry:

```text
E-07 | 2026-10-30 | static-scan (rg, command as run)
Location:   app/api/contact/route.ts:12
Excerpt:    await resend.emails.send({ to: "info@…", text: body.message })
Proves:     contact-form content is forwarded to the mail provider (Resend)
Not shown:  provider region, retention at the provider — needs provider docs / client statement
Evidence level: observed (code) — provider facts derived
Norms:      Art. 6 Abs. 1 lit. b/f DSGVO; Art. 28 DSGVO (AVV); Art. 13 DSGVO (disclosure)
```

Rules for the register:

- Location is `file:line` or the exact scan/JSON entry; excerpts stay short and contain no secrets and no real personal data.
- Separate **proves** from **not shown** — the difference between observed and derived lives here.
- Client statements and interview answers are evidence too, with source and date (`client statement, e-mail 2026-10-30`), and never upgraded to observed.
- Every finding in the report cites its E-IDs; every E-ID is used or explicitly marked as background.