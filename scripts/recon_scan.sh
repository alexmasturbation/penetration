#!/usr/bin/env bash
set -u

step="${1:-}"
targets_csv="${2:-}"
ports="${3:-}"
profile="${4:-}"

if [[ -z "$step" ]]; then
  echo "Usage: $0 <discovery|scan|enum> <targets_csv> [ports] [profile]" >&2
  exit 2
fi

if [[ -z "$targets_csv" ]]; then
  echo "No targets provided" >&2
  exit 2
fi

IFS=',' read -r -a targets <<< "$targets_csv"

run_nmap_discovery() {
  local cmd=(nmap -sn)
  cmd+=("${targets[@]}")
  "${cmd[@]}"
}

run_nmap_scan() {
  local cmd=(nmap -sS -Pn -T4 -p "$ports")
  if [[ "$profile" == "full" ]]; then
    cmd=(nmap -sS -Pn -T3 -p "$ports")
  fi
  cmd+=("${targets[@]}")
  "${cmd[@]}"
}

run_nmap_enum() {
  local cmd=(nmap -sV -Pn --version-light -p "$ports")
  cmd+=("${targets[@]}")
  "${cmd[@]}"
}

case "$step" in
  discovery)
    run_nmap_discovery
    ;;
  scan)
    run_nmap_scan
    ;;
  enum)
    run_nmap_enum
    ;;
  *)
    echo "Unknown step: $step" >&2
    exit 2
    ;;
esac
