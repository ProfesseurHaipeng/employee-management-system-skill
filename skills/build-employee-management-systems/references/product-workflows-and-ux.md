# Product Workflows and Experience

Design the product around repeated jobs, permission boundaries, and exception
recovery. A module is not complete when its records exist; the authorized user
must be able to understand the current state, take the next valid action, recover
from failure, and verify what changed.

## Public Evidence and Design Implications

Observed public project evidence:

- Frappe HR describes lifecycle, mobile check-in, leave, geolocation, shifts, and reports as connected employee workflows, not isolated forms.
- A Frappe HR roster request explicitly combines shift, location, role, and a scheduling front end.
- OrangeHRM users requested roles between employee self-service and administrator, showing that coarse role presets do not fit real delegation.
- Public attendance and leave defects show how opaque background calculation and inconsistent request states make routine work hard to diagnose.
- A Camunda identity-migration defect shows that changing the identifier used for role bindings can silently remove both feature and data access.

These sources are examples, not prevalence estimates. Treat the following as
design requirements inferred from the failure modes: expose calculation status,
model stable identity bindings, preview permission migrations, preserve request
state consistency, and make scheduling constraints visible before publication.

## Role-Based Workspaces

- **Employee:** today's clock state, next shift, leave balance, active requests, unread mandatory notices, profile actions, and recent receipts.
- **Manager:** approval inbox, attendance exceptions, schedule coverage, team calendar, expiring tasks, and scoped team changes.
- **HR operator:** lifecycle queue, employee timeline, organization and position planning, policy versions, corrections, communications, and governed reports.
- **Platform administrator:** identity, role and scope policies, settings versions, integrations, jobs, feature flags, operation logs, and system health.
- **Auditor:** read-only event search, saved evidence filters, export approval, retention/hold status, and access history for the audit surface itself.

Navigation may hide actions the user can never perform, but the server remains
the authority. When a visible action is denied, explain the missing permission,
scope, state, or assurance requirement without revealing restricted data.

## Critical Journeys

### Employee Lifecycle Change

Use a draft-review-apply flow for onboarding, transfer, promotion, suspension,
separation, and rehire. Show effective date, affected assignment, manager,
department, position capacity, calendar, access changes, and downstream impacts.
Before apply, show a field-level diff and validation results. After apply, link to
the immutable lifecycle event and resulting assignment version. Reverse errors
with an authorized compensating action, never by deleting history.

### Organization and Position Planning

Pair an organization tree with a focused details pane and effective-date
timeline. Keep job definitions, positions, reporting lines, and employee
assignments visibly distinct. Detect cycles, overlapping assignments, overfilled
positions, and orphaned future assignments before activation. Bulk reorganizations
need a dry-run summary, downloadable error file, and all-or-explicit-partial
commit semantics.

### Role and Data-Scope Assignment

Use an explicit matrix for role, action, resource, organization scope, and field
scope. Provide "test as user" simulation with the policy version and explanation
used for each allow or deny. A policy change must show gained and lost access,
affected users, conflicts in separation of duties, and required step-up approval.
Identity-provider migrations must map immutable subject IDs and prove bindings in
a dry run before cutover.

### Clock and Attendance Exception

The clock surface must show server-synchronized time, selected method, location
or device status, current shift, last accepted event, and offline state. Give an
immediate receipt with a non-sensitive event reference. Queue offline punches
with visible retry status and protect against accidental duplicates.

Put missing punches, unmatched direction, outside-geofence attempts, late device
sync, and schedule mismatch into a reasoned exception queue. Corrections show raw
events, derived result, requested change, evidence, approver, and recalculation
impact while leaving source events unchanged.

### Schedule Draft and Publish

Use a stable calendar/grid with coverage by location, role, and skill. Distinguish
hard violations from preferences and show why each assignment conflicts. Keep
manual locks during regeneration. Publication requires a version diff, affected
employee count, unresolved warnings, notification plan, and confirmation. Edits
after publication create a new version and notify only affected people.

### Leave Request and Approval

Before submit, show available/projected balance, requested units, holidays,
overlapping requests, schedule impact, required evidence, approval path, and
expected response time. The requester sees a timeline with current owner and may
cancel only when state and policy permit.

The approver inbox prioritizes due and escalated work, supports delegation, and
keeps comments separate from the immutable decision. Disable stale actions after
another actor decides. A missing approver must route to a configured fallback and
surface an operational alert.

### Announcement Publish

Use draft, review, schedule, publish, withdraw, and expire states. Preview every
channel and locale, resolve the target audience, show recipient counts and
exclusions, and require acknowledgement settings before the publish command.
After publication, show outbox, delivery, failure, and acknowledgement counts.
Withdrawal records a reason and sends a correction only when policy calls for it.

### Reports and Administrator Changes

Every dashboard exposes period, time zone, scope, freshness, definition, and a
table alternative. Keep filters across drilldown and export, and explain when a
dimension is suppressed for privacy. Critical settings and permission changes use
draft, validation, diff, impact preview, step-up authorization, apply, receipt,
and roll-forward recovery. Operation logs support diagnosis; security audit stays
separately authorized and read-only.

## Interaction and Accessibility Rules

- Preserve filters, sort, pagination, and selected time range in shareable URLs.
- Keep primary actions stable in size and position across loading and error states.
- Use tables for comparison, trees for organization, calendars for schedules, timelines for history, and queues for approvals/exceptions.
- Put bulk-selection count and full action scope next to the confirmation control.
- Never encode state only by color; pair charts with values and all icons with accessible names.
- Support keyboard operation, focus restoration, long localized text, reduced motion, and zoom without clipped controls.
- On mobile, prioritize clocking, schedule, leave, approval, notices, and receipts; move dense policy administration to responsive desktop surfaces.
- Test empty, loading, partial, stale, offline, permission-denied, conflict, provider-failure, and success states for each critical journey.

## Product Acceptance

A critical journey passes only when:

1. the correct role can find its entry point without seeing restricted content;
2. current state, scope, effective date, and next valid actions are explicit;
3. validation and policy conflicts are explained before a high-impact command;
4. retries are idempotent and stale or duplicate commands fail visibly;
5. failures have a recovery route that does not require hidden database edits;
6. success produces a durable receipt, history entry, or audit reference;
7. mobile, keyboard, screen-reader, localization, and large-data states are exercised where applicable.
