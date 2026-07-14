# Approvals and Notifications

## Leave Ledger

Represent entitlements as ledger entries rather than a mutable balance:

```text
grant, carryover, adjustment, reservation, consumption, release, expiration
```

Each entry records policy/version, effective date, units, source request, actor,
and reversal link. Calculate balances at a date from valid entries. Submitting a
request may reserve units; rejection/cancellation releases them; final approval
consumes them according to policy.

Validate employee eligibility, date range, partial-day units, calendar, overlap,
balance, blocked periods, attachments, notice, and schedule impact. Keep medical
or other sensitive evidence in separately restricted storage.

## Versioned Approval Definitions

Model a flow as an acyclic, versioned definition containing:

- trigger and request type;
- ordered or parallel stages;
- candidate users/groups resolved from employee, department, manager, role, or expression;
- conditions over an allowlisted request context;
- required decisions, quorum, deadlines, escalation, delegation, and fallback;
- self-approval and separation-of-duties rules;
- terminal outcomes and side effects.

Validate definitions before activation: reachable terminal states, no cycles,
known variables, bounded stages, valid fallback approver, and no stage that can
resolve to an empty candidate set without escalation.

Snapshot the active flow version and relevant policy inputs when a request starts.
Do not mutate in-flight instances when a designer edits the template. Migration
between versions is an explicit, audited administrative command.

## Approval Tasks

Tasks have candidate scope, assignee, state, due time, delegation chain, and
optimistic version. Claiming, approving, rejecting, requesting changes,
delegating, escalating, cancelling, and timing out are commands with idempotency
keys.

Re-evaluate authorization at decision time. A notification link is not authority.
Prevent the requester from approving their own request unless a documented policy
explicitly allows it. Store comments and evidence with field-level access.

Concurrent decisions must produce one deterministic transition. Side effects run
after commit from an outbox and remain idempotent.

## Announcements

Support draft, review, scheduled, published, withdrawn, and archived states.
Audience rules may target tenant, legal entity, organization subtree, location,
role, employment type, or explicit users. Snapshot the audience at publication
for accountability while allowing policy-compliant late-join behavior if required.

Store title/body, locale variants, author, reviewer, publish/expire time,
priority, acknowledgement requirement, attachments, links, and version. Preview
audience count and representative scope before publishing. Withdrawal does not
erase publication history.

## Notification Outbox

Generate channel-neutral messages from committed domain events, then dispatch to
in-app, push, email, SMS, or enterprise messaging adapters. Store template/version,
recipient, channel, deduplication key, scheduled time, attempts, provider message
ID, status, and final error category.

- Respect channel preferences except mandatory security or policy notices.
- Render from allowlisted variables and escape channel-specific markup.
- Retry transient failures with backoff; route permanent failures for review.
- Avoid private request details in lock-screen, email-subject, and SMS previews.
- Track sent/delivered/read/acknowledged as distinct states only when the provider supports them.
- Never treat delivery as proof the user read or accepted a policy.

## Minimum Tests

- balance reservations prevent concurrent oversubscription;
- cancel/reject/reversal entries reconcile to the original ledger;
- flow edits do not change an in-flight request;
- empty approver resolution follows a defined fallback;
- self-approval, duplicate decisions, stale tasks, and out-of-scope approvers are denied;
- delegation and escalation preserve the complete decision chain;
- publication previews and actual audience snapshots match;
- retrying a publish or notification event does not duplicate messages;
- sensitive leave details are absent from notification previews and unrelated approver views.
