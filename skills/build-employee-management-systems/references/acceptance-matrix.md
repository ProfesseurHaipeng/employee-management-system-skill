# Acceptance Matrix

Use this as the minimum release matrix. Add jurisdiction, organization, and
integration-specific cases.

## Employee and Organization

- Create, preboard, activate, transfer, promote, suspend, separate, rehire, and archive without losing history.
- Resolve profile, manager, department, position, calendar, and permissions correctly for current and historical dates.
- Reject organization cycles, invalid effective dates, duplicate identities, and overlapping primary assignments.
- Verify restricted profile fields and documents across UI, API, search, export, cache, and audit.

## Authorization

- Test allow and explicit deny for employee, manager, HR, scheduler, publisher, analyst, auditor, and platform administrator.
- Test tenant, legal entity, org subtree, location, manager tree, self, resource state, and field scope.
- Test cross-tenant IDs, guessed IDs, bulk actions, exports, async results, signed URLs, and stale caches.
- Revoke sessions and effective access after privilege removal and separation.

## Attendance and Scheduling

- Exercise every enabled clock adapter, duplicate/replayed events, device outage, late sync, missing direction, and manual correction.
- Test UTC/local time, overnight shift, daylight-saving gap/fold, holiday, leave, break, split shift, and travel.
- Recalculate deterministically while retaining raw events and prior calculation versions.
- Validate hard constraints, soft-score explanations, locked assignments, publication concurrency, overrides, and employee notifications.

## Leave and Workflow

- Reconcile grant, reservation, consumption, release, adjustment, expiration, and reversal entries.
- Test partial days, overlapping requests, blocked dates, insufficient balance, leave spanning policy periods, and schedule conflicts.
- Test sequential/parallel stages, conditions, quorum, fallback, delegation, escalation, timeout, cancellation, and version migration.
- Deny self-approval, duplicate/stale decisions, out-of-scope candidates, and races between approval and cancellation.

## Announcements and Notifications

- Preview and publish to tenant, org, location, role, and explicit audiences.
- Test schedule, expiration, withdrawal, locale fallback, acknowledgement, preference, mandatory notice, and sensitive preview redaction.
- Test outbox crash recovery, deduplication, retries, permanent failure, provider callback replay, and delivery-state transitions.

## Reports

- Reconcile each metric against source records for current and historical dates.
- Verify grain, numerator, denominator, inclusion, dimensions, time zone, freshness, and definition version.
- Apply authorization to aggregate, chart, drilldown, saved report, scheduled report, API, and export.
- Test small-group suppression, large async exports, expiration, cancellation, and audit trail.

## Administration and Audit

- Version, preview, authorize, apply, rollback, and audit critical settings.
- Test identity-provider failure, key rotation, queue backlog, integration outage, job retry, feature flag, and retention job.
- Record successful and denied critical actions with actor, resource, outcome, reason, policy version, and correlation ID.
- Verify audit immutability, redaction, search authorization, export control, retention, legal hold, and gap alerts.

## AI and Extensions

- Redact/pseudonymize context and reject fields outside the task allowlist.
- Validate strict output schemas, tool calls, prompt-injection inputs, cross-tenant retrieval, human review, and ordinary command authorization.
- Test timeout, quota, invalid output, provider error, kill switch, fallback, model change, and cost/usage logging.
- Verify webhook signatures, timestamp windows, idempotency, replay rejection, scope, API version, rate limit, and revocation.

## Quality and Operations

- Run database migration forward/backward or documented roll-forward recovery on production-like data volume.
- Test backup restoration, point-in-time recovery, object-storage recovery, queue replay, and disaster runbooks.
- Measure list/search/report latency at expected scale and prevent unbounded queries or exports.
- Test keyboard navigation, focus, labels, contrast, responsive tables, long localized text, empty/loading/error states, and time-zone display.
- Confirm monitoring, alerts, dashboards, runbooks, ownership, rollback, and data-retention jobs before release.

## Product Workflows

- Verify role-based home surfaces for employee, manager, HR operator, platform administrator, and auditor with realistic permissions and data volume.
- Exercise lifecycle change, attendance exception, schedule publication, leave decision, announcement publication, and critical administrator change from entry point through durable receipt.
- Test scope/effective-date previews, before/after diffs, permission explanations, stale actions, idempotent retries, offline recovery, and authorized reversal.
- Verify mobile clock/schedule/leave/approval/notices, desktop administration, keyboard operation, screen-reader labels, localization expansion, and accessible chart alternatives.
