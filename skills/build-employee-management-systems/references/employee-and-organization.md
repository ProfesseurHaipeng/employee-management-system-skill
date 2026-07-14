# Employee and Organization

## Employee Aggregate

Keep a stable, non-semantic employee ID. Employee numbers may change and must not
be foreign keys. Separate these views:

- directory: preferred/display name, work contact, current department, position, manager, work location;
- HR profile: legal name, personal contact, contract, joining/separation, emergency contacts, qualifications;
- restricted profile: government identifiers, compensation, bank, health/accommodation, investigations, identity documents;
- self-service profile: fields the employee may view or propose changing, with verification status.

Classify every field by owner, purpose, visibility, edit authority, retention, and
exportability. Encrypt restricted values and attachments where appropriate. Do not
use one broad `employee.read` permission for every profile section.

## Lifecycle State Machine

Use explicit transitions rather than a mutable active flag:

```text
candidate_reference -> preboarding -> active -> suspended -> active
                                      |              |
                                      +-> separated <-+
                                             |
                                          archived
```

Recruitment data is not automatically employee data; copy only approved fields
with provenance. Activation requires a legal entity, start date, primary
assignment, manager policy, work calendar, and identity link as applicable.

Lifecycle commands include onboarding, confirmation, contract renewal, transfer,
promotion, manager change, leave of absence, suspension, return, separation,
rehire, and archive. Each records effective date, reason code, actor, approval or
source, and resulting assignments. A rehire normally creates a new employment
period while preserving the person identity and prior history.

Separation must revoke sessions and role bindings at the correct effective time,
cancel future shifts, reassign pending approvals, preserve required records, and
schedule retention/deletion jobs. Do not erase audit history.

## Organization Model

Treat these as different concepts:

- **Org unit:** a node in the department/business-unit tree.
- **Job:** reusable expectations and qualifications, independent of headcount.
- **Position:** a funded seat in one org unit with validity and capacity.
- **Assignment:** an employee occupying a position or job for an effective period.
- **Reporting line:** manager relationship, which may be primary, dotted-line, project, or temporary.

Validate that organization trees are acyclic, parent/child dates overlap, codes are
unique within tenant, and disabled units cannot receive new assignments. Preserve
historical structures for reports.

Support positions with capacity greater than one only when the business wants
pooled seats. Otherwise enforce one active primary occupant. Track vacancies and
planned headcount separately from employees.

## Profile Changes

Use change requests for employee-editable verified fields such as legal identity,
bank, or emergency contacts. Store proposed changes separately until approved;
never place unverified values into the authoritative profile.

Bulk imports must provide dry-run validation, row-level errors, deterministic
matching, duplicate detection, and an undo/reversal strategy. Do not match people
by name alone.

## Minimum Tests

- two employees can share names without collision;
- transfer closes and creates assignments atomically;
- historical directory/report queries return the organization valid at the query date;
- overlapping primary assignments and organization cycles are rejected;
- a separated employee loses sessions and future operational access on schedule;
- restricted fields remain hidden from managers and platform administrators without HR scope;
- rehire preserves old history but gets a new employment period;
- import retries do not create duplicate people or assignments.
