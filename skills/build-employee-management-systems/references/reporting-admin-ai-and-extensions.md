# Reporting, Administration, AI, and Extensions

## Governed Metrics

Give every dashboard value a metric definition:

```text
id, name, owner, business question, grain, source facts, numerator,
denominator, filters, dimensions, time zone, effective-date behavior,
freshness SLA, data classification, allowed audiences, version
```

Do not calculate the same concept independently in several widgets. Build a
semantic/reporting layer or shared query definitions and reconcile them to source
transactions. Historical headcount must use employment and assignment validity at
the period boundary, not today's employee profile.

Representative metrics include active headcount, joins, separations, internal
movement, vacancy, scheduled/actual hours, attendance exceptions, leave balance
and usage, approval cycle time, schedule coverage, notification delivery, and
administrative/security events. Payroll, performance, diversity, and predictive
metrics require separately confirmed scope and governance.

## Dashboard and Report Behavior

- Show definition, period, time zone, filters, freshness, and last successful refresh.
- Make charts accessible and pair them with values or tables.
- Preserve drilldown authorization; aggregate access does not imply row access.
- Suppress or coarsen small groups where re-identification is a risk.
- Version saved reports and scheduled deliveries.
- Queue large exports, scan output, encrypt at rest, expire links, and audit access.
- Reconcile totals across dashboard, drilldown, CSV, and API for the same definition.

Use column allowlists and parameterized queries. Do not execute model-generated SQL
directly against production or expose arbitrary table browsing to report users.

## Administrator Backend

Organize the administrator surface around repeated work:

```text
Identity and access
Organization and policy
Attendance and scheduling rules
Approval-flow versions
Notification providers and templates
Reports, exports, and retention
Integrations, webhooks, and API clients
Background jobs and system health
Feature flags and AI providers
Operation logs
Security and audit
```

Use searchable tables, policy matrices, tree views, diff previews, version
timelines, job queues, and health indicators. Require reason, confirmation, and
step-up authentication for critical changes. Support rollback by creating a new
settings version; never delete the intervening history.

Operation-log screens may expose error details to operators after redaction.
Audit screens require separate permission, immutable filters, export controls,
and monitoring of who searched or exported the audit trail.

## AI Provider Adapter

Keep AI behind a provider-neutral server interface:

```text
generate_structured(task, schema, minimized_context, policy) -> suggestion
```

Safe initial tasks include announcement drafts, job-description drafts, policy
FAQ retrieval, request summaries, explanation of attendance anomalies, suggested
report dimensions, and schedule-draft explanations. Treat every output as
untrusted content.

Controls:

- store provider credentials in a server-side secret manager;
- allowlist tasks, models, tools, schemas, data fields, and calling roles;
- redact or pseudonymize employee identifiers and omit unnecessary private data;
- require schema validation, tool argument validation, and normal service authorization;
- set time, token, cost, rate, concurrency, and retry limits plus a circuit breaker;
- record provider, model, task, request ID, policy version, token/cost metadata, outcome, and human acceptance without copying sensitive prompt/output text into audit;
- expose a kill switch and deterministic non-AI fallback;
- evaluate quality, unsafe disclosure, hallucination, bias, prompt injection, and cross-tenant leakage before enabling a task.

For an OpenAI Responses API implementation, use strict function/tool schemas,
set `additionalProperties: false`, validate required/nullable fields, and use
`store: false` when application-state retention is not needed. Verify current
model, endpoint, retention, region, and zero-data-retention eligibility in the
official documentation before deployment.

AI may prepare a mutation, but the ordinary command handler must reauthorize,
validate, show a human-readable preview, obtain required approval, and write the
audit event. Never give a model direct database, identity-provider, payroll, or
unbounded export access.

## Extension Contracts

Provide versioned REST/OpenAPI endpoints, signed webhooks, import/export contracts,
and provider adapters. Use scoped service accounts with expiration and rotation.
Record API client, scopes, tenant, rate limit, last use, and revocation.

Extension points can include:

- identity provisioning and SSO;
- attendance devices and clock sources;
- calendars, holidays, and scheduling solvers;
- workflow resolvers and notification channels;
- object storage, analytics sinks, and report delivery;
- AI providers and retrieval sources.

Validate plugin configuration against a schema. Run extensions out of process
when they need broad privileges or third-party code. Sign outbound events, verify
inbound signatures and timestamps, prevent replay, and expose per-delivery status.

## Minimum Tests

- each metric reconciles with source facts and effective-dated history;
- authorization applies before aggregate, drilldown, cache, schedule, and export;
- small-group and restricted-field controls survive filters and alternate formats;
- setting updates show diffs and rollback creates a new version;
- failed jobs and integrations surface health without revealing secrets;
- AI requests contain only allowlisted fields and cannot bypass command authorization;
- malformed/extra AI tool fields fail closed;
- provider outage, timeout, quota, and kill-switch paths retain core functionality;
- webhook duplicates, stale signatures, and revoked API clients are rejected.
