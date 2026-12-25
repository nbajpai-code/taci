"""Zero-dependency TACI Incident Severity Triage & Escalation SLA Engine.

Classifies infrastructure & service incidents into SEV1-SEV4 based on customer
impact, blast radius, and error-budget burn rate, prescribes response SLAs, and
emits a deterministic SHA-256 incident triage record.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any, Dict


@dataclass(frozen=True)
class IncidentSignal:
    incident_id: str
    service: str
    affected_users_pct: float
    error_rate_pct: float
    revenue_impacting: bool = False
    security_breach_suspected: bool = False


SLA_POLICIES = {
    "SEV1": {"ack_minutes": 5, "update_cadence_minutes": 15, "page_ic": True, "bridge_required": True},
    "SEV2": {"ack_minutes": 15, "update_cadence_minutes": 30, "page_ic": True, "bridge_required": True},
    "SEV3": {"ack_minutes": 60, "update_cadence_minutes": 120, "page_ic": False, "bridge_required": False},
    "SEV4": {"ack_minutes": 240, "update_cadence_minutes": 1440, "page_ic": False, "bridge_required": False},
}


def triage_incident(sig: IncidentSignal) -> Dict[str, Any]:
    """Classify an incident signal into SEV1-SEV4 with SLA policy and SHA-256 attestation."""
    if not (0.0 <= sig.affected_users_pct <= 100.0) or not (0.0 <= sig.error_rate_pct <= 100.0):
        raise ValueError("affected_users_pct and error_rate_pct must be between 0 and 100")

    if sig.security_breach_suspected or sig.affected_users_pct >= 25.0 or (sig.revenue_impacting and sig.error_rate_pct >= 5.0):
        severity = "SEV1"
    elif sig.affected_users_pct >= 5.0 or sig.error_rate_pct >= 2.0 or sig.revenue_impacting:
        severity = "SEV2"
    elif sig.affected_users_pct >= 1.0 or sig.error_rate_pct >= 0.5:
        severity = "SEV3"
    else:
        severity = "SEV4"

    core = {
        "signal": asdict(sig),
        "severity": severity,
        "sla_policy": SLA_POLICIES[severity],
    }
    canonical = json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {**core, "attestation_sha256": hashlib.sha256(canonical).hexdigest()}
