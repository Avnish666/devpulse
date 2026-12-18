import json
import subprocess
from pathlib import Path
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent

EVIDENCE = BASE / "evidence"
EVIDENCE.mkdir(exist_ok=True)

REPORT = EVIDENCE / "gitleaks-report.json"
SUMMARY = EVIDENCE / "gitleaks-summary.json"

# Prevent stale reports from being reused.
REPORT.unlink(missing_ok=True)
SUMMARY.unlink(missing_ok=True)


def now():
    return datetime.now(timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )


commit = subprocess.check_output(
    ["git", "rev-parse", "HEAD"],
    cwd=ROOT,
    text=True
).strip()

summary = {
    "tool": "Gitleaks",
    "commit": commit,
    "scope": "Available committed Git history",
    "start": now(),
    "exit_code": None,
    "findings": None,
    "result": "Unknown"
}

try:
    process = subprocess.run(
        [
            "gitleaks",
            "git",
            "--log-opts=--all",
            "--redact=100",
            "--exit-code=10",
            "--report-format=json",
            f"--report-path={REPORT}",
            "."
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=300
    )

    summary["exit_code"] = process.returncode

    # Read findings without exposing secret values.
    if REPORT.exists():
        findings = json.loads(
            REPORT.read_text(encoding="utf-8")
        )

        if findings is None:
            summary["findings"] = 0
        elif isinstance(findings, list):
            summary["findings"] = len(findings)

    if process.returncode == 0 and summary["findings"] == 0:
        summary["result"] = "Passed"
        summary["message"] = "No potential secret findings."

    elif process.returncode == 10 and summary["findings"]:
        summary["result"] = "Failed"
        summary["message"] = "Potential secret findings require review."

    else:
        summary["message"] = "Scan failed or evidence was incomplete."

except FileNotFoundError:
    summary["result"] = "Not Run"
    summary["message"] = "Gitleaks executable was not found."
    summary.pop("start")

except (OSError, ValueError, subprocess.TimeoutExpired):
    summary["message"] = "Scan could not be completed reliably."

summary["end"] = now()

SUMMARY.write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

print(json.dumps(summary, indent=2))