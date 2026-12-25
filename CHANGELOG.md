# Changelog

All notable changes to this project are documented in this file.

## [1.0.0] - 2026-12-25

### Added
- **Runbook Validator** (`taci_toolkit/runbook.py`): SRE runbook completeness & shell safety linter with canonical SHA-256 attestation.
- **Incident Triage Engine** (`taci_toolkit/triage.py`): SEV1–SEV4 severity classifier and escalation SLA policy engine.
- **Packaged CLI** (`taci-cli` via `pyproject.toml` and `taci_toolkit/cli.py`): `--version`, `audit-runbook`, and `triage` commands.
- **CI & Automated Release Pipeline** (`.github/workflows/ci.yml`, `.github/workflows/release.yml`): Ruff, Bandit, pytest, wheel/sdist build, clean install smoke test, `SHA256SUMS.txt`, and GitHub Release publishing.
- **MIT License & Security Policy** (`LICENSE`, `SECURITY.md`).
