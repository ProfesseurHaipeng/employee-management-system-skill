#!/usr/bin/env python3
"""Generate a vendor-neutral employee-management foundation pack."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any


FILES = {
    "blueprint": "system-blueprint.json",
    "permissions": "permissions-matrix.csv",
    "audit": "audit-event-catalog.csv",
    "approval": "approval-flow.json",
    "reports": "report-catalog.csv",
}


MODULES = [
    {
        "id": "employee_information",
        "entities": ["person", "employee", "private_profile", "employment_period", "lifecycle_event"],
        "invariants": ["stable_employee_id", "effective_dated_history", "sensitive_field_isolation", "no_hard_delete_history"],
        "acceptance": ["onboard_transfer_separate_rehire", "historical_profile_query", "restricted_fields_denied_by_default"],
    },
    {
        "id": "organization_positions",
        "entities": ["org_unit", "job", "position", "assignment", "reporting_line"],
        "invariants": ["acyclic_org_tree", "effective_dated_assignments", "position_capacity", "no_overlapping_primary_assignment"],
        "acceptance": ["department_tree", "flexible_position_configuration", "historical_org_resolution"],
    },
    {
        "id": "authorization",
        "entities": ["role", "permission", "role_binding", "data_scope", "policy_version"],
        "invariants": ["default_deny", "server_side_enforcement", "tenant_and_org_scope", "field_level_restrictions"],
        "acceptance": ["policy_simulation", "explicit_denial_tests", "cross_tenant_isolation", "separation_of_duties"],
    },
    {
        "id": "attendance_scheduling",
        "entities": ["clock_event", "attendance_day", "attendance_correction", "shift_template", "schedule_version", "shift_assignment"],
        "invariants": ["immutable_clock_events", "idempotent_ingestion", "versioned_derivation", "immutable_published_schedule"],
        "acceptance": ["multiple_clock_methods", "overnight_and_timezone_cases", "constraint_explanations", "authorized_schedule_publication"],
    },
    {
        "id": "leave_approvals",
        "entities": ["leave_policy", "entitlement_ledger", "leave_request", "flow_version", "approval_task", "decision"],
        "invariants": ["ledger_balance", "flow_snapshot", "no_self_approval", "idempotent_decisions"],
        "acceptance": ["custom_flow", "delegation_and_escalation", "concurrent_balance_protection", "complete_decision_history"],
    },
    {
        "id": "announcements_notifications",
        "entities": ["announcement", "audience_snapshot", "outbox_message", "delivery_receipt", "preference"],
        "invariants": ["audience_preview", "audited_publication", "outbox_delivery", "deduplicated_retries"],
        "acceptance": ["one_command_publish", "targeted_delivery", "scheduled_and_withdrawn_states", "acknowledgement_tracking"],
    },
    {
        "id": "reporting_analytics",
        "entities": ["metric_definition", "report_definition", "report_run", "export_job"],
        "invariants": ["governed_metric_definitions", "scope_before_aggregation", "effective_dated_history", "audited_sensitive_exports"],
        "acceptance": ["multi_dimensional_dashboard", "drilldown_reconciliation", "visual_and_tabular_access", "freshness_visibility"],
    },
    {
        "id": "administration_audit",
        "entities": ["setting_version", "integration", "job_run", "operation_event", "security_event", "audit_event"],
        "invariants": ["versioned_settings", "protected_audit", "operation_audit_separation", "critical_change_step_up"],
        "acceptance": ["system_settings", "integration_and_job_health", "operation_log", "security_audit_search"],
    },
    {
        "id": "ai_extensions",
        "entities": ["ai_policy", "ai_interaction", "suggestion", "api_client", "webhook_subscription"],
        "invariants": ["server_side_credentials", "minimum_data", "strict_schema", "human_review", "ordinary_command_authorization"],
        "acceptance": ["provider_adapter", "kill_switch", "non_ai_fallback", "versioned_extension_contracts"],
    },
]


PERMISSIONS = [
    ["employee", "employee_directory", "read", "self", "directory", "active_session"],
    ["employee", "employee_profile", "read,propose_update", "self", "self_service", "verified_changes_use_request"],
    ["employee", "clock_event", "create,read", "self", "canonical", "enabled_clock_method"],
    ["employee", "attendance_day", "read,request_correction", "self", "summary", "correction_requires_reason"],
    ["employee", "schedule", "read", "self", "published", "no_draft_access"],
    ["employee", "leave_request", "create,read,cancel", "self", "request", "state_allows_command"],
    ["employee", "announcement", "read,acknowledge", "audience_member", "published", "within_publication_window"],
    ["manager", "employee_directory", "read", "manager_tree", "directory", "effective_reporting_line"],
    ["manager", "attendance_day", "read", "manager_tree", "summary", "no_restricted_profile"],
    ["manager", "approval_task", "claim,decide,delegate", "candidate_scope", "task", "no_self_approval"],
    ["hr_operator", "employee_profile", "read,create,update", "legal_entity_scope", "hr_profile", "reason_required_for_sensitive_change"],
    ["hr_custodian", "employee_restricted", "read,update", "legal_entity_scope", "restricted", "step_up_and_reason"],
    ["hr_operator", "organization", "read,create,update", "legal_entity_scope", "organization", "effective_date_required"],
    ["hr_operator", "leave_policy", "read,create,update", "legal_entity_scope", "policy", "versioned_activation"],
    ["scheduler", "schedule", "read,create,propose,publish", "location_or_org_scope", "schedule", "hard_constraints_and_reasoned_override"],
    ["announcement_publisher", "announcement", "read,create,review,publish,withdraw", "audience_scope", "content", "audience_preview_required"],
    ["report_analyst", "report", "read,run,export", "dataset_scope", "approved_columns", "export_policy"],
    ["auditor", "audit_event", "read,export", "tenant_scope", "redacted", "read_only_and_export_control"],
    ["platform_admin", "identity_and_role", "read,create,update,revoke", "tenant_scope", "administrative", "step_up_for_critical_change"],
    ["platform_admin", "system_setting", "read,update,rollback", "tenant_scope", "administrative", "version_reason_and_step_up"],
    ["platform_admin", "operation_event", "read", "tenant_scope", "redacted", "no_restricted_hr_payload"],
]


AUDIT_EVENTS = [
    ["employee.created", "business", "info", "actor_id|tenant_id|request_id|resource_id|outcome", "private_profile|documents", "hr_history"],
    ["employee.assignment_changed", "business", "info", "actor_id|tenant_id|request_id|resource_id|outcome|before_hash|after_hash|reason_code", "field_values", "hr_history"],
    ["employee.restricted_data_accessed", "security", "warning", "actor_id|tenant_id|request_id|resource_id|reason_code|outcome", "restricted_values", "security"],
    ["clock_event.recorded", "business", "info", "actor_id|tenant_id|request_id|resource_id|source_channel|outcome", "precise_location|device_payload", "time_history"],
    ["attendance.corrected", "business", "warning", "actor_id|tenant_id|request_id|resource_id|outcome|reason_code|before_hash|after_hash", "evidence_content", "time_history"],
    ["schedule.published", "business", "info", "actor_id|tenant_id|request_id|resource_id|outcome|before_hash|after_hash|reason_code", "employee_private_data", "time_history"],
    ["leave_request.decided", "business", "info", "actor_id|tenant_id|request_id|resource_id|outcome|reason_code|policy_version", "medical_details|comments", "hr_history"],
    ["announcement.published", "business", "info", "actor_id|tenant_id|request_id|resource_id|outcome|before_hash|after_hash", "recipient_private_data", "communications"],
    ["permission.changed", "security", "critical", "actor_id|tenant_id|request_id|resource_id|outcome|before_hash|after_hash|reason_code|assurance_level", "credentials", "security"],
    ["setting.changed", "administration", "warning", "actor_id|tenant_id|request_id|resource_id|outcome|before_hash|after_hash|reason_code|assurance_level", "secret_values", "administration"],
    ["report.exported", "security", "warning", "actor_id|tenant_id|request_id|resource_id|row_count|column_set|outcome", "export_payload|signed_url", "security"],
    ["ai.suggestion_reviewed", "ai", "info", "actor_id|tenant_id|request_id|resource_id|provider|model|policy_version|outcome", "prompt|output|employee_pii", "ai_metadata"],
]


REPORTS = [
    ["active_headcount", "employee_day", "employment_period,assignment", "active employees at period boundary", "legal_entity|org_unit|location|employment_type", "hr_scoped", "daily"],
    ["workforce_movements", "lifecycle_event", "lifecycle_event", "joins, separations, transfers and promotions in period", "event_type|org_unit|location", "hr_scoped", "daily"],
    ["attendance_summary", "employee_day", "attendance_day", "derived attendance status and exception counts", "org_unit|location|shift|status", "manager_or_hr_scope", "hourly"],
    ["schedule_coverage", "shift_instance", "shift_instance,shift_assignment", "filled capacity divided by required capacity", "location|team|skill|time_bucket", "scheduler_scope", "near_real_time"],
    ["leave_usage", "ledger_entry", "entitlement_ledger", "consumed leave units by valid ledger entries", "leave_type|org_unit|month", "manager_or_hr_scope", "daily"],
    ["approval_cycle_time", "workflow_instance", "approval_task", "terminal decision time minus submission time", "request_type|flow_version|org_unit|outcome", "workflow_owner_scope", "daily"],
    ["notification_delivery", "outbox_message", "outbox_message,delivery_receipt", "sent,delivered,failed and acknowledged counts", "channel|template|status", "communications_scope", "hourly"],
    ["administrative_activity", "audit_event", "audit_event", "critical setting, permission, export and break-glass events", "action|outcome|actor_type|day", "auditor_scope", "near_real_time"],
]


EXPERIENCE_CONTRACT = {
    "personas": ["employee", "manager", "hr_operator", "platform_admin", "auditor"],
    "principles": [
        "role_based_home",
        "permission_aware_navigation",
        "effective_date_visibility",
        "scope_preview_before_mutation",
        "exception_recovery",
        "auditable_receipt",
        "mobile_critical_tasks",
        "accessible_data_alternatives",
    ],
    "critical_workflows": {
        "employee_lifecycle_change": {
            "surfaces": ["employee_directory", "employee_timeline", "change_preview"],
            "states": ["draft", "validated", "scheduled", "applied", "reversed"],
            "recovery": ["validation_errors", "effective_date_conflict", "authorized_reversal"],
            "acceptance": ["before_after_diff", "history_preserved", "audit_receipt"],
        },
        "clock_and_attendance_exception": {
            "surfaces": ["mobile_clock", "kiosk_clock", "attendance_exception_queue"],
            "states": ["ready", "captured", "queued_offline", "accepted", "needs_review", "corrected"],
            "recovery": ["offline_retry", "duplicate_explanation", "correction_request"],
            "acceptance": ["method_and_location_status", "immediate_receipt", "source_event_unchanged"],
        },
        "schedule_draft_and_publish": {
            "surfaces": ["coverage_board", "schedule_grid", "publication_preview"],
            "states": ["draft", "conflicted", "ready", "published", "superseded"],
            "recovery": ["constraint_explanation", "reasoned_override", "version_restore"],
            "acceptance": ["coverage_visible", "hard_constraints_block", "affected_employees_previewed"],
        },
        "leave_request_and_decision": {
            "surfaces": ["leave_form", "approval_inbox", "request_timeline"],
            "states": ["draft", "submitted", "in_review", "changes_requested", "approved", "rejected", "cancelled"],
            "recovery": ["insufficient_balance", "missing_approver", "delegation", "stale_decision"],
            "acceptance": ["balance_and_schedule_preview", "current_owner_visible", "decision_history"],
        },
        "announcement_publish": {
            "surfaces": ["announcement_editor", "audience_preview", "delivery_status"],
            "states": ["draft", "scheduled", "published", "withdrawn", "expired"],
            "recovery": ["empty_audience", "provider_failure", "withdraw_with_reason"],
            "acceptance": ["recipient_count_preview", "channel_preview", "delivery_and_acknowledgement_status"],
        },
        "critical_admin_change": {
            "surfaces": ["settings_version", "policy_simulator", "audit_receipt"],
            "states": ["draft", "validated", "authorized", "applied", "rolled_forward"],
            "recovery": ["impact_warning", "step_up_failure", "new_version_rollback"],
            "acceptance": ["scope_and_diff_preview", "separation_of_duties", "immutable_audit_event"],
        },
    },
}


def clean_name(value: str) -> str:
    result = re.sub(r"[\x00-\x1f\x7f]", "", value).strip()
    if not result:
        raise ValueError("name cannot be empty")
    return result


def write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def build_blueprint(args: argparse.Namespace) -> dict[str, Any]:
    ai_enabled = args.ai_provider != "none"
    return {
        "schema_version": "1.0",
        "system": {
            "name": clean_name(args.name),
            "tenant_mode": args.tenant_mode,
            "default_timezone": args.timezone,
            "architecture": "modular_monolith",
            "time_storage": "utc_plus_source_timezone_and_local_date",
            "command_controls": ["authorization", "validation", "optimistic_concurrency", "idempotency", "audit", "transactional_outbox"],
        },
        "modules": MODULES,
        "privacy": {
            "field_classification_required": True,
            "restricted_profile_isolated": True,
            "precise_location_default": "do_not_retain_unless_required",
            "biometric_default": "opaque_device_verification_event",
            "retention_by_data_class": True,
        },
        "ai": {
            "enabled": ai_enabled,
            "provider": args.ai_provider,
            "credentials": "server_side_secret_manager" if ai_enabled else "not_configured",
            "data_mode": "minimum_redacted_context",
            "human_review_required": True,
            "strict_schema_required": True,
            "ordinary_authorization_required": True,
            "store": False if args.ai_provider == "openai" else None,
            "prohibited_final_decisions": ["hiring", "discipline", "performance_rating", "leave_approval", "compensation", "termination", "attendance_penalty"],
        },
        "experience_contract": EXPERIENCE_CONTRACT,
        "release_gates": [
            "migration_and_recovery",
            "authorization_allow_and_deny_tests",
            "time_and_schedule_edge_cases",
            "workflow_race_tests",
            "notification_retry_tests",
            "report_reconciliation",
            "audit_integrity",
            "accessibility",
        ],
    }


def build_approval() -> dict[str, Any]:
    return {
        "definition_id": "leave.default",
        "version": 1,
        "status": "active",
        "snapshot_policy_on_start": True,
        "prevent_self_approval": True,
        "allowed_context": ["employee_id", "manager_id", "org_unit_id", "legal_entity_id", "leave_type", "total_days"],
        "steps": [
            {
                "id": "manager_review",
                "candidate_resolver": "effective_primary_manager",
                "required_decisions": 1,
                "due_hours": 24,
                "fallback_role": "hr_operator",
                "transitions": {"approve": "hr_review", "reject": "rejected", "request_changes": "changes_requested"},
            },
            {
                "id": "hr_review",
                "condition": "request.total_days > 5",
                "candidate_resolver": "role:hr_operator@employee_legal_entity",
                "required_decisions": 1,
                "due_hours": 24,
                "fallback_role": "hr_custodian",
                "transitions": {"approve": "approved", "reject": "rejected", "request_changes": "changes_requested"},
                "skip_transition": "approved",
            },
        ],
        "terminal_states": ["approved", "rejected", "cancelled"],
        "delegation": {"enabled": True, "preserve_chain": True, "scope_check_required": True},
        "escalation": {"enabled": True, "max_escalations": 2},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--name", default="Employee Management System")
    parser.add_argument("--tenant-mode", choices=("single", "multi"), default="single")
    parser.add_argument("--timezone", default="UTC")
    parser.add_argument("--ai-provider", choices=("none", "openai", "custom"), default="none")
    parser.add_argument("--force", action="store_true", help="Overwrite known pack files in a non-empty directory")
    args = parser.parse_args()

    root = args.output.expanduser().resolve()
    if root.exists() and any(root.iterdir()) and not args.force:
        parser.error(f"output is not empty: {root}; pass --force to overwrite known pack files")
    root.mkdir(parents=True, exist_ok=True)

    write_json(root / FILES["blueprint"], build_blueprint(args))
    write_csv(root / FILES["permissions"], ["role", "resource", "actions", "data_scope", "field_scope", "constraints"], PERMISSIONS)
    write_csv(root / FILES["audit"], ["event", "category", "severity", "required_fields", "excluded_data", "retention_class"], AUDIT_EVENTS)
    write_json(root / FILES["approval"], build_approval())
    write_csv(root / FILES["reports"], ["metric", "grain", "source", "definition", "dimensions", "access_scope", "freshness"], REPORTS)
    print(f"Created employee-management foundation pack at {root}")
    for filename in FILES.values():
        print(f"- {filename}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
