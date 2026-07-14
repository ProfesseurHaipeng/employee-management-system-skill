# Architecture and Domain Model

## Default Runtime Shape

Start with a modular monolith unless an existing platform already owns service
discovery, distributed tracing, deployment, and data consistency.

```text
web/mobile/admin clients
        |
API + authentication + policy enforcement
        |
transactional application modules
        +-- relational database
        +-- transactional outbox -> jobs/notifications/webhooks
        +-- object storage for controlled documents
        +-- reporting read model / warehouse
        +-- AI provider adapter (optional)
```

Keep cross-module writes in one transaction when possible. Publish domain events
after commit through an outbox. Consumers must be idempotent and record the source
event ID.

## Core Records

Use names that fit the repository, but preserve these boundaries:

| Area | Records | Required history |
| --- | --- | --- |
| Tenant | tenant, legal_entity, location, calendar | effective configuration |
| Person | person, private_profile, emergency_contact, document | consent, access, retention |
| Employment | employee, contract, lifecycle_event | status and reason timeline |
| Organization | org_unit, job, position, assignment, reporting_line | effective-dated structure |
| Authorization | identity_link, role, permission, role_binding, data_scope | policy/version history |
| Time | clock_event, attendance_day, attendance_correction | raw source and derivation version |
| Scheduling | shift_template, shift_instance, schedule_version, shift_assignment | draft/published versions |
| Leave | leave_policy, entitlement_ledger, leave_request | policy snapshot and balance entries |
| Workflow | flow_definition, flow_version, instance, task, decision | immutable decisions |
| Communications | announcement, audience_snapshot, outbox_message, delivery_receipt | publication and delivery |
| Reporting | metric_definition, report_definition, export_job | definition version and access |
| Administration | setting_definition, setting_version, integration, job_run | actor, reason, rollback |
| Audit | audit_event, security_event | append-only, protected retention |
| AI | ai_interaction, suggestion, acceptance | metadata, policy, human decision |

Split sensitive employee fields from routinely queried directory fields. Give
documents opaque storage keys; store neither raw files nor signed URLs in audit
records.

## Effective Dating

For assignments, organization membership, policy applicability, and employment
status, store `[valid_from, valid_to)` with `valid_to` nullable. Reject overlapping
primary assignments unless explicitly allowed. Keep transaction time (`created_at`,
`updated_at`) separate from business-valid time.

Never update an old assignment to represent a transfer. Close the prior interval
and create the next interval in one transaction. Reports for historical dates must
join to the assignment valid on that date.

## Commands and Concurrency

- Require idempotency keys for clock ingestion, imports, approval decisions, announcement publication, exports, and inbound webhooks.
- Use a version/ETag on employee, schedule, leave request, workflow task, and settings mutations.
- Return a conflict with current state rather than silently applying stale edits.
- Put command, audit event, and outbox message in one transaction.
- Do not let consumers infer missing business facts from event arrival order.

## API Surface

Use versioned, scoped APIs. A representative contract includes:

```text
/employees/{id}
/employees/{id}/assignments
/organization/units
/jobs
/positions
/clock-events
/attendance-days
/attendance-corrections
/schedules/{version}
/leave-requests
/approval-tasks
/announcements
/reports/{id}/runs
/admin/settings
/admin/integrations
/operation-events
/audit-events
/ai/suggestions
/webhooks/subscriptions
```

List endpoints must accept explicit filters, stable pagination, and a bounded page
size. Authorization must scope the query before pagination and aggregation. Bulk
commands return per-item outcomes and a request ID.

## Domain Events

Events are past-tense facts with stable schemas and IDs, for example:

```text
employee.activated
employee.assignment_changed
clock_event.recorded
attendance.recalculated
schedule.published
leave_request.submitted
approval_task.decided
announcement.published
permission.changed
setting.changed
report_export.completed
```

Version event schemas. Sign outbound webhooks, timestamp them, retry with backoff,
and expose delivery status. Consumers must tolerate duplicate and delayed events.

## Multi-Tenancy

Put `tenant_id` on every tenant-owned row and include it in uniqueness constraints.
Derive tenant context from the authenticated session or trusted routing, never a
client-supplied body field alone. Enforce tenant isolation in repositories or row
security and test cross-tenant IDs explicitly.

Use separate encryption keys, storage prefixes, queue attributes, analytics
partitions, and export locations when the risk model requires stronger isolation.
