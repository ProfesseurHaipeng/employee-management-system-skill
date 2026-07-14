#!/usr/bin/env python3
"""Validate an employee-management foundation pack and high-risk invariants."""

from __future__ import annotations

import argparse
import csv
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable


FILES = {
    "blueprint": "system-blueprint.json",
    "permissions": "permissions-matrix.csv",
    "audit": "audit-event-catalog.csv",
    "approval": "approval-flow.json",
    "reports": "report-catalog.csv",
}

REQUIRED_MODULES = {
    "employee_information",
    "organization_positions",
    "authorization",
    "attendance_scheduling",
    "leave_approvals",
    "announcements_notifications",
    "reporting_analytics",
    "administration_audit",
    "ai_extensions",
}

REQUIRED_PERMISSION_RESOURCES = {
    "employee_profile",
    "employee_restricted",
    "clock_event",
    "attendance_day",
    "schedule",
    "leave_request",
    "approval_task",
    "announcement",
    "report",
    "audit_event",
    "system_setting",
}

REQUIRED_AUDIT_EVENTS = {
    "employee.assignment_changed",
    "employee.restricted_data_accessed",
    "clock_event.recorded",
    "attendance.corrected",
    "schedule.published",
    "leave_request.decided",
    "announcement.published",
    "permission.changed",
    "setting.changed",
    "report.exported",
    "ai.suggestion_reviewed",
}

REQUIRED_METRICS = {
    "active_headcount",
    "attendance_summary",
    "schedule_coverage",
    "leave_usage",
    "approval_cycle_time",
    "notification_delivery",
    "administrative_activity",
}

REQUIRED_EXPERIENCE_PERSONAS = {
    "employee",
    "manager",
    "hr_operator",
    "platform_admin",
    "auditor",
}

REQUIRED_CRITICAL_WORKFLOWS = {
    "employee_lifecycle_change",
    "clock_and_attendance_exception",
    "schedule_draft_and_publish",
    "leave_request_and_decision",
    "announcement_publish",
    "critical_admin_change",
}

REQUIRED_EXPERIENCE_PRINCIPLES = {
    "permission_aware_navigation",
    "scope_preview_before_mutation",
    "exception_recovery",
    "auditable_receipt",
    "mobile_critical_tasks",
    "accessible_data_alternatives",
}

SECRET_PATTERN = re.compile(
    r"(?:sk-[A-Za-z0-9_-]{16,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
    r"(?i:api[_-]?key|client[_-]?secret|password)\s*[:=]\s*['\"]?[A-Za-z0-9_./+=-]{12,})"
)


@dataclass
class Finding:
    severity: str
    code: str
    path: str
    message: str


def load_json(path: Path, findings: list[Finding]) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        findings.append(Finding("error", "FILE_MISSING", path.name, "required file is missing"))
    except json.JSONDecodeError as exc:
        findings.append(Finding("error", "JSON_INVALID", path.name, f"invalid JSON at line {exc.lineno}: {exc.msg}"))
    return None


def load_csv(path: Path, findings: list[Finding]) -> list[dict[str, str]]:
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))
    except FileNotFoundError:
        findings.append(Finding("error", "FILE_MISSING", path.name, "required file is missing"))
        return []


def strings(value: Any) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


