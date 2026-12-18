import json
import subprocess
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

from gemara.v1 import ControlCatalog, EvaluationLog

BASE = Path(__file__).resolve().parent

catalog = ControlCatalog.from_file(
    BASE / "control-catalog.yaml"
)

evidence = json.loads(
    (BASE / "evidence/gitleaks-summary.json")
    .read_text(encoding="utf-8")
)

commit = subprocess.check_output(
    ["git", "rev-parse", "HEAD"],
    cwd=BASE.parent,
    text=True
).strip()

if evidence["commit"] != commit:
    raise RuntimeError("Scan evidence belongs to a different commit.")

reference = catalog.metadata.id

timestamp = datetime.now(timezone.utc).strftime(
    "%Y-%m-%dT%H:%M:%SZ"
)


def aggregate(results):
    if "Failed" in results:
        return "Failed"

    if all(r == "Passed" for r in results):
        return "Passed"

    if all(r == "Not Run" for r in results):
        return "Not Run"

    return "Needs Review"


def mapping(entry_id):
    return {
        "reference-id": reference,
        "entry-id": entry_id
    }


evaluations = []

for control in catalog.controls or []:

    assessments = []

    for requirement in control.assessment_requirements:

        assessment = {
            "requirement": mapping(requirement.id),
            "description": requirement.text,
            "applicability": requirement.applicability,
            "result": "Not Run",
            "message": "No evaluator configured.",
            "steps": ["Execute requirement-specific assessment."],
            "steps-executed": 0
        }

        if requirement.id == "DEVPULSE.CTL02.AR03":

            assessment.update({
                "result": evidence["result"],
                "message": evidence["message"],

                "steps": [
                    "Execute Gitleaks secret scan."
                ],

                "steps-executed": (
                    0 if evidence["result"] == "Not Run" else 1
                ),

                "evidence": [
                    {
                        "id": "gitleaks-evidence",
                        "type": "SecretScanReport",
                        "collected-at": evidence["end"],
                        "payload": evidence
                    }
                ]
            })

            if "start" in evidence:
                assessment["start"] = evidence["start"]
                assessment["end"] = evidence["end"]

        assessments.append(assessment)

    results = [a["result"] for a in assessments]

    evaluations.append({
        "name": control.title,
        "control": mapping(control.id),
        "result": aggregate(results),
        "message": "Aggregate assessment result.",
        "assessment-logs": assessments
    })


log_data = {
    "metadata": {
        "id": f"DEVPULSE-EVAL-{uuid4()}",
        "type": "EvaluationLog",
        "gemara-version": catalog.metadata.gemara_version,
        "date": timestamp,

        "description": (
            "DevPulse security evaluation. "
            "Unexecuted assessments are explicitly marked Not Run."
        ),

        "author": {
            "id": "devpulse-evaluator",
            "name": "DevPulse Evaluator",
            "type": "Software"
        },

        "mapping-references": [
            {
                "id": reference,
                "title": catalog.title,
                "version": catalog.metadata.version
            }
        ]
    },

    "target": {
        "id": "devpulse",
        "name": "DevPulse Backend",
        "type": "Software",
        "version": commit,
        "uri": "https://github.com/Avnish666/devpulse"
    },

    "result": aggregate([
        e["result"] for e in evaluations
    ]),

    "evaluations": evaluations
}

# Validate using the Gemara Python SDK.
log = EvaluationLog.model_validate(log_data)

output = BASE / "evaluation-log.json"

output.write_text(
    log.model_dump_json(
        by_alias=True,
        exclude_none=True,
        indent=2
    ),
    encoding="utf-8"
)

print("Evaluation log generated successfully.")
print("Overall result:", log_data["result"])