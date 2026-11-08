"""Constants, governance banners, and explicit states for Phase 7 Operator Application."""

from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

BANNER_INTERNAL_USE = "INTERNAL NON-DISTRIBUTED USE ONLY"
BANNER_ACQUISITION_DEFERRED = "EXTERNAL ACQUISITION DEFERRED BY OWNER"
BANNER_GATE1_NOT_PASSED = "GATE 1 NOT PASSED"
BANNER_MILESTONE5_BLOCKED = "MILESTONE 5 BLOCKED"

MANDATORY_BANNERS = [
    BANNER_INTERNAL_USE,
    BANNER_ACQUISITION_DEFERRED,
    BANNER_GATE1_NOT_PASSED,
    BANNER_MILESTONE5_BLOCKED,
]

READINESS_CLASSIFICATION = "INTERNAL_NON_DISTRIBUTED_PRODUCTION_LIKE_READINESS_CONFIRMED"


class ApplicationState(str, Enum):
    """Explicit lifecycle states for Phase 7 Offline Operator Application."""
    STARTING = "STARTING"
    SAFE_EMPTY_MODE = "SAFE_EMPTY_MODE"
    READY_READ_ONLY = "READY_READ_ONLY"
    VERIFYING = "VERIFYING"
    VERIFICATION_PASSED = "VERIFICATION_PASSED"
    VERIFICATION_FAILED = "VERIFICATION_FAILED"
    EXPORTING_AUDIT = "EXPORTING_AUDIT"
    BACKUP_VALIDATING = "BACKUP_VALIDATING"
    RESTORE_VALIDATING = "RESTORE_VALIDATING"
    BLOCKED_BY_POLICY = "BLOCKED_BY_POLICY"
    SHUTTING_DOWN = "SHUTTING_DOWN"
    STOPPED = "STOPPED"


class AcceptanceExitCode(int, Enum):
    """Governed exit codes for operator acceptance runner CLI."""
    SUCCESS = 0
    INVALID_ARGS = 2
    LIFECYCLE_CONFLICT = 3
    LOCK_FAILURE = 4
    TIMESTAMP_VALIDATION = 5
    INTEGRITY_FAILURE = 6
    GOVERNANCE_FAILURE = 7
    DURATION_NOT_MET = 8
    SAFETY_FAILURE = 9
    INTERNAL_ERROR = 10


class OperatorRole(str, Enum):
    """Approved operator roles for acceptance sessions."""
    OWNER = "OWNER"
    AUTHORIZED_INTERNAL_OPERATOR = "AUTHORIZED_INTERNAL_OPERATOR"


class InterfaceMode(str, Enum):
    """Approved interface modes for operator sessions."""
    CLI = "CLI"
    GUI = "GUI"
    CORE = "CORE"


class AcceptanceWorkflow(str, Enum):
    """Approved governed workflows for operator acceptance sessions."""
    READINESS_DASHBOARD_AND_LIFECYCLE = "READINESS_DASHBOARD_AND_LIFECYCLE"
    EVIDENCE_INVENTORY_AND_FILE_HEALTH = "EVIDENCE_INVENTORY_AND_FILE_HEALTH"
    GUI_READINESS_AFTER_RESTART = "GUI_READINESS_AFTER_RESTART"
    MANIFEST_AND_CHECKSUM_VERIFICATION = "MANIFEST_AND_CHECKSUM_VERIFICATION"
    HALTED_BATCH_INSPECTION = "HALTED_BATCH_INSPECTION"
    OPERATIONAL_DRILL_REVIEW = "OPERATIONAL_DRILL_REVIEW"
    BACKUP_AND_RESTORE_VERIFICATION = "BACKUP_AND_RESTORE_VERIFICATION"
    GOVERNANCE_BLOCKERS_AND_AUTHORIZATION = "GOVERNANCE_BLOCKERS_AND_AUTHORIZATION"
    METADATA_ONLY_AUDIT_EXPORT = "METADATA_ONLY_AUDIT_EXPORT"
    FULL_APPLICATION_QUARANTINE_AND_SHUTDOWN = "FULL_APPLICATION_QUARANTINE_AND_SHUTDOWN"


