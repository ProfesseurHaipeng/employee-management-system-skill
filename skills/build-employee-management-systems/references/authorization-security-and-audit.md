# Authorization, Security, and Audit

## Authorization Decision

Evaluate authorization as a server-side function:

```text
allow = policy(subject, action, resource_type, tenant, org_scope,
               relationship, field_set, resource_state, request_context)
```

Use roles to group permissions, then constrain role bindings by a domain such as
tenant, legal entity, organization subtree, location, manager hierarchy, or self.
Use attributes for resource ownership, assignment dates, sensitivity, and state.
Do not put volatile business expressions directly into UI code.

Separate:

1. authentication and session assurance;
2. role membership;
3. resource/action permission;
4. row/data scope;
5. field visibility and mutation;
6. workflow eligibility and separation of duties;
7. export, bulk action, and AI-tool permission.

Default deny. A higher role does not automatically inherit restricted HR data.
Platform administrators manage infrastructure and identity; HR custodians manage
employee records; auditors review protected evidence. Grant combined access only
through an explicit, time-bounded, audited binding.

## Representative Roles

Start with capabilities, not hard-coded titles:

- employee self-service;
- line manager within a reporting tree;
- HR operator within assigned legal entities/org units;
- scheduler within locations or teams;
- workflow designer without decision authority;
- announcement publisher within audiences;
- report analyst with approved datasets;
- security auditor with read-only audit access;
- platform administrator without default restricted-HR access.

Support custom roles by composing explicit permissions and scopes. Provide a
policy simulator that explains which rule allowed or denied a sample request.
Require a second authorized actor or break-glass procedure for changing critical
roles, audit retention, identity providers, encryption, or export controls.

## Query and Export Enforcement

Apply scope predicates before counts, grouping, pagination, search, and export.
Do not fetch all rows and filter in application memory. Protect autocomplete,
aggregate endpoints, IDs, attachments, object-storage URLs, async job results, and
cached reports with the same policy.

Use short-lived, recipient-bound download URLs. Record export definition, filters,
row count, columns, requester, approver if required, request ID, and expiration;
do not store the exported sensitive payload in the audit event.

## Sensitive Data Controls

- Encrypt transport and storage; use managed secrets and key rotation.
- Redact sensitive fields in logs, traces, errors, fixtures, analytics, and AI requests.
- Apply retention by data class and legal hold, not one global delete interval.
- Record access to restricted profiles and documents when proportionate to the risk.
- Require step-up authentication for restricted exports, role changes, break-glass access, and critical settings.
- Never store biometric templates when a trusted device can provide an opaque verification event instead.

## Operation Logs vs Audit Evidence

Keep three related but separate streams:

| Stream | Purpose | Typical content |
| --- | --- | --- |
| Operation log | troubleshoot jobs and integrations | job ID, duration, status, error code |
| Security event | detect abuse and policy failures | login, denial, rate limit, privilege change |
| Audit event | reconstruct accountable business actions | actor, action, resource, outcome, reason, before/after hashes |

Every audit event should include `event_id`, `occurred_at` with UTC offset,
`tenant_id`, actor identity/type, assurance level, action, resource type/ID,
outcome, reason code, request/correlation ID, source channel, policy version, and
allowed metadata. Use before/after hashes or a field-name change set instead of
copying private values.

Append audit events in the same transaction as the business command or through a
durable equivalent. Restrict update/delete, separate retention administration,
monitor gaps and clock skew, and export to protected storage when required. An
application database trigger alone does not capture denied requests or external
identity events.

## Administrator Controls

Version system settings with effective time, actor, reason, validation, and
rollback. Critical settings include identity providers, session policy, role
templates, geolocation/biometric features, attendance rules, workflow engines,
notification providers, export destinations, audit retention, AI providers, and
webhook secrets.

Show integration and background-job health without exposing credentials. Any
support impersonation feature requires step-up authentication, a reason, visible
session banner, narrow duration, prohibited secret access, and complete audit.

## Security Tests

- direct-object and guessed-ID access is denied across tenants and org scopes;
- manager scope changes immediately when effective reporting lines change;
- field-level restrictions apply to API, exports, search, cache, and reports;
- platform administrators cannot read restricted HR fields by default;
- stale sessions and role caches are invalidated after separation or privilege revocation;
- denied requests, privilege changes, exports, break-glass use, and audit searches are recorded;
- logs reject injection/control characters and never contain secrets or sensitive payloads;
- audit writers cannot silently alter prior events and retention deletion is separately authorized.
