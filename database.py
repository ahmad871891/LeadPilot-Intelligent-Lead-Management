import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "leadpilot.db"


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_name TEXT,
                contact_name TEXT,
                email TEXT,
                phone TEXT,
                website TEXT,
                industry TEXT,
                source TEXT,
                status TEXT DEFAULT 'New',
                qualification_score INTEGER DEFAULT 0,
                qualification_reason TEXT,
                summary TEXT,
                is_unsubscribed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id INTEGER NOT NULL,
                subject TEXT,
                body TEXT,
                status TEXT DEFAULT 'Draft',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                sent_at TEXT,
                FOREIGN KEY (lead_id) REFERENCES leads(id)
                    ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS activities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id INTEGER NOT NULL,
                message_id INTEGER,
                activity_type TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (lead_id) REFERENCES leads(id)
                    ON DELETE CASCADE,
                FOREIGN KEY (message_id) REFERENCES messages(id)
                    ON DELETE SET NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS follow_ups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id INTEGER NOT NULL,
                scheduled_at TEXT NOT NULL,
                notes TEXT,
                status TEXT DEFAULT 'Pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                completed_at TEXT,
                FOREIGN KEY (lead_id) REFERENCES leads(id)
                    ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_followups_lead
            ON follow_ups(lead_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_followups_status
            ON follow_ups(status)
        """)

        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_leads_email_unique
            ON leads(LOWER(TRIM(email)))
            WHERE email IS NOT NULL AND TRIM(email) != ''
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_leads_email
            ON leads(email)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_leads_status
            ON leads(status)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_lead
            ON messages(lead_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_activities_lead
            ON activities(lead_id)
        """)

        connection.commit()
        print("Database initialized successfully!")
        print(f"Database location: {DB_PATH}")

    except sqlite3.Error as error:
        connection.rollback()
        print(f"Database initialization failed: {error}")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
