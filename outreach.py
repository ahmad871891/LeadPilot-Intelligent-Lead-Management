import csv
import io
from datetime import datetime
from pathlib import Path

from database import get_connection


BASE_DIR = Path(__file__).resolve().parent
EXPORT_DIR = BASE_DIR / "exports"


def get_approved_emails():
    """Get approved emails belonging to subscribed leads."""

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT
                messages.id AS message_id,
                messages.lead_id,
                leads.company_name,
                leads.contact_name,
                leads.email AS recipient_email,
                messages.subject,
                messages.body,
                messages.created_at AS message_created_at
            FROM messages
            INNER JOIN leads
                ON messages.lead_id = leads.id
            WHERE messages.status = 'Approved'
              AND COALESCE(leads.is_unsubscribed, 0) = 0
              AND TRIM(COALESCE(leads.email, '')) != ''
            ORDER BY messages.id DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def export_approved_emails():
    """
    Export approved emails to CSV and record export activities.

    Draft, Rejected, On Hold and unsubscribed lead emails
    are never included.
    """

    emails = get_approved_emails()

    if not emails:
        return None

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    fields = [
        "message_id",
        "lead_id",
        "company_name",
        "contact_name",
        "recipient_email",
        "subject",
        "body",
        "message_created_at"
    ]

    output = io.StringIO(newline="")

    writer = csv.DictWriter(
        output,
        fieldnames=fields,
        extrasaction="ignore"
    )

    writer.writeheader()
    writer.writerows(emails)

    csv_data = output.getvalue().encode("utf-8-sig")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    file_name = f"approved_emails_{timestamp}.csv"
    file_path = EXPORT_DIR / file_name

    connection = get_connection()

    try:
        file_path.write_bytes(csv_data)

        for email in emails:
            connection.execute("""
                INSERT INTO activities
                (
                    lead_id,
                    message_id,
                    activity_type,
                    description
                )
                VALUES (?, ?, ?, ?)
            """, (
                email["lead_id"],
                email["message_id"],
                "Email Export",
                f"Approved email exported to {file_name}."
            ))

        connection.commit()

        return {
            "file_name": file_name,
            "file_path": str(file_path),
            "csv_data": csv_data,
            "count": len(emails)
        }

    except Exception:
        connection.rollback()

        if file_path.exists():
            file_path.unlink()

        raise

    finally:
        connection.close()
