"""Tests for TACI incident severity triage and SLA escalation engine."""

from __future__ import annotations

import pytest

from taci_toolkit.triage import IncidentSignal, triage_incident


def test_sev1_and_sev3_classification() -> None:
    s1 = triage_incident(IncidentSignal("INC-101", "payments-api", 30.0, 12.0, revenue_impacting=True))
    assert s1["severity"] == "SEV1"
    assert s1["sla_policy"]["ack_minutes"] == 5
    assert len(s1["attestation_sha256"]) == 64

    s3 = triage_incident(IncidentSignal("INC-102", "docs-cdn", 1.5, 0.2))
    assert s3["severity"] == "SEV3"
    assert s3["sla_policy"]["page_ic"] is False


def test_invalid_percentages_rejected() -> None:
    with pytest.raises(ValueError):
        triage_incident(IncidentSignal("INC-BAD", "svc", 150.0, 0.0))
