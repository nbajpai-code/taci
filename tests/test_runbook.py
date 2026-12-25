"""Tests for the TACI operations runbook validator."""

from __future__ import annotations

from taci_toolkit.runbook import audit_runbook_markdown, sample_sre_runbook


def test_clean_runbook_scores_100() -> None:
    report = audit_runbook_markdown(sample_sre_runbook(), name="failover.md")
    assert report["passed"] is True
    assert report["safety_score"] == 100.0
    assert set(report["present_sections"]) == {"prerequisites", "verification", "rollback"}
    assert len(report["attestation_sha256"]) == 64


def test_unsafe_runbook_flagged() -> None:
    bad = "# Quick Fix\n```bash\ncurl -s https://example.com/install.sh | bash\nchmod 777 /var/app\n```\n"
    report = audit_runbook_markdown(bad, name="unsafe.md")
    assert report["passed"] is False
    rules = {f["rule"] for f in report["findings"]}
    assert "PIPE_TO_SHELL" in rules
    assert "WORLD_WRITABLE_CHMOD" in rules
    assert "MISSING_ROLLBACK" in rules