def validate_blueprint(data: Any, findings: list[Finding]) -> None:
    path = FILES["blueprint"]
    if not isinstance(data, dict):
        return
    system = data.get("system")
    if not isinstance(system, dict):
        findings.append(Finding("error", "SYSTEM_MISSING", path, "system object is required"))
        return
    if system.get("tenant_mode") not in {"single", "multi"}:
        findings.append(Finding("error", "TENANT_MODE_INVALID", path, "tenant_mode must be single or multi"))
    if not str(system.get("default_timezone", "")).strip():
        findings.append(Finding("error", "TIMEZONE_MISSING", path, "default_timezone is required"))
    if system.get("time_storage") != "utc_plus_source_timezone_and_local_date":
        findings.append(Finding("error", "TIME_MODEL_UNSAFE", path, "preserve UTC, source timezone, and local policy date"))
    controls = set(system.get("command_controls", []))
    required_controls = {"authorization", "validation", "optimistic_concurrency", "idempotency", "audit", "transactional_outbox"}
    for missing in sorted(required_controls - controls):
        findings.append(Finding("error", "COMMAND_CONTROL_MISSING", path, f"missing command control: {missing}"))

    modules = data.get("modules", [])
    ids = [item.get("id") for item in modules if isinstance(item, dict)]
    if len(ids) != len(set(ids)):
        findings.append(Finding("error", "MODULE_DUPLICATE", path, "module IDs must be unique"))
    for missing in sorted(REQUIRED_MODULES - set(ids)):
        findings.append(Finding("error", "MODULE_MISSING", path, f"missing core module: {missing}"))
    for item in modules:
        if not isinstance(item, dict) or not item.get("entities") or not item.get("invariants") or not item.get("acceptance"):
            findings.append(Finding("error", "MODULE_INCOMPLETE", path, f"module is missing entities, invariants, or acceptance: {item!r}"))

    privacy = data.get("privacy", {})
    for key in ("field_classification_required", "restricted_profile_isolated", "retention_by_data_class"):
        if privacy.get(key) is not True:
            findings.append(Finding("error", "PRIVACY_CONTROL_MISSING", path, f"privacy control must be enabled: {key}"))

    ai = data.get("ai", {})
    if ai.get("enabled"):
        requirements = {
            "credentials": "server_side_secret_manager",
            "data_mode": "minimum_redacted_context",
            "human_review_required": True,
            "strict_schema_required": True,
            "ordinary_authorization_required": True,
        }
        for key, expected in requirements.items():
            if ai.get(key) != expected:
                findings.append(Finding("error", "AI_CONTROL_MISSING", path, f"AI {key} must be {expected!r}"))
        if ai.get("provider") == "openai" and ai.get("store") is not False:
            findings.append(Finding("error", "AI_STORAGE_UNSAFE", path, "OpenAI pack must default store to false"))
        if not ai.get("prohibited_final_decisions"):
            findings.append(Finding("error", "AI_DECISION_BOUNDARY_MISSING", path, "declare prohibited final employment decisions"))

    experience = data.get("experience_contract", {})
    personas = set(experience.get("personas", [])) if isinstance(experience, dict) else set()
    for missing in sorted(REQUIRED_EXPERIENCE_PERSONAS - personas):
        findings.append(Finding("error", "EXPERIENCE_PERSONA_MISSING", path, f"missing product persona: {missing}"))
    principles = set(experience.get("principles", [])) if isinstance(experience, dict) else set()
    for missing in sorted(REQUIRED_EXPERIENCE_PRINCIPLES - principles):
        findings.append(Finding("error", "EXPERIENCE_PRINCIPLE_MISSING", path, f"missing experience principle: {missing}"))
    workflows = experience.get("critical_workflows", {}) if isinstance(experience, dict) else {}
    for missing in sorted(REQUIRED_CRITICAL_WORKFLOWS - set(workflows)):
        findings.append(Finding("error", "EXPERIENCE_WORKFLOW_MISSING", path, f"missing critical workflow: {missing}"))
    for workflow_id, workflow in workflows.items():
        if not isinstance(workflow, dict) or any(not workflow.get(field) for field in ("surfaces", "states", "recovery", "acceptance")):
            findings.append(Finding("error", "EXPERIENCE_WORKFLOW_INCOMPLETE", path, f"workflow needs surfaces, states, recovery, and acceptance: {workflow_id}"))

    for value in strings(data):
        if SECRET_PATTERN.search(value):
            findings.append(Finding("error", "SECRET_DETECTED", path, "possible secret material is embedded in blueprint"))
            break


def validate_permissions(rows: list[dict[str, str]], findings: list[Finding]) -> None:
    path = FILES["permissions"]
    expected = {"role", "resource", "actions", "data_scope", "field_scope", "constraints"}
    if rows and set(rows[0]) != expected:
        findings.append(Finding("error", "PERMISSION_COLUMNS_INVALID", path, f"columns must be: {', '.join(sorted(expected))}"))
    resources = {row.get("resource", "") for row in rows}
    for missing in sorted(REQUIRED_PERMISSION_RESOURCES - resources):
        findings.append(Finding("error", "PERMISSION_RESOURCE_MISSING", path, f"no permission contract for {missing}"))
    for index, row in enumerate(rows, start=2):
        if any(not str(row.get(key, "")).strip() for key in expected):
            findings.append(Finding("error", "PERMISSION_ROW_INCOMPLETE", f"{path}:{index}", "all permission fields are required"))
        if any(part.strip() == "*" for key in ("role", "resource", "actions", "data_scope", "field_scope") for part in row.get(key, "").split(",")):
            findings.append(Finding("error", "PERMISSION_WILDCARD", f"{path}:{index}", "replace broad wildcard with explicit capability and scope"))
        if row.get("role") == "platform_admin" and row.get("resource") == "employee_restricted":
            findings.append(Finding("error", "ADMIN_HR_SEPARATION", f"{path}:{index}", "platform admin must not receive restricted HR access by default"))


