# Pentest Toolkit (Python + Bash)

Modular penetration testing toolkit for Kali Linux.

## Features

### Project Management
- **Project-based organization** - Each pentest is a separate project with full context
- **Scope management** - Track IPs, domains, CIDR ranges, and URLs
- **Status tracking** - Monitor project progress through phases
- **Findings management** - Track vulnerabilities with severity and CVE data

### Reconnaissance
- Recon pipeline orchestration from Python CLI
- Bash wrappers for Kali-native tools (nmap)
- Dry-run mode for command preview
- Structured run artifacts (JSON) and reports (Markdown)

### Vulnerability Scanning
- Automated vulnerability detection from nmap output
- Database of 20+ known vulnerability patterns
- CVE and CVSS tracking
- Web application vulnerability scanner

### Authentication & Authorization
- OAuth2 provider with access/refresh tokens
- User management with roles (admin, auditor, user, guest)
- Permission-based access control
- Secure password hashing (PBKDF2)

### Reporting
- Project-specific reports (Markdown/JSON)
- Executive summaries
- Findings by severity
- Export capabilities

## Installation

Рекомендуемый способ установки на Kali Linux (и другие Linux-дистрибутивы) через `pipx`.
Это установит утилиту глобально и изолированно, после чего вы сможете вызывать `pentestkit` из любого контекста (как `nmap` или `msfvenom`).

```bash
# 1. Установите pipx, если он еще не установлен:
sudo apt update && sudo apt install -y pipx
pipx ensurepath

# 2. Установите пакет
pipx install .
```

## Quick Start

### 1. Create a project
```bash
pentestkit project create --name "Acme Corp Pentest" --client "Acme Corp" --targets 192.168.1.0/24 example.com
```

### 2. Run reconnaissance
```bash
pentestkit recon --target 192.168.1.1 --profile fast --project-id <PROJECT_ID>
```

### 3. Add findings manually
```bash
pentestkit findings add <PROJECT_ID> --title "Outdated OpenSSH" --severity medium --target 192.168.1.1 --port 22 --cve CVE-2021-1234
```

### 4. List projects
```bash
pentestkit project list
```

### 5. Generate report
```bash
pentestkit report generate <PROJECT_ID> --output report.md
```

## Commands

### Project Management
```bash
# Create project
pentestkit project create --name "Name" --client "Client" --targets <targets>

# List projects
pentestkit project list
pentestkit project list --format json
pentestkit project list --status recon

# Show project details
pentestkit project info <PROJECT_ID>

# Update status
pentestkit project status <PROJECT_ID> --status enumeration

# Delete project
pentestkit project delete <PROJECT_ID> --force
```

### Reconnaissance
```bash
# Single target
pentestkit recon --target 192.168.1.1 --profile fast

# Multiple targets
pentestkit recon --targets-file targets.txt --profile full

# Dry run
pentestkit recon --target 192.168.1.1 --dry-run

# With project linking
pentestkit recon --target 192.168.1.1 --project-id <PROJECT_ID>
```

### Findings Management
```bash
# Add finding
pentestkit findings add <PROJECT_ID> \
  --title "SQL Injection" \
  --severity critical \
  --target 192.168.1.1 \
  --port 80 \
  --cve CVE-2021-12345 \
  --cvss 9.8

# List findings
pentestkit findings list <PROJECT_ID>
pentestkit findings list <PROJECT_ID> --severity high --format json

# Export findings
pentestkit findings export <PROJECT_ID> --output findings.json
```

### Vulnerability Scanning
```bash
# Scan nmap output for vulnerabilities
pentestkit scan vuln output/artifacts/scan.json --output vulns.json
```

### Reporting
```bash
# Generate markdown report
pentestkit report generate <PROJECT_ID> --output report.md

# Generate JSON report
pentestkit report generate <PROJECT_ID> --output report.json --format json
```

## Project Structure

When you create a project, the following structure is created:

```
projects/
└── <project_id>/
    ├── project.json          # Main project file
    ├── scope/
    ├── recon/
    ├── enum/
    ├── exploit/
    ├── findings/
    │   └── findings.json
    ├── screenshots/
    ├── exploits/
    ├── loot/
    └── reports/
```

## Output Directories

Each recon run creates:

```
output/<timestamp>/
├── artifacts/
│   ├── discovery.json
│   ├── scan.json
│   └── enum.json
├── report.md           # Human-readable report
├── summary.json        # Machine-readable summary
└── run.log           # Execution logs
```

## Dependencies

Required tools (install on Kali):
```bash
sudo apt update && sudo apt install -y nmap
```

## Configuration

Database location: `projects/pentestkit.db`
Auth data location: `data/`

## License

MIT License - See LICENSE file for details.
