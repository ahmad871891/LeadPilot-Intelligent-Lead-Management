from database import get_connection


def save_ai_summary(lead_id, summary):
    """Save an AI-generated summary in the leads table."""
    connection = get_connection()

    try:
        connection.execute(
            """
            UPDATE leads
            SET summary = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (summary, lead_id)
        )

        connection.execute(
            """
            INSERT INTO activities (lead_id, activity_type, description)
            VALUES (?, ?, ?)
            """,
            (lead_id, "AI Summary", "AI-generated lead summary saved.")
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def save_ai_email(lead_id, email_body, subject=None):
    """Save an AI-generated email as a draft."""
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO messages (lead_id, subject, body, status)
            VALUES (?, ?, ?, 'Draft')
            """,
            (lead_id, subject, email_body)
        )

        message_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO activities
            (lead_id, message_id, activity_type, description)
            VALUES (?, ?, ?, ?)
            """,
            (
                lead_id,
                message_id,
                "AI Email Draft",
                "AI-generated personalized email draft saved."
            )
        )

        connection.commit()
        return message_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def save_ai_recommendation(lead_id, recommendation):
    """Save an AI next-action recommendation in activity history."""
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO activities (lead_id, activity_type, description)
            VALUES (?, ?, ?)
            """,
            (lead_id, "AI Recommendation", recommendation)
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_ai_history(lead_id):
    """Retrieve saved AI activities and their related content."""
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                activities.id,
                activities.message_id,
                activities.activity_type,
                activities.description,
                activities.created_at,
                messages.subject,
                messages.body,
                leads.summary AS lead_summary
            FROM activities
            LEFT JOIN messages
                ON activities.message_id = messages.id
            LEFT JOIN leads
                ON activities.lead_id = leads.id
            WHERE activities.lead_id = ?
              AND activities.activity_type IN (
                  'AI Summary',
                  'AI Email Draft',
                  'AI Recommendation'
              )
            ORDER BY activities.created_at DESC, activities.id DESC
            """,
            (lead_id,)
        )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()

def get_review_messages():
    """Return saved messages with lead information."""

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT
                messages.id,
                messages.lead_id,
                messages.subject,
                messages.body,
                messages.status,
                messages.created_at,
                leads.company_name,
                leads.email,
                leads.is_unsubscribed
            FROM messages
            JOIN leads ON messages.lead_id = leads.id
            ORDER BY messages.id DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def update_message_review(
    message_id,
    subject,
    body,
    decision
):
    """Update message content and human review status."""

    decisions = {
        "save": "Draft",
        "approve": "Approved",
        "reject": "Rejected",
        "hold": "On Hold"
    }

    if decision not in decisions:
        raise ValueError("Invalid review decision.")

    subject = (subject or "").strip()
    body = (body or "").strip()

    if not subject or not body:
        raise ValueError("Subject and email content are required.")

    connection = get_connection()

    try:
        message = connection.execute("""
            SELECT
                messages.lead_id,
                messages.status,
                leads.is_unsubscribed
            FROM messages
            JOIN leads ON messages.lead_id = leads.id
            WHERE messages.id = ?
        """, (message_id,)).fetchone()

        if message is None:
            raise ValueError("Message not found.")

        if message["status"] == "Rejected":
            raise ValueError("Rejected messages are closed.")

        if decision == "approve" and message["is_unsubscribed"]:
            raise ValueError(
                "Cannot approve an unsubscribed lead."
            )

        new_status = decisions[decision]

        connection.execute("""
            UPDATE messages
            SET subject = ?, body = ?, status = ?
            WHERE id = ?
        """, (
            subject,
            body,
            new_status,
            message_id
        ))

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
            message["lead_id"],
            message_id,
            "Message Review",
            f"Human review decision: {new_status}"
        ))

        connection.commit()

        return new_status

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

