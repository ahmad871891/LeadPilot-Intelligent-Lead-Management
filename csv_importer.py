import re
import pandas as pd

from lead_manager import add_lead


REQUIRED_COLUMNS = [
    "company_name",
    "contact_name",
    "email"
]

OPTIONAL_COLUMNS = [
    "phone",
    "website",
    "industry",
    "source",
    "summary",
    "status"
]

VALID_STATUSES = {
    "new": "New",
    "contacted": "Contacted",
    "qualified": "Qualified",
    "converted": "Converted"
}


def clean_value(value):
    """Safely convert CSV values into clean strings."""
    if pd.isna(value):
        return ""
    return str(value).strip()


def import_leads_from_csv(uploaded_file):
    """Validate and import leads from a CSV file."""

    report = {
        "imported": 0,
        "duplicates": 0,
        "rejected": 0,
        "details": []
    }

    try:
        df = pd.read_csv(
            uploaded_file,
            encoding="utf-8-sig"
        )
    except Exception as error:
        raise ValueError(
            f"Unable to read CSV file: {error}"
        ) from error

    if df.empty:
        raise ValueError("The uploaded CSV file is empty.")

    df.columns = [
        str(column).replace("\ufeff", "").strip().lower()
        for column in df.columns
    ]

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )

    for column in OPTIONAL_COLUMNS:
        if column not in df.columns:
            df[column] = ""

    for index, row in df.iterrows():

        row_number = index + 2

        company = clean_value(row["company_name"])
        contact = clean_value(row["contact_name"])
        email = clean_value(row["email"]).lower()

        phone = clean_value(row["phone"])
        website = clean_value(row["website"])
        industry = clean_value(row["industry"])
        source = clean_value(row["source"]) or "CSV Import"
        summary = clean_value(row["summary"])

        raw_status = clean_value(row["status"]).lower()
        status = VALID_STATUSES.get(raw_status, "New")

        if not company or not contact or not email:
            report["rejected"] += 1
            report["details"].append({
                "row": row_number,
                "email": email,
                "status": "Rejected",
                "reason": "Missing required information"
            })
            continue

        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.fullmatch(email_pattern, email):
            report["rejected"] += 1
            report["details"].append({
                "row": row_number,
                "email": email,
                "status": "Rejected",
                "reason": "Invalid email address"
            })
            continue

        if raw_status and raw_status not in VALID_STATUSES:
            report["rejected"] += 1
            report["details"].append({
                "row": row_number,
                "email": email,
                "status": "Rejected",
                "reason": "Invalid lead status"
            })
            continue

        try:
            add_lead(
                company_name=company,
                contact_name=contact,
                email=email,
                phone=phone,
                website=website,
                industry=industry,
                source=source,
                summary=summary,
                status=status
            )

            report["imported"] += 1
            report["details"].append({
                "row": row_number,
                "email": email,
                "status": "Imported",
                "reason": f"Successfully saved with status {status}"
            })

        except ValueError as error:
            error_message = str(error)

            if "already exists" in error_message.lower():
                report["duplicates"] += 1
                result_status = "Duplicate"
            else:
                report["rejected"] += 1
                result_status = "Rejected"

            report["details"].append({
                "row": row_number,
                "email": email,
                "status": result_status,
                "reason": error_message
            })

        except Exception as error:
            report["rejected"] += 1
            report["details"].append({
                "row": row_number,
                "email": email,
                "status": "Rejected",
                "reason": str(error)
            })

    return report
