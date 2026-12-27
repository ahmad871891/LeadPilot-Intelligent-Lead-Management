from datetime import datetime

from database import get_connection


def schedule_follow_up(lead_id, follow_up_date, follow_up_time, notes=""):
    """Schedule a new follow-up for an existing lead."""

    try:
        scheduled_at = datetime.strptime(
            f"{follow_up_date} {follow_up_time}",
            "%Y-%m-%d %H:%M"
        ).strftime("%Y-%m-%d %H:%M")

    except ValueError:
        raise ValueError("Invalid follow-up date or time.")

    connection = get_connection()

    try:
        lead = connection.execute(
            "SELECT id FROM leads WHERE id = ?",
            (lead_id,)
        ).fetchone()

        if lead is None:
            raise ValueError("Lead not found.")

        cursor = connection.execute("""
            INSERT INTO follow_ups
            (lead_id, scheduled_at, notes, status)
            VALUES (?, ?, ?, 'Pending')
        """, (
            lead_id,
            scheduled_at,
            (notes or "").strip()
        ))

        follow_up_id = cursor.lastrowid

        connection.execute("""
            INSERT INTO activities
            (lead_id, activity_type, description)
            VALUES (?, ?, ?)
        """, (
            lead_id,
            "Follow-up Scheduled",
            f"Follow-up #{follow_up_id} scheduled for {scheduled_at}."
        ))

        connection.commit()
        return follow_up_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_follow_ups(status=None):
    """Return follow-ups with their related lead information."""

    connection = get_connection()

    try:
        query = """
            SELECT
                follow_ups.id,
                follow_ups.lead_id,
                follow_ups.scheduled_at,
                follow_ups.notes,
                follow_ups.status,
                follow_ups.created_at,
                follow_ups.completed_at,
                leads.company_name,
                leads.contact_name,
                leads.email
            FROM follow_ups
            INNER JOIN leads
                ON follow_ups.lead_id = leads.id
        """

        parameters = ()

        if status:
            query += " WHERE follow_ups.status = ?"
            parameters = (status,)

        query += """
            ORDER BY follow_ups.scheduled_at ASC,
                     follow_ups.id ASC
        """

        rows = connection.execute(query, parameters).fetchall()
        return [dict(row) for row in rows]

    finally:
        connection.close()


def complete_follow_up(follow_up_id):
    """Mark a pending follow-up as completed."""

    connection = get_connection()

    try:
        follow_up = connection.execute("""
            SELECT id, lead_id, status
            FROM follow_ups
            WHERE id = ?
        """, (follow_up_id,)).fetchone()

        if follow_up is None:
            raise ValueError("Follow-up not found.")

        if follow_up["status"] != "Pending":
            raise ValueError("Only pending follow-ups can be completed.")

        connection.execute("""
            UPDATE follow_ups
            SET status = 'Completed',
                completed_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (follow_up_id,))

        connection.execute("""
            INSERT INTO activities
            (lead_id, activity_type, description)
            VALUES (?, ?, ?)
        """, (
            follow_up["lead_id"],
            "Follow-up Completed",
            f"Follow-up #{follow_up_id} marked as completed."
        ))

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def cancel_follow_up(follow_up_id):
    """Cancel a pending follow-up."""

    connection = get_connection()

    try:
        follow_up = connection.execute("""
            SELECT id, lead_id, status
            FROM follow_ups
            WHERE id = ?
        """, (follow_up_id,)).fetchone()

        if follow_up is None:
            raise ValueError("Follow-up not found.")

        if follow_up["status"] != "Pending":
            raise ValueError("Only pending follow-ups can be cancelled.")

        connection.execute("""
            UPDATE follow_ups
            SET status = 'Cancelled'
            WHERE id = ?
        """, (follow_up_id,))

        connection.execute("""
            INSERT INTO activities
            (lead_id, activity_type, description)
            VALUES (?, ?, ?)
        """, (
            follow_up["lead_id"],
            "Follow-up Cancelled",
            f"Follow-up #{follow_up_id} cancelled."
        ))

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
