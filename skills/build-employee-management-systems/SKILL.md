---
name: build-employee-management-systems
description: Design, build, extend, review, and repair secure employee management and HRIS applications with employee lifecycle records, organization departments and positions, fine-grained role and data-scope authorization, attendance and clock events, shift scheduling, configurable leave approvals, announcements and notifications, dashboards and reports, administrator settings, operation logs, security audit, AI API integration, and extension APIs. Use for greenfield or existing backend, web, mobile, database, API, admin-portal, workflow, reporting, and integration work involving employee-management or workforce-management systems.
---

# Build Employee Management Systems

Build a traceable employee system whose history, authorization decisions, time
calculations, and approvals can be explained after the fact. Keep the core
vendor-neutral and adapt implementation details to the repository in front of
you.

## Establish the Contract

Before implementation, record:

- organization and tenant boundaries, legal entities, locations, departments, and expected employee count;
- jurisdictions, working calendars, time zones, daylight-saving behavior, retention rules, and required consent;
- employee types and lifecycle states, reporting lines, jobs, positions, and effective-date rules;
- allowed clock methods, scheduling constraints, leave policies, approval routing, notification channels, and delivery expectations;
- identity provider, administrator separation of duties, sensitive fields, report audiences, AI providers, and integration ownership.

Do not invent employment-law rules. Make policy inputs configurable and require
the user to identify the applicable jurisdiction before encoding legal limits.

## Runtime: Python 3.10+ Requirements

- Use Python 3.10 or newer for the bundled foundation-pack scripts; they require only the Python standard library.
- Choose application, database, queue, identity, reporting, and frontend runtimes from the existing repository or the user's deployment constraints; the Skill itself does not require a specific framework.
- Treat attendance devices, notification providers, scheduling solvers, workflow engines, analytics stores, and AI APIs as optional adapters. Core employee, authorization, leave, and audit workflows must remain testable without live third-party services.

## Choose the Architecture

- Preserve an existing repository's framework, identity, database, migration, API, queue, testing, and UI patterns when they are sound.
- For a new system, default to a modular monolith with one transactional database, background jobs, a notification outbox, object storage, and a reporting read model.
- Separate modules by contract: workforce, organization, authorization, time, scheduling, leave/workflow, communications, reporting, administration, audit, AI, and integrations.
- Keep raw facts immutable where possible. Derive attendance, balances, dashboards, and recommendations from source events using versioned rules.
- Store timestamps in UTC plus the source time zone and local date needed for policy calculations. Never infer a shift only from a server-local date.
- Use optimistic concurrency, idempotency keys, and transactional outbox records for commands that can be retried.

Read `references/architecture-and-domain-model.md` before creating schemas or
service boundaries.

## Execute the Build

1. Inventory the existing application, schema, identity provider, authorization path, jobs, integrations, audit logs, and tests.
2. Write module acceptance criteria and generate a foundation pack with `scripts/generate_foundation_pack.py` when requirements are not already explicit.
3. Define the employee, manager, HR, administrator, and auditor task flows in `references/product-workflows-and-ux.md`; include permission-aware entry points, exceptions, recovery, confirmation, and audit receipts.
4. Model employees, assignments, organization, time events, schedules, leave ledgers, workflow versions, notifications, settings versions, and audit events before building screens.
5. Implement authorization at the service/query boundary. Add role, action, resource, tenant, organization scope, relationship scope, and field-level restrictions.
6. Build employee lifecycle and organization management before time and approval modules so every event resolves to a valid employee and assignment at that effective time.
7. Build clock ingestion as an idempotent event pipeline, then calculate attendance and schedule variance from published schedule versions.
8. Build versioned approval definitions and snapshot each running request. Add delegation, escalation, separation of duties, comments, and immutable decisions.
9. Deliver announcements and workflow notifications through an outbox with targeting, scheduling, retries, receipts, and channel preferences.
10. Build reports from governed metric definitions and scoped read models. Apply the same authorization to dashboards, drilldowns, exports, and scheduled reports.
11. Add administrator settings, system jobs, integration health, operation logs, and a separately protected security-audit view.
12. Add AI only behind a server-side adapter with redaction, structured outputs, human review, budget controls, and an off switch.
13. Validate migrations, policy tests, time edge cases, workflow races, notification retries, report reconciliation, audit completeness, accessibility, and recovery before release.

## Enforce Module Invariants

