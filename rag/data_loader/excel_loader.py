import pandas as pd


SECTION_COLUMN_MAP = {
    "Key Data": [
        "Project Id",
        "Project Name",
        "Project Description",
        "Product Name",
        "Project Type",
        "Project Status",
        "Project Life cycle",
        "Start Date",
        "PLANNED END DATE",
        "ACTUAL END DATE",
        "Location",
        "Segment",
        "Sub Segment",
        "Project Category",
        "PROCESS CATEGORY",
        "PROJECTMANAGER",
        "PROJECT QUALITY MANAGER",
        "TEST MANAGER",
        "CONFIGURATION MANAGER",
        "OSS MANAGER",
        "BUSINESS ADMINISTRATION",
        "FTE COUNT",
    ],
    "Work Packages": [
        "Project Scope",
        "Project Category",
        "PROCESS CATEGORY",
        "Project Life cycle",
        "SDS COACH",
        "CPO",
        "QualityGate",
        "MaturityLevel",
        "Platform",
        "LinkedId",
    ],
    "Agreement": [
        "COMMERCIAL ID",
        "PURCHASE ORDER",
        "COST CENTER",
        "BUSINESS ADMINISTRATION",
        "PARTNER ORGANIZATION",
        "PARTNER COUNTRY",
        "PARTNER CITY",
        "PARTNER NAME",
        "PARTNER PHONE",
        "PARTNER ADDRESS",
        "PARTNER EMAIL",
        "IS EXTERNAL CUSTOMER INVOLVED",
    ],
    "Security & Safety": [
        "INTEGRITY",
        "AVAILABLITY",
        "CONFIDENTIALITY",
        "OVERALLRATING",
        "Cybersecurity Scenario",
        "PSS Classification",
        "PSSStatus",
        "PSSE Responsibility",
        "PSS Segment Representative",
        "Count of PSSEs in India",
        "IS NUCLEAR OR MILITARY",
        "IS SIEMENS EXPT INVOLVED",
        "ISDUEL USE CRITICAL CLASS",
        "IsAuditable",
    ],
    "EX": [
        "FOREIGN COUNTRY INVOLVED",
        "ISUS INVOLVED",
        "IS DEVP SOFTWARE SHARED",
        "AWV",
        "AWVCUS",
        "AL",
        "ECCL",
        "ECCStatus",
        "REASON FOR CLASS",
        "COUNTRY RESTRICTIONS",
        "TECHNOLOGY RESTRICTIONS",
    ],
    "Links": [
        "LinkedId",
        "Platform",
        "COMMERCIAL ID",
        "PURCHASE ORDER",
        "COST CENTER",
    ],
}


def _as_display(value):
    if pd.isna(value):
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value).strip()


def _build_tab_sections(row):
    sections = {}
    for section_name, columns in SECTION_COLUMN_MAP.items():
        items = []
        for column in columns:
            value = _as_display(row.get(column))
            if not value:
                continue
            items.append({"label": column, "value": value})
        sections[section_name] = items
    return sections


def load_projects_from_excel(file_path):

    # ✅ Read correct sheet
    df = pd.read_excel(file_path, sheet_name="Insight Live Projects")

    # Clean column names
    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.replace(r'\s+', ' ', regex=True)
    )

    print("📊 Columns:", df.columns.tolist())

    return df


def get_project_list(df):
    return df["Project Name"].dropna().unique().tolist()


def get_project_context(df, project_name):

    row = df[df["Project Name"] == project_name].iloc[0]
    raw_fields = {}
    for column in df.columns:
        value = _as_display(row.get(column))
        if not value:
            continue
        raw_fields[str(column)] = value

    return {
        "project_name": row.get("Project Name"),
        "customer": row.get("Customer") if "Customer" in df.columns else "",
        "domain": row.get("Segment"),
        "project_scope": row.get("Project Scope"),
        "delivery_model": "Agile",
        "criticality": row.get("OVERALLRATING"),
        "team_size": row.get("FTE COUNT"),
        "process_category": row.get("PROCESS CATEGORY", "Task based Projects"),
        "raw_fields": raw_fields,
        "tab_sections": _build_tab_sections(row),
    }