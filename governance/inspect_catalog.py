from pathlib import Path
from gemara.v1 import ControlCatalog, SCHEMA_VERSION

BASE_DIR = Path(__file__).resolve().parent

catalog = ControlCatalog.from_file(
    BASE_DIR / "control-catalog.yaml"
)

print("SDK schema version:", SCHEMA_VERSION)
print("Catalog:", catalog.title)
print("Catalog ID:", catalog.metadata.id)
print("Version:", catalog.metadata.version)

controls = catalog.controls or []

print("Total controls:", len(controls))

total_requirements = 0

for control in controls:
    print("\nControl:", control.id)
    print("Title:", control.title)
    print("Objective:", control.objective)

    for requirement in control.assessment_requirements:
        print("  ID:", requirement.id)
        print("  Requirement:", requirement.text)
        print("  Applies to:", requirement.applicability)

        total_requirements += 1

print("\nTotal requirements:", total_requirements)