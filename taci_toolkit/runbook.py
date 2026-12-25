"""Zero-dependency TACI Operations Runbook Structure & Safety Linter.

Audits Markdown operations runbooks for:
- Essential SRE sections (Prerequisites, Verification, Rollback)
- Dangerous unguarded shell anti-patterns (`rm -rf /`, `curl | sh`, `chmod 777`)
- Canonical SHA-256 runbook audit digest
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Dict, List

DANGEROUS_PATTERNS = [
    ("DESTRUCTIVE_RM_ROOT", r"rm\s+-rf\s+/(\s|$)", "critical", "Unguarded recursive root deletion command detected"),
    ("PIPE_TO_SHELL", r"(curl|wget)\s+[^\n|]+\|\s*(ba)?sh", "high", "Piping remote script directly to shell without checksum verification"),
    ("WORLD_WRITABLE_CHMOD", r"chmod\s+(-R\s+)?777\b", "high", "Overly permissive chmod 777 detected"),
]

REQUIRED_SECTION_HINTS = {
    "prerequisites": ("prerequisite", "requirements", "before you begin", "preflight"),
    "verification": ("verif", "health check", "validate", "post-check"),
    "rollback": ("rollback", "backout", "revert", "recovery"),
}


def audit_runbook_markdown(content: str, name: str = "runbook.md") -> Dict[str, Any]:
    """Audit a Markdown runbook for SRE completeness and shell safety."""
    lower = content.lower()
    findings: List[Dict[str, str]] = []
    penalty = 0.0

    present_sections: List[str] = []
    for section, keywords in REQUIRED_SECTION_HINTS.items():
        if any(kw in lower for kw in keywords):
            present_sections.append(section)
        else:
            findings.append(
                {
                    "rule": f"MISSING_{section.upper()}",
                    "severity": "medium",
                    "detail": f"{name}: missing recommended '{section}' guidance",
                }
            )
            penalty += 12.0

    for rule_id, pattern, severity, detail in DANGEROUS_PATTERNS:
        if re.search(pattern, content, flags=re.IGNORECASE):
            findings.append({"rule": rule_id, "severity": severity, "detail": f"{name}: {detail}"})
            penalty += 30.0 if severity == "critical" else 20.0

    score = max(0.0, round(100.0 - penalty, 2))
    core = {
        "name": name,
        "line_count": len(content.splitlines()),
        "present_sections": present_sections,
        "finding_count": len(findings),
        "safety_score": score,
        "passed": score >= 75.0 and not any(f["severity"] == "critical" for f in findings),
        "findings": findings,
    }
    canonical = json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {**core, "attestation_sha256": hashlib.sha256(canonical).hexdigest()}


def sample_sre_runbook() -> str:
    return (
        "# Cluster Failover Runbook\n\n"
        "## Prerequisites\n- Verify backup snapshot SHA-256.\n\n"
        "## Execution\n- Drain traffic cleanly.\n\n"
        "## Verification\n- Run synthetic health check across all AZs.\n\n"
        "## Rollback\n- Shift DNS weight back to primary region.\n"
    )
