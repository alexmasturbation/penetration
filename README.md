# Pentest Toolkit (Python + Bash)

Modular penetration testing toolkit for Kali Linux focused on authorized assessments.

## Legal Notice

This tool is intended **only** for legal use:
- your own systems,
- approved lab/CTF environments,
- or targets with explicit written authorization.

Do not use this toolkit against unauthorized targets.

## Features (Sprint 1)

- Recon pipeline orchestration from Python CLI
- Bash wrappers for Kali-native tools
- Dry-run mode for command preview
- Structured run artifacts (`JSON`) and reports (`Markdown`)

## Quick Start

1. Create venv and install:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

2. Run fast recon scan:

```bash
pentestkit recon --target 127.0.0.1 --profile fast
```

3. Run with targets file:

```bash
pentestkit recon --targets-file examples/targets.txt --profile fast
```

4. Dry-run mode:

```bash
pentestkit recon --target 127.0.0.1 --dry-run
```

## Output

Each run creates output in:

- `output/<timestamp>/artifacts` - step-by-step JSON
- `output/<timestamp>/report.md` - human-readable report
- `output/<timestamp>/summary.json` - machine-readable summary
- `output/<timestamp>/run.log` - execution logs
