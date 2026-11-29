"""
database.py — where we keep our data
------------------------------------
SQLite is a full database stored in ONE file (data/school.db).
It comes with Python, so there is nothing to install.

Think of the database as an Excel file with three sheets (tables):
    students    -> who is in the class
    attendance  -> Present / Absent / Leave for each student on each date
    results     -> marks of each student in each subject
"""

import sqlite3

import config


def get_connection():
    """Open the database file so we can read and write."""
    connection = sqlite3.connect(config.DATABASE_PATH)
    connection.row_factory = sqlite3.Row         # rows behave like dictionaries
    connection.execute("PRAGMA foreign_keys = ON")  # deleting a student deletes their records
    return connection


def create_tables():
    """Create the three tables. 'IF NOT EXISTS' makes it safe to call many times."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS students (
                roll_no     TEXT PRIMARY KEY,
                name        TEXT NOT NULL,
                class_name  TEXT NOT NULL,
                email       TEXT
            );

            CREATE TABLE IF NOT EXISTS attendance (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no  TEXT NOT NULL REFERENCES students(roll_no) ON DELETE CASCADE,
                date     TEXT NOT NULL,      -- format: YYYY-MM-DD
                status   TEXT NOT NULL,      -- Present, Absent or Leave
                UNIQUE (roll_no, date)       -- only one record per student per day
            );

            CREATE TABLE IF NOT EXISTS results (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no     TEXT NOT NULL REFERENCES students(roll_no) ON DELETE CASCADE,
                subject     TEXT NOT NULL,
                marks       REAL NOT NULL,
                total_marks REAL NOT NULL DEFAULT 100
            );
            """
        )