GOVERNED_SESSION_WORKFLOW_MAP = {
    "REAL-S01": AcceptanceWorkflow.READINESS_DASHBOARD_AND_LIFECYCLE,
    "REAL-S02": AcceptanceWorkflow.EVIDENCE_INVENTORY_AND_FILE_HEALTH,
    "REAL-S11": AcceptanceWorkflow.READINESS_DASHBOARD_AND_LIFECYCLE,
    "REAL-S12": AcceptanceWorkflow.EVIDENCE_INVENTORY_AND_FILE_HEALTH,
    "REAL-S13": AcceptanceWorkflow.READINESS_DASHBOARD_AND_LIFECYCLE,
}

GOVERNED_SESSION_REPLACEMENT_MAP = {
    "REAL-S11": {
        "replaces_session_id": "REAL-S01",
        "workflow": AcceptanceWorkflow.READINESS_DASHBOARD_AND_LIFECYCLE.value,
        "replacement_reason": "STALE_UNATTENDED_SESSION",
        "original_outcome": "ABORTED",
        "original_accepted_seconds": 0,
        "replacement_authorized_by": "OWNER",
        "replacement_authorization_date": "2026-10-14",
        "replacement_reuse_prohibited": True,
    },
    "REAL-S12": {
        "replaces_session_id": "REAL-S02",
        "workflow": AcceptanceWorkflow.EVIDENCE_INVENTORY_AND_FILE_HEALTH.value,
        "replacement_reason": "STALE_UNATTENDED_SESSION",
        "original_outcome": "ABORTED",
        "original_accepted_seconds": 0,
        "replacement_authorized_by": "OWNER",
        "replacement_authorization_date": "2026-11-08",
        "replacement_reuse_prohibited": True,
    },
    "REAL-S13": {
        "replaces_session_id": "REAL-S11",
        "workflow": AcceptanceWorkflow.READINESS_DASHBOARD_AND_LIFECYCLE.value,
        "replacement_reason": "STALE_UNATTENDED_SESSION",
        "original_outcome": "ABORTED",
        "original_accepted_seconds": 0,
        "replacement_authorized_by": "OWNER",
        "replacement_authorization_date": "2026-11-08",
        "replacement_reuse_prohibited": True,
    },
}

PROHIBITED_REUSE_SESSION_IDS = {"REAL-S01", "REAL-S02", "REAL-S11"}

SESSION_ID_PATTERN = r"^REAL-S([0-9]{2})$"
DEFECT_ID_PATTERN = r"^OPACC-[0-9]{8}-[0-9]{3,}$"


def get_replacement_chain(
    session_id: str,
    replacement_map: Optional[Dict[str, Any]] = None,
) -> List[str]:
    """Trace and return the predecessor lineage leading up to session_id."""
    r_map = replacement_map if replacement_map is not None else GOVERNED_SESSION_REPLACEMENT_MAP
    chain = [session_id]
    curr = session_id
    seen = {session_id}
    while curr in r_map:
        pred = r_map[curr].get("replaces_session_id")
        if not pred or pred in seen:
            break
        chain.insert(0, pred)
        seen.add(pred)
        curr = pred
    return chain


def validate_replacement_chain(
    session_id: str,
    replacement_map: Optional[Dict[str, Any]] = None,
) -> Tuple[bool, List[str], Optional[str]]:
    """Validate the predecessor replacement lineage for a replacement session."""
    r_map = replacement_map if replacement_map is not None else GOVERNED_SESSION_REPLACEMENT_MAP
    if session_id not in r_map:
        return False, [session_id], f"SESSION_NOT_A_REPLACEMENT: '{session_id}' is not in replacement governance"

    chain = get_replacement_chain(session_id, r_map)
    for i in range(len(chain) - 1):
        pred_id = chain[i]
        succ_id = chain[i + 1]
        succ_meta = r_map.get(succ_id, {})
        if succ_meta.get("replaces_session_id") != pred_id:
            return False, chain, f"CHAIN_BROKEN: {succ_id} does not directly replace {pred_id}"
    return True, chain, None
