"""
EPR Data Migration Quality Monitor
Demonstrates: data migration pipeline validation, HL7/FHIR alignment, ETL quality checks,
reconciliation reporting, and DSPT-compliant audit trail generation for NHS EPR implementation.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sample_data import (
    generate_migration_records,
    generate_reconciliation_summary,
    generate_audit_trail,
)

st.set_page_config(page_title="EPR Data Migration Quality Monitor", layout="wide", page_icon="🏥")

# ── Data ──────────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    records = generate_migration_records(300)
    summary = generate_reconciliation_summary(records)
    audit = generate_audit_trail(records)
    return pd.DataFrame(records), summary, pd.DataFrame(audit)

df, summary, audit_df = load_data()

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🏥 EPR Data Migration Quality Monitor")
st.caption("Chesterfield Royal Hospital NHS FT | Derbyshire Support and Facilities Services Ltd")
st.markdown("Demonstrates data migration ETL pipeline validation, HL7/FHIR alignment, and DSPT-compliant audit trail generation for NHS Electronic Patient Record implementation.")
st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Migration Dashboard",
    "🔍 ETL Validation Detail",
    "📋 Reconciliation Report",
    "🔒 Audit Trail (DSPT)"
])

# ── Tab 1: Migration Dashboard ────────────────────────────────────────────────
with tab1:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Records Migrated", f"{summary['total_records']:,}")
    col2.metric("Passed Validation", f"{summary['passed']:,}", delta=f"{summary['pass_rate_pct']}%")
    col3.metric("Failed Validation", f"{summary['failed']:,}", delta=f"-{round(100-summary['pass_rate_pct'],1)}%", delta_color="inverse")
    col4.metric("Duplicate Records", str(summary['duplicates']))

    st.subheader("Validation Status by Source System")
    source_df = pd.DataFrame([
        {
            "Source System": src,
            "Total": vals["total"],
            "Passed": vals["passed"],
            "Failed": vals["failed"],
            "Pass Rate (%)": round(vals["passed"] / vals["total"] * 100, 1) if vals["total"] > 0 else 0,
        }
        for src, vals in summary["by_source_system"].items()
    ])
    fig = px.bar(source_df, x="Source System", y=["Passed", "Failed"],
                 barmode="stack", color_discrete_map={"Passed": "#2ecc71", "Failed": "#e74c3c"},
                 title="Migration Records — Pass/Fail by Source System")
    st.plotly_chart(fig, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        status_counts = df["validation_status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        fig2 = px.pie(status_counts, names="Status", values="Count",
                      title="Validation Status Distribution",
                      color_discrete_sequence=px.colors.qualitative.Set2)
        st.plotly_chart(fig2, use_container_width=True)
    with col_b:
        hl7_counts = df["hl7_message_type"].value_counts().reset_index()
        hl7_counts.columns = ["HL7 Message Type", "Count"]
        fig3 = px.bar(hl7_counts, x="HL7 Message Type", y="Count",
                      title="HL7 Message Types in Migration Batch",
                      color="Count", color_continuous_scale="Blues")
        st.plotly_chart(fig3, use_container_width=True)

# ── Tab 2: ETL Validation Detail ──────────────────────────────────────────────
with tab2:
    st.subheader("ETL Validation Error Analysis")
    failed_df = df[df["validation_status"] != "PASS"].copy()

    if failed_df.empty:
        st.success("All records passed ETL validation.")
    else:
        st.warning(f"{len(failed_df)} records failed ETL validation")
        error_counts = failed_df["error_detail"].value_counts().reset_index()
        error_counts.columns = ["Error Type", "Count"]
        fig4 = px.bar(error_counts, x="Count", y="Error Type", orientation="h",
                      title="ETL Validation Error Breakdown",
                      color="Count", color_continuous_scale="Reds")
        st.plotly_chart(fig4, use_container_width=True)

    st.subheader("FHIR Resource Type Distribution")
    fhir_counts = df["fhir_resource"].value_counts().reset_index()
    fhir_counts.columns = ["FHIR Resource", "Count"]
    fig5 = px.bar(fhir_counts, x="FHIR Resource", y="Count",
                  title="FHIR R4 Resources in Migration Batch",
                  color="FHIR Resource")
    st.plotly_chart(fig5, use_container_width=True)

    st.subheader("SNOMED CT Diagnosis Distribution")
    snomed_df = df.groupby("snomed_description")["record_id"].count().reset_index()
    snomed_df.columns = ["SNOMED CT Description", "Records"]
    st.dataframe(snomed_df.sort_values("Records", ascending=False), use_container_width=True)

    with st.expander("View Failed Records"):
        st.dataframe(
            failed_df[["record_id", "source_system", "hl7_message_type", "fhir_resource", "validation_status", "error_detail"]],
            use_container_width=True
        )

# ── Tab 3: Reconciliation Report ──────────────────────────────────────────────
with tab3:
    st.subheader("Data Migration Reconciliation Report")
    st.info("Reconciliation confirms data integrity between source systems and the target EPR. Required for NHS information governance and DSPT compliance.")

    recon_data = []
    for src, vals in summary["by_source_system"].items():
        recon_data.append({
            "Source System": src,
            "Records Extracted": vals["total"],
            "Records Validated": vals["passed"],
            "Failures": vals["failed"],
            "Pass Rate (%)": round(vals["passed"] / vals["total"] * 100, 1),
            "Status": "✅ PASS" if vals["passed"] / vals["total"] >= 0.9 else "⚠️ REVIEW",
        })
    recon_df = pd.DataFrame(recon_data)
    st.dataframe(recon_df, use_container_width=True)

    st.subheader("Migration Timeline")
    timeline_df = df.copy()
    timeline_df["migration_date"] = pd.to_datetime(timeline_df["migration_date"])
    daily = timeline_df.groupby(["migration_date", "validation_status"])["record_id"].count().reset_index()
    daily.columns = ["Date", "Status", "Count"]
    fig6 = px.line(daily, x="Date", y="Count", color="Status",
                   title="Daily Migration Record Counts by Validation Status",
                   color_discrete_map={"PASS": "#27ae60", "FAIL_MISSING": "#e67e22",
                                       "FAIL_FORMAT": "#e74c3c", "FAIL_DUPLICATE": "#8e44ad"})
    st.plotly_chart(fig6, use_container_width=True)

# ── Tab 4: Audit Trail (DSPT) ─────────────────────────────────────────────────
with tab4:
    st.subheader("DSPT-Compliant Audit Trail")
    st.success("All migration events are logged with DSPT compliance flags and GDPR lawful basis.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Audit Events", f"{len(audit_df):,}")
    col2.metric("DSPT Compliant", f"{audit_df['dspt_compliant'].sum():,}", delta="100%")
    col3.metric("GDPR Lawful Basis", "NHS Treatment & Care")

    st.dataframe(
        audit_df[["audit_id", "record_id", "event", "source", "status", "timestamp", "dspt_compliant", "gdpr_lawful_basis"]].head(50),
        use_container_width=True
    )

    st.download_button(
        label="📥 Download Full Audit Trail (CSV)",
        data=audit_df.to_csv(index=False),
        file_name="epr_migration_audit_trail.csv",
        mime="text/csv",
    )
