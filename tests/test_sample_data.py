"""Tests for EPR Data Migration Quality Monitor sample data."""
import pytest
from sample_data import (
    generate_migration_records,
    generate_reconciliation_summary,
    generate_audit_trail,
    random_nhs_number,
)


def test_nhs_number_format():
    nhs = random_nhs_number()
    assert len(nhs) == 10
    assert nhs.isdigit()


def test_generate_migration_records_count():
    records = generate_migration_records(50)
    assert len(records) == 50


def test_migration_record_fields():
    records = generate_migration_records(10)
    required_fields = [
        "record_id", "nhs_number", "source_system", "target_system",
        "hl7_message_type", "fhir_resource", "snomed_code", "snomed_description",
        "ward", "migration_date", "validation_status", "error_detail",
        "is_duplicate", "audit_timestamp",
    ]
    for record in records:
        for field in required_fields:
            assert field in record, f"Missing field: {field}"


def test_validation_statuses_valid():
    valid_statuses = {"PASS", "FAIL_MISSING", "FAIL_FORMAT", "FAIL_DUPLICATE"}
    records = generate_migration_records(100)
    for r in records:
        assert r["validation_status"] in valid_statuses


def test_hl7_message_types():
    valid_hl7 = {"ADT^A01", "ADT^A08", "ORU^R01", "ORM^O01", "RDS^O13"}
    records = generate_migration_records(50)
    for r in records:
        assert r["hl7_message_type"] in valid_hl7


def test_fhir_resources():
    valid_fhir = {"Patient", "Encounter", "Observation", "MedicationRequest", "Condition"}
    records = generate_migration_records(50)
    for r in records:
        assert r["fhir_resource"] in valid_fhir


def test_duplicate_flag_matches_status():
    records = generate_migration_records(100)
    for r in records:
        if r["validation_status"] == "FAIL_DUPLICATE":
            assert r["is_duplicate"] is True
        else:
            assert r["is_duplicate"] is False


def test_reconciliation_summary_structure():
    records = generate_migration_records(100)
    summary = generate_reconciliation_summary(records)
    assert "total_records" in summary
    assert "passed" in summary
    assert "failed" in summary
    assert "pass_rate_pct" in summary
    assert "by_source_system" in summary
    assert "duplicates" in summary


def test_reconciliation_totals_match():
    records = generate_migration_records(100)
    summary = generate_reconciliation_summary(records)
    assert summary["total_records"] == 100
    assert summary["passed"] + summary["failed"] == 100


def test_pass_rate_range():
    records = generate_migration_records(200)
    summary = generate_reconciliation_summary(records)
    assert 0.0 <= summary["pass_rate_pct"] <= 100.0


def test_audit_trail_count_matches():
    records = generate_migration_records(60)
    audit = generate_audit_trail(records)
    assert len(audit) == 60


def test_audit_trail_fields():
    records = generate_migration_records(10)
    audit = generate_audit_trail(records)
    for entry in audit:
        assert "audit_id" in entry
        assert "event" in entry
        assert entry["event"] == "DATA_MIGRATION_VALIDATION"
        assert entry["dspt_compliant"] is True
        assert "gdpr_lawful_basis" in entry


def test_audit_dspt_always_compliant():
    records = generate_migration_records(100)
    audit = generate_audit_trail(records)
    for entry in audit:
        assert entry["dspt_compliant"] is True


def test_source_system_breakdown():
    records = generate_migration_records(100)
    summary = generate_reconciliation_summary(records)
    for src, vals in summary["by_source_system"].items():
        assert vals["total"] == vals["passed"] + vals["failed"]
        assert isinstance(src, str)
