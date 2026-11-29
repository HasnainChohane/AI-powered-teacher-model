"""
attendance_service.py — daily attendance and reports
----------------------------------------------------
Mark Present / Absent / Leave for a date, and build simple reports.
"""

from datetime import date

import pandas as pd

import config
from database import get_connection


def mark_attendance(roll_no, status, on_date=None):
    """Save one student's attendance. Marking again on the same day updates it."""
    on_date = on_date or date.today().isoformat()  # default: today, like "2026-11-23"
    if status not in config.ATTENDANCE_STATUSES:
        raise ValueError(f"Status must be one of {config.ATTENDANCE_STATUSES}")

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO attendance (roll_no, date, status) VALUES (?, ?, ?)
            ON CONFLICT (roll_no, date) DO UPDATE SET status = excluded.status
            """,
            (roll_no, on_date, status),
        )


def mark_class_attendance(statuses, on_date):
    """statuses looks like {"R001": "Present", "R002": "Absent"}"""
    for roll_no, status in statuses.items():
        mark_attendance(roll_no, status, on_date)


def get_attendance_by_date(on_date):
    """Every student with their status on that date ('Not marked' if empty)."""
    query = """
        SELECT s.roll_no, s.name, COALESCE(a.status, 'Not marked') AS status
        FROM students s
        LEFT JOIN attendance a ON a.roll_no = s.roll_no AND a.date = ?
        ORDER BY s.roll_no
    """
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=(on_date,))


def get_attendance_summary():
    """Present days, absent days and attendance % for every student."""
    query = """
        SELECT s.roll_no, s.name,
               COUNT(a.id) AS total_days,
               SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS present_days,
               SUM(CASE WHEN a.status = 'Absent'  THEN 1 ELSE 0 END) AS absent_days
        FROM students s
        LEFT JOIN attendance a ON a.roll_no = s.roll_no
        GROUP BY s.roll_no
        ORDER BY s.roll_no
    """
    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    # Students with no records get 0 instead of empty values
    df[["present_days", "absent_days"]] = df[["present_days", "absent_days"]].fillna(0).astype(int)

    # Percentage = present / total * 100   (0 days marked -> 0%)
    df["attendance_%"] = 0.0
    has_days = df["total_days"] > 0
    df.loc[has_days, "attendance_%"] = (
        df.loc[has_days, "present_days"] * 100 / df.loc[has_days, "total_days"]
    ).round(1)
    return df