def validate_audit(rows: list[dict[str, str]], findings: list[Finding]) -> None:
    path = FILES["audit"]
    events = {row.get("event", "") for row in rows}
    for missing in sorted(REQUIRED_AUDIT_EVENTS - events):
        findings.append(Finding("error", "AUDIT_EVENT_MISSING", path, f"missing required event: {missing}"))
    for index, row in enumerate(rows, start=2):
        fields = set(row.get("required_fields", "").split("|"))
        if not {"actor_id", "tenant_id", "request_id", "resource_id", "outcome"}.issubset(fields):
            findings.append(Finding("error", "AUDIT_FIELDS_MISSING", f"{path}:{index}", "event must identify actor, tenant, request, resource, and outcome"))
        if not row.get("excluded_data"):
            findings.append(Finding("error", "AUDIT_EXCLUSION_MISSING", f"{path}:{index}", "declare data that must not enter this audit event"))


def validate_approval(data: Any, findings: list[Finding]) -> None:
    path = FILES["approval"]
    if not isinstance(data, dict):
        return
    if data.get("snapshot_policy_on_start") is not True:
        findings.append(Finding("error", "FLOW_NOT_SNAPSHOTTED", path, "snapshot policy and flow version when a request starts"))
    if data.get("prevent_self_approval") is not True:
        findings.append(Finding("error", "SELF_APPROVAL_UNSAFE", path, "prevent self approval by default"))
    steps = data.get("steps", [])
    ids = [step.get("id") for step in steps if isinstance(step, dict)]
    if not ids or len(ids) != len(set(ids)):
        findings.append(Finding("error", "FLOW_STEP_INVALID", path, "flow needs unique step IDs"))
    terminals = set(data.get("terminal_states", []))
    if not {"approved", "rejected", "cancelled"}.issubset(terminals):
        findings.append(Finding("error", "FLOW_TERMINALS_MISSING", path, "approved, rejected, and cancelled terminal states are required"))
    for step in steps:
        if not step.get("candidate_resolver") or not step.get("fallback_role"):
            findings.append(Finding("error", "FLOW_APPROVER_UNSAFE", path, f"step requires candidate resolver and fallback: {step.get('id')}"))
        if not step.get("transitions"):
            findings.append(Finding("error", "FLOW_TRANSITIONS_MISSING", path, f"step has no decisions: {step.get('id')}"))


def validate_reports(rows: list[dict[str, str]], findings: list[Finding]) -> None:
    path = FILES["reports"]
    metrics = {row.get("metric", "") for row in rows}
    for missing in sorted(REQUIRED_METRICS - metrics):
        findings.append(Finding("error", "METRIC_MISSING", path, f"missing governed metric: {missing}"))
    for index, row in enumerate(rows, start=2):
        for field in ("grain", "source", "definition", "dimensions", "access_scope", "freshness"):
            if not row.get(field):
                findings.append(Finding("error", "METRIC_FIELD_MISSING", f"{path}:{index}", f"metric {field} is required"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Fail on warnings as well as errors")
    args = parser.parse_args()
    root = args.pack.expanduser().resolve()
    findings: list[Finding] = []

    blueprint = load_json(root / FILES["blueprint"], findings)
    permissions = load_csv(root / FILES["permissions"], findings)
    audit = load_csv(root / FILES["audit"], findings)
    approval = load_json(root / FILES["approval"], findings)
    reports = load_csv(root / FILES["reports"], findings)

    validate_blueprint(blueprint, findings)
    validate_permissions(permissions, findings)
    validate_audit(audit, findings)
    validate_approval(approval, findings)
    validate_reports(reports, findings)

    payload = {
        "pack": str(root),
        "status": "pass" if not any(item.severity == "error" for item in findings) else "fail",
        "summary": {
            "modules": len(blueprint.get("modules", [])) if isinstance(blueprint, dict) else 0,
            "permission_rules": len(permissions),
            "audit_events": len(audit),
            "approval_steps": len(approval.get("steps", [])) if isinstance(approval, dict) else 0,
            "metrics": len(reports),
            "experience_workflows": len(blueprint.get("experience_contract", {}).get("critical_workflows", {})) if isinstance(blueprint, dict) else 0,
        },
        "findings": [asdict(item) for item in findings],
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"Pack: {root}")
        for key, value in payload["summary"].items():
            print(f"{key}: {value}")
        if not findings:
            print("PASS: no findings")
        for item in findings:
            print(f"{item.severity.upper():7} {item.code:32} {item.path} - {item.message}")

    failing = {"error", "warning"} if args.strict else {"error"}
    return 1 if any(item.severity in failing for item in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
