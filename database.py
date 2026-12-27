
import sqlite3

DB_NAME = "unilytics.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def initialise_database():

    conn = get_connection()
    cursor = conn.cursor()

    # Performance targets
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS targets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT UNIQUE NOT NULL,
            target REAL NOT NULL
        )
    """)

    # Event bookings
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_name TEXT NOT NULL,
            event_date TEXT NOT NULL,
            booking_status TEXT NOT NULL,
            deposit_status TEXT NOT NULL,
            deposit_amount REAL DEFAULT 0,
            notes TEXT
        )
    """)

    # Stock management
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit TEXT NOT NULL,
            minimum_quantity REAL NOT NULL,
            reorder_status TEXT NOT NULL
        )
    """)

    # Customer feedback
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            feedback_date TEXT NOT NULL,
            source TEXT NOT NULL,
            rating REAL NOT NULL,
            rating_scale TEXT NOT NULL,
            category TEXT NOT NULL,
            comment TEXT,
            follow_up INTEGER DEFAULT 0
        )
    """)

    # Improvement actions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action_name TEXT NOT NULL,
            priority TEXT NOT NULL,
            due_date TEXT,
            status TEXT NOT NULL,
            owner TEXT,
            notes TEXT
        )
    """)

    conn.commit()
    conn.close()
