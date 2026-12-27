import sqlite3
from database import get_connection


def add_lead(
    company_name,
    contact_name,
    email,
    phone="",
    website="",
    industry="",
    source="",
    summary="",
    status="New"
):
    """Add a new lead and prevent duplicate email addresses."""

    email = email.strip().lower()

    if not email or "@" not in email:
        raise ValueError("A valid email address is required.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        existing = cursor.execute(
            "SELECT id FROM leads WHERE LOWER(email) = ?",
            (email,)
        ).fetchone()

        if existing:
            raise ValueError("A lead with this email already exists.")

        cursor.execute("""
            INSERT INTO leads (
                company_name,
                contact_name,
                email,
                phone,
                website,
                industry,
                source,
                summary,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            company_name.strip(),
            contact_name.strip(),
            email,
            phone.strip(),
            website.strip(),
            industry.strip(),
            source.strip(),
            summary.strip(),
            status.strip()
        ))

        lead_id = cursor.lastrowid
        connection.commit()

        return lead_id

    except sqlite3.IntegrityError as error:
        connection.rollback()
        raise ValueError(
            "A lead with this email already exists."
        ) from error

    finally:
        connection.close()


def get_all_leads():
    """Return all leads."""

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT * FROM leads
            ORDER BY created_at DESC, id DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_lead_by_id(lead_id):
    """Find one lead using its ID."""

    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT * FROM leads WHERE id = ?",
            (lead_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


def update_lead(lead_id, **fields):
    """Update selected lead fields."""

    allowed_fields = {
        "company_name",
        "contact_name",
        "email",
        "phone",
        "website",
        "industry",
        "source",
        "summary",
        "status",
        "qualification_score",
        "qualification_reason"
    }

    if not fields:
        raise ValueError("No update information provided.")

    invalid_fields = set(fields) - allowed_fields

    if invalid_fields:
        raise ValueError(
            f"Invalid fields: {', '.join(invalid_fields)}"
        )

    if "email" in fields:
        fields["email"] = fields["email"].strip().lower()

        if not fields["email"] or "@" not in fields["email"]:
            raise ValueError("A valid email address is required.")

    for key, value in fields.items():
        if isinstance(value, str):
            fields[key] = value.strip()

    connection = get_connection()

    try:
        cursor = connection.cursor()

        lead = cursor.execute(
            "SELECT id FROM leads WHERE id = ?",
            (lead_id,)
        ).fetchone()

        if not lead:
            raise ValueError("Lead not found.")

        if "email" in fields:
            duplicate = cursor.execute("""
                SELECT id FROM leads
                WHERE LOWER(email) = ? AND id != ?
            """, (fields["email"], lead_id)).fetchone()

            if duplicate:
                raise ValueError(
                    "Another lead already uses this email."
                )

        set_clause = ", ".join(
            f"{field} = ?" for field in fields
        )

        values = list(fields.values())
        values.append(lead_id)

        cursor.execute(
            f"""
            UPDATE leads
            SET {set_clause},
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            values
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError as error:
        connection.rollback()
        raise ValueError(
            "Another lead already uses this email."
        ) from error

    finally:
        connection.close()


def delete_lead(lead_id):
    """Delete a lead and its related records."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM leads WHERE id = ?",
            (lead_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def search_leads(query="", status=None):
    """Search leads by company, contact, email or industry."""

    connection = get_connection()

    try:
        sql = "SELECT * FROM leads WHERE 1=1"
        params = []

        if query.strip():
            search_term = f"%{query.strip()}%"

            sql += """
                AND (
                    company_name LIKE ?
                    OR contact_name LIKE ?
                    OR email LIKE ?
                    OR industry LIKE ?
                )
            """

            params.extend([search_term] * 4)

        if status:
            sql += " AND status = ?"
            params.append(status)

        sql += " ORDER BY created_at DESC, id DESC"

        rows = connection.execute(sql, params).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


