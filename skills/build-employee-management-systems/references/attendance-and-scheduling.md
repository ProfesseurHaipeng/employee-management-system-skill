# Attendance and Scheduling

## Clock Event Pipeline

Treat each punch as an immutable observation, not final attendance. Store:

```text
event_id, tenant_id, employee_id, occurred_at_utc, local_time, timezone,
direction_hint, method, source_id, device_event_id, location_reference,
confidence/verification, received_at, idempotency_key, payload_hash
```

Supported adapters can include authenticated web/mobile, geofenced mobile, kiosk,
rotating QR, NFC/RFID, biometric-device event import, access-control integration,
and authorized manual entry. Keep adapter-specific payloads outside the canonical
event when possible. Authenticate devices, sign webhooks, rate-limit, detect
replays, and map device identities deterministically.

GPS, QR, Wi-Fi, and device identity are signals, not proof of continuous presence.
Explain limitations and collect only what the declared attendance purpose needs.
Prefer storing a location/radius decision and coarse source reference over a
continuous location trail.

## Attendance Derivation

Resolve events against the employee assignment, published shift version, calendar,
time zone, grace windows, and rule version valid at event time. Keep the derived
attendance record linked to source event IDs and a calculation version.

Handle:

- overnight and multi-day shifts;
- time-zone changes and daylight-saving gaps/folds;
- missing, duplicate, late, reordered, and directionless events;
- breaks, split shifts, remote work, business travel, holidays, and approved leave;
- late arrival, early departure, overtime candidates, half-day and absence rules;
- events received after preliminary attendance was calculated.

Do not finalize a shift until its allowed event-ingestion window closes. Mark
ambiguous results as exceptions for review rather than guessing. Recalculation
creates a new derivation version and an audit event.

## Corrections

Employees may request a correction with reason and evidence reference; authorized
reviewers approve or reject it. Keep the raw event unchanged. Represent the
approved adjustment separately and recalculate the day. Prevent self-approval and
conflicting concurrent corrections.

Bulk correction requires a preview, explicit scope, reason, row-level results,
reversal path, and audit correlation ID.

## Shift Model

Separate:

- shift template: expected local start/end, break policy, skills, location;
- shift instance: a dated demand slot with required capacity;
- schedule version: draft, proposed, published, superseded;
- assignment: employee-to-shift allocation with source and lock state;
- availability/preference: employee input, not an unconditional assignment rule.

Published schedule versions are immutable. Changes create a new version, identify
affected employees, revalidate constraints, notify them, and preserve prior
publication history.

## Constraint Scheduling

Classify constraints explicitly.

Hard constraints normally include:

- no employee/shift overlap;
- employee active and available for the assignment period;
- required skills, location eligibility, and role coverage;
- approved leave and blocked availability;
- configured rest, maximum-hours, and jurisdiction rules;
- minimum staffing and locked/manual assignments.

Soft constraints can include preferences, equitable nights/weekends, continuity,
rotation patterns, desired hours, overtime cost, travel, and schedule stability.
Assign weights and expose an explanation for each violation or score contribution.

Optimization produces a draft. A scheduler reviews infeasibilities, overrides with
a reason, and publishes. Do not claim a schedule is fair merely because total
hours are equal; define the fairness dimensions and inspect outcomes by relevant,
lawfully usable groups.

## Statistics

Compute scheduled hours, actual hours, payable candidates, lateness, absence,
overtime candidates, coverage, unfilled demand, preference satisfaction, and
schedule changes from governed definitions. Separate attendance facts from payroll
decisions unless payroll is explicitly in scope.

## Minimum Tests

- duplicate device delivery creates one canonical event;
- late events recalculate without overwriting prior derivations;
- overnight and daylight-saving shifts retain correct local date and duration;
- directionless, missing, and conflicting punches become explainable exceptions;
- geofence and device failures degrade safely without fabricating presence;
- published schedules cannot be edited in place;
- hard constraints cannot be overridden silently;
- leave approval removes conflicting draft assignments and flags published ones;
- concurrent correction or publication commands produce deterministic conflicts;
- employees only see their own events and schedules, while managers stay in scope.
