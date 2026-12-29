#!/usr/bin/env python3
"""
ENGAGE — THE YOUNGAGE | Local SQLite School Roster Database Initializer

Creates D:\\RoboticsStudio\\backend\\engage_schools.db for 100% local ownership
of Telangana & Andhra Pradesh locations, partnered schools, principals,
student rosters (3-digit 001-999 or Grade+Roll 101-999 / 1001-1099),
and progress records.

Never shipped inside docs/ or any public student app.
"""

import hashlib
import sqlite3
from pathlib import Path

DB_DIR = Path(r"D:\RoboticsStudio\backend")
DB_PATH = DB_DIR / "engage_schools.db"


def hash_code(code: str) -> str:
    return hashlib.sha256(("ENGAGE_V2::" + code.strip()).encode("utf-8")).hexdigest()


def main():
    DB_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(DB_PATH))
    cur = con.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS locations (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      state TEXT NOT NULL,
      district TEXT NOT NULL,
      mandal TEXT NOT NULL,
      city_town_village TEXT NOT NULL,
      UNIQUE(state, district, mandal, city_town_village)
    );

    CREATE TABLE IF NOT EXISTS schools (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      school_code TEXT UNIQUE NOT NULL,
      school_name TEXT NOT NULL,
      location_id INTEGER NOT NULL,
      principal_name TEXT,
      principal_code_hash TEXT,
      active_grades TEXT DEFAULT '1,2,3,4,5,6,7,8,9,10',
      FOREIGN KEY (location_id) REFERENCES locations(id)
    );

    CREATE TABLE IF NOT EXISTS students (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      school_id INTEGER NOT NULL,
      grade INTEGER NOT NULL CHECK(grade BETWEEN 1 AND 10),
      roll_no INTEGER NOT NULL,
      student_name TEXT NOT NULL,
      login_code TEXT NOT NULL, -- supports 3-digit (101-999 / 001-999) or 4-digit (1001-1099)
      UNIQUE(school_id, login_code),
      FOREIGN KEY (school_id) REFERENCES schools(id)
    );

    CREATE TABLE IF NOT EXISTS progress (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      student_id INTEGER NOT NULL,
      activity_key TEXT NOT NULL,
      completed_at TEXT DEFAULT CURRENT_TIMESTAMP,
      UNIQUE(student_id, activity_key),
      FOREIGN KEY (student_id) REFERENCES students(id)
    );
    """)

    # Seed one demo school in Telangana and one in Andhra Pradesh if empty
    if cur.execute("SELECT COUNT(*) FROM schools").fetchone()[0] == 0:
        cur.execute(
            "INSERT OR IGNORE INTO locations (state, district, mandal, city_town_village) VALUES (?, ?, ?, ?)",
            ("Telangana", "Hyderabad", "Khairatabad", "Banjara Hills"),
        )
        loc_tg = cur.execute(
            "SELECT id FROM locations WHERE state=? AND district=? AND mandal=? AND city_town_village=?",
            ("Telangana", "Hyderabad", "Khairatabad", "Banjara Hills"),
        ).fetchone()[0]
        cur.execute(
            "INSERT OR IGNORE INTO schools (school_code, school_name, location_id, principal_name, principal_code_hash) VALUES (?, ?, ?, ?, ?)",
            ("TG-HYD-001", "Demo — ENGAGE Partner High School", loc_tg, "Dr. Srinivas Rao", hash_code("1001")),
        )
        cur.execute(
            "INSERT OR IGNORE INTO locations (state, district, mandal, city_town_village) VALUES (?, ?, ?, ?)",
            ("Andhra Pradesh", "Visakhapatnam", "Seethammadhara", "MVP Colony"),
        )
        loc_ap = cur.execute(
            "SELECT id FROM locations WHERE state=? AND district=? AND mandal=? AND city_town_village=?",
            ("Andhra Pradesh", "Visakhapatnam", "Seethammadhara", "MVP Colony"),
        ).fetchone()[0]
        cur.execute(
            "INSERT OR IGNORE INTO schools (school_code, school_name, location_id, principal_name, principal_code_hash) VALUES (?, ?, ?, ?, ?)",
            ("AP-VIZ-001", "Demo — Bayview International School", loc_ap, "Mrs. Lakshmi Devi", hash_code("2001")),
        )

    con.commit()
    counts = {
        t: cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        for t in ("locations", "schools", "students", "progress")
    }
    con.close()
    print(f"SQLite ready: {DB_PATH}")
    print("Rows:", counts)


if __name__ == "__main__":
    main()
