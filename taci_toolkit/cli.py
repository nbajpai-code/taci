"""Command-line interface for taci-toolkit (runbook auditor & incident triage)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from taci_toolkit import __version__
from taci_toolkit.runbook import audit_runbook_markdown, sample_sre_runbook
from taci_toolkit.triage import IncidentSignal, triage_incident


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="taci-cli",
        description="TACI Operations Runbook Validator & Incident Severity Triage CLI",
    )
    parser.add_argument("--version", action="version", version=f"taci-cli {__version__}")

    sub = parser.add_subparsers(dest="command")
    sub.add_parser("audit-runbook", help="Run sample SRE runbook completeness & safety audit")

    tri_p = sub.add_parser("triage", help="Classify an incident signal into SEV1-SEV4")
    tri_p.add_argument("--service", default="payments-api")
    tri_p.add_argument("--users-pct", type=float, default=12.0)
    tri_p.add_argument("--error-pct", type=float, default=4.5)

    args = parser.parse_args(argv)
    if args.command == "audit-runbook":
        result = audit_runbook_markdown(sample_sre_runbook(), name="failover.md")
    elif args.command == "triage":
        result = triage_incident(IncidentSignal("INC-CLI", args.service, args.users_pct, args.error_pct))
    else:
        parser.print_help()
        return 0

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