- **Employee lifecycle:** use stable employee IDs and effective-dated assignments. Model preboarding, active, suspended, separated, and archived states without deleting history. Isolate highly sensitive identity, contact, compensation, health, and document fields.
- **Departments and positions:** model the organization tree separately from jobs, positions, reporting assignments, and headcount capacity. Reject organization cycles and overlapping primary assignments.
- **Roles and permissions:** deny by default. Treat authentication, role membership, data scope, field visibility, and approval eligibility as separate checks. Enforce them on the server and test explicit denials.
- **Attendance and clocking:** retain immutable source events with device/source, confidence, time zone, idempotency key, and correction lineage. Never rewrite a raw punch to make a report look correct.
- **Scheduling:** distinguish hard constraints from preferences. Generate drafts, explain violations, require authorized publication, and preserve each published version.
- **Leave and approvals:** maintain leave entitlements and consumption as a ledger. Snapshot policy and approval-flow versions; prevent self-approval and duplicate decisions.
- **Announcements:** support draft, scheduled, published, withdrawn, targeted audiences, acknowledgement requirements, and delivery status. Publishing is an audited command.
- **Reports:** define owner, grain, numerator, denominator, inclusion rules, time zone, freshness, and permitted dimensions for every metric. Audit sensitive exports.
- **Administrator backend:** separate business administration from platform administration and audit review. Version settings, require step-up authentication for critical changes, and show job/integration health.

Read the module-specific references before changing the corresponding area:

- `references/employee-and-organization.md`
- `references/authorization-security-and-audit.md`
- `references/attendance-and-scheduling.md`
- `references/approvals-and-notifications.md`
- `references/reporting-admin-ai-and-extensions.md`
- `references/product-workflows-and-ux.md`

## Build the Product Surfaces

- Employee self-service: profile, current assignment, schedule, clock status, attendance, balances, requests, announcements, and notification preferences.
- Manager workspace: scoped team directory, attendance exceptions, schedule drafts, approval inbox, team calendar, and governed metrics.
- HR workspace: lifecycle actions, organization and position planning, policies, corrections, workflow design, communications, and reporting.
- Administrator backend: identity/roles, scope policies, system settings, integrations, background jobs, feature flags, operation logs, audit search, retention, and export controls.

Use dense, work-focused tables, trees, timelines, calendars, queues, and
drilldowns. Preserve filters in URLs, support bulk actions with preview and
confirmation, expose empty/error/loading states, and make every destructive or
high-impact action show its scope before execution.

## Integrate AI Safely

Use AI for drafts, summaries, semantic search, anomaly explanations, report-query
planning, and schedule suggestions. Do not let it make final decisions about
hiring, discipline, performance ratings, leave approval, compensation,
termination, or attendance penalties.

Keep provider keys server-side. Send the minimum fields, use opaque employee
identifiers, require strict schemas/tool definitions, validate every tool call,
and require a human to accept mutations. For OpenAI Responses API integrations,
use `store: false` when retention is not required and confirm current provider
data controls. Read `references/reporting-admin-ai-and-extensions.md` before
adding AI endpoints.

## Validate the Delivery

Run the reusable planning checks:

```bash
python3 scripts/generate_foundation_pack.py /path/to/planning --name "People Operations"
python3 scripts/validate_foundation_pack.py /path/to/planning
python3 scripts/validate_foundation_pack.py /path/to/planning --json
```

Then run repository-native unit, integration, migration, authorization, queue,
API, browser, and accessibility tests. Use `references/acceptance-matrix.md` to
cover lifecycle history, permission denials, time zones, overnight shifts,
duplicate punches, corrections, schedule conflicts, approval races, notification
retries, metric reconciliation, export scope, settings rollback, and audit
integrity.

## Guardrails

- Never expose API keys, passwords, tokens, identity documents, health data, bank data, precise location history, biometric templates, or private employee records in code, fixtures, prompts, logs, screenshots, or public repositories.
- Do not use browser-only authorization, hidden buttons, or report filters as security controls.
- Do not silently alter historical employee, attendance, schedule, leave, approval, setting, or audit records.
- Do not add biometric or continuous location tracking without explicit necessity, consent, retention, access, and deletion policies.
- Do not label optimization or AI output as fair without defined constraints, measurable checks, and human review.
- Do not claim compliance from generic architecture; verify the deployment jurisdiction, policies, configuration, and operational controls.

## Resources

- `scripts/generate_foundation_pack.py`: generate a requirements blueprint, permission matrix, audit catalog, approval example, and report catalog.
- `scripts/validate_foundation_pack.py`: validate pack completeness and high-risk invariants without third-party packages.
- `references/architecture-and-domain-model.md`: service boundaries, schema, time, concurrency, APIs, and events.
- `references/employee-and-organization.md`: employee lifecycle, profiles, organization, jobs, positions, and history.
- `references/authorization-security-and-audit.md`: scoped RBAC/ABAC, sensitive data, administrator controls, operation logs, and audit.
- `references/attendance-and-scheduling.md`: clock adapters, attendance derivation, corrections, constraints, and schedule publication.
- `references/approvals-and-notifications.md`: versioned approval flows, leave ledger, tasks, announcements, outbox, and delivery.
- `references/reporting-admin-ai-and-extensions.md`: metrics, dashboards, exports, administration, AI adapters, APIs, webhooks, and plugins.
- `references/product-workflows-and-ux.md`: role-based workspaces, critical user journeys, exception recovery, responsive behavior, and UX acceptance rules.
- `references/acceptance-matrix.md`: minimum end-to-end, security, time, workflow, reporting, and recovery tests.
- `references/acknowledgements.md`: public sources, original authors, revisions, and licenses that informed this independent workflow.
