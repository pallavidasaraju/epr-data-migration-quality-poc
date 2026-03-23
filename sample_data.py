"""
EPR Data Migration Quality Monitor — Synthetic Data Generator
Generates realistic NHS clinical migration test datasets for EPR implementation validation.
"""
from __future__ import annotations
import random
from datetime import datetime, timedelta
from typing import Any


WARDS = ["Cardiology", "Orthopaedics", "Oncology", "A&E", "Radiology", "Pathology", "Pharmacy"]
SYSTEMS = ["Legacy PAS", "Legacy EPR v1", "Paper Records", "Pathology LIMS", "Pharmacy TrakCare"]
SNOMED_CODES = {
    "73211009": "Diabetes mellitus",
    "44054006": "Diabetes mellitus type 2",
    "38341003": "Hypertensive disorder",
    "84114007": "Heart failure",
    "195967001": "Asthma",
}
HL7_SEGMENT_TYPES = ["ADT^A01", "ADT^A08", "ORU^R01", "ORM^O01", "RDS^O13"]
FHIR_RESOURCES = ["Patient", "Encounter", "Observation", "MedicationRequest", "Condition"]
VALIDATION_STATUSES = ["PASS", "PASS", "PASS", "FAIL_MISSING", "FAIL_FORMAT", "FAIL_DUPLICATE"]


def random_nhs_number() -> str:
    """Generate synthetic NHS-style number."""
    return "".join([str(random.randint(0, 9)) for _ in range(10)])


def random_date(start_days_ago: int = 365, end_days_ago: int = 0) -> datetime:
    days = random.randint(end_days_ago, start_days_ago)
    return datetime.now() - timedelta(days=days)


def generate_migration_records(n: int = 200) -> list[dict[str, Any]]:
    records = []
    for i in range(n):
        source = random.choice(SYSTEMS)
        snomed_code = random.choice(list(SNOMED_CODES.keys()))
        migration_date = random_date(30, 0)
        status = random.choice(VALIDATION_STATUSES)
        records.append({
            "record_id": f"MIG-{i+1:05d}",
            "nhs_number": random_nhs_number(),
            "source_system": source,
            "target_system": "New EPR (System C Careflow)",
            "hl7_message_type": random.choice(HL7_SEGMENT_TYPES),
            "fhir_resource": random.choice(FHIR_RESOURCES),
            "snomed_code": snomed_code,
            "snomed_description": SNOMED_CODES[snomed_code],
            "ward": random.choice(WARDS),
            "migration_date": migration_date.strftime("%Y-%m-%d"),
            "validation_status": status,
            "error_detail": _error_detail(status),
            "is_duplicate": status == "FAIL_DUPLICATE",
            "audit_timestamp": migration_date.strftime("%Y-%m-%dT%H:%M:%S"),
        })
    return records


def _error_detail(status: str) -> str:
    if status == "PASS":
        return ""
    elif status == "FAIL_MISSING":
        return random.choice(["Missing NHS number", "Missing SNOMED code", "Missing encounter date"])
    elif status == "FAIL_FORMAT":
        return random.choice(["Invalid HL7 segment", "FHIR schema mismatch", "Date format error"])
    elif status == "FAIL_DUPLICATE":
        return "Duplicate record detected — same NHS number + encounter date"
    return ""


def generate_reconciliation_summary(records: list[dict]) -> dict[str, Any]:
    total = len(records)
    passed = sum(1 for r in records if r["validation_status"] == "PASS")
    failed = total - passed
    by_source = {}
    for r in records:
        src = r["source_system"]
        if src not in by_source:
            by_source[src] = {"total": 0, "passed": 0, "failed": 0}
        by_source[src]["total"] += 1
        if r["validation_status"] == "PASS":
            by_source[src]["passed"] += 1
        else:
            by_source[src]["failed"] += 1
    return {
        "total_records": total,
        "passed": passed,
        "failed": failed,
        "pass_rate_pct": round(passed / total * 100, 1),
        "by_source_system": by_source,
        "duplicates": sum(1 for r in records if r["is_duplicate"]),
    }


def generate_audit_trail(records: list[dict]) -> list[dict]:
    audit = []
    for r in records:
        audit.append({
            "audit_id": f"AUD-{r['record_id']}",
            "record_id": r["record_id"],
            "event": "DATA_MIGRATION_VALIDATION",
            "source": r["source_system"],
            "target": r["target_system"],
            "status": r["validation_status"],
            "timestamp": r["audit_timestamp"],
            "dspt_compliant": True,
            "gdpr_lawful_basis": "NHS treatment and care provision",
        })
    return audit


if __name__ == "__main__":
    records = generate_migration_records(200)
    summary = generate_reconciliation_summary(records)
    print(f"Generated {len(records)} migration records")
    print(f"Pass rate: {summary['pass_rate_pct']}%")
    print(f"Duplicates: {summary['duplicates']}")
