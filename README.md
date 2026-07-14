# Build Employee Management Systems

An original Codex Skill by **Professeur Haipeng** for designing, building,
extending, and reviewing secure employee-management and workforce systems.

The Skill covers:

- employee profiles and effective-dated lifecycle history;
- departments, jobs, positions, reporting lines, and organization planning;
- scoped RBAC/ABAC, field restrictions, separation of duties, and data security;
- multi-source clocking, attendance derivation, corrections, and shift scheduling;
- configurable leave balances, approval flows, delegation, and escalation;
- announcements, targeted notifications, delivery, and acknowledgement tracking;
- governed dashboards, visual analysis, drilldowns, reports, and exports;
- administrator settings, integrations, jobs, operation logs, and security audit;
- server-side AI provider adapters and versioned extension APIs;
- role-based product workflows, exception recovery, mobile critical tasks, and accessibility.

## Install

Copy the Skill directory into a supported discovery location:

```bash
rsync -a skills/build-employee-management-systems/ \
  ~/.codex/skills/build-employee-management-systems/
```

Then invoke it in Codex as `$build-employee-management-systems` or describe an
employee-management implementation, review, or repair task that matches its
description.

## Foundation Pack

Generate a vendor-neutral planning and control pack before implementation:

```bash
python3 skills/build-employee-management-systems/scripts/generate_foundation_pack.py \
  ./planning \
  --name "People Operations" \
  --tenant-mode multi \
  --timezone Asia/Shanghai \
  --ai-provider openai
```

The generator creates a system blueprint, permission matrix, audit-event
catalog, two-stage leave flow, and governed report catalog. Validate the result:

```bash
python3 skills/build-employee-management-systems/scripts/validate_foundation_pack.py \
  ./planning --strict
```

The scripts require Python 3.10+ and use only the standard library.

## Scope

This repository is a reusable engineering Skill, not a deployable HR product and
not a claim of legal compliance. Employment policies, labor constraints,
retention, consent, privacy, and accessibility must be verified for each
deployment jurisdiction. AI output is advisory and must not make final employment
decisions.

## Research and Attribution

The workflow was independently written after studying public documentation and
issue evidence from Frappe HR, OrangeHRM, Apache Casbin, Timefold Solver,
Camunda, OWASP, and OpenAI. Original authors, exact studied revisions, licenses,
and links are recorded in
[`references/acknowledgements.md`](skills/build-employee-management-systems/references/acknowledgements.md)
and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). No upstream source file
is copied verbatim.

## Test

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT. Copyright 2026 Professeur Haipeng.
