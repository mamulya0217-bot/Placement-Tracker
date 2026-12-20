
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("preparation.db")


def connect():
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")
    con.row_factory = sqlite3.Row
    return con


def init_db():
    con = connect()
    try:
        with con:
            con.executescript("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                usn TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                target_role TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS activities (
                activity_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                activity_date TEXT NOT NULL,
                category TEXT NOT NULL,
                topic TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL CHECK(duration_minutes > 0),
                score REAL,
                notes TEXT,
                FOREIGN KEY(student_id) REFERENCES students(student_id)
            );

            CREATE TABLE IF NOT EXISTS skills (
                skill_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                skill_name TEXT NOT NULL,
                proficiency TEXT NOT NULL,
                progress INTEGER NOT NULL CHECK(progress BETWEEN 0 AND 100),
                practice_minutes INTEGER NOT NULL DEFAULT 0,
                notes TEXT,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(student_id, skill_name),
                FOREIGN KEY(student_id) REFERENCES students(student_id)
            );

            CREATE TABLE IF NOT EXISTS companies (
                company_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                company_name TEXT NOT NULL,
                job_role TEXT NOT NULL,
                required_skills TEXT,
                application_status TEXT NOT NULL,
                aptitude_progress INTEGER DEFAULT 0,
                coding_progress INTEGER DEFAULT 0,
                interview_progress INTEGER DEFAULT 0,
                notes TEXT,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(student_id) REFERENCES students(student_id)
            );

            CREATE TABLE IF NOT EXISTS resumes (
                resume_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL UNIQUE,
                completion INTEGER NOT NULL DEFAULT 0,
                technical_skills TEXT,
                projects TEXT,
                certifications TEXT,
                achievements TEXT,
                improvements TEXT,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(student_id) REFERENCES students(student_id)
            );
            """)
    finally:
        con.close()


def save_student(usn, name, role):
    con = connect()
    try:
        with con:
            con.execute("""
                INSERT INTO students(usn, name, target_role)
                VALUES(?, ?, ?)
                ON CONFLICT(usn) DO UPDATE SET
                    name=excluded.name,
                    target_role=excluded.target_role
            """, (usn.strip().upper(), name.strip(), role.strip()))
    finally:
        con.close()


def students():
    con = connect()
    try:
        return [dict(r) for r in con.execute(
            "SELECT * FROM students ORDER BY name"
        )]
    finally:
        con.close()


def add_activity(student_id, date, category, topic,
                 duration, score, notes):
    con = connect()
    try:
        with con:
            con.execute("""
                INSERT INTO activities(
                    student_id, activity_date, category, topic,
                    duration_minutes, score, notes
                ) VALUES(?, ?, ?, ?, ?, ?, ?)
            """, (
                student_id, str(date), category,
                topic.strip(), duration, score, notes
            ))
    finally:
        con.close()


def history(student_id):
    con = connect()
    try:
        return [dict(r) for r in con.execute("""
            SELECT * FROM activities
            WHERE student_id=?
            ORDER BY activity_date DESC, activity_id DESC
        """, (student_id,))]
    finally:
        con.close()


def save_skill(student_id, skill_name, proficiency,
               progress, practice_minutes, notes):
    con = connect()
    try:
        with con:
            con.execute("""
                INSERT INTO skills(
                    student_id, skill_name, proficiency,
                    progress, practice_minutes, notes
                ) VALUES(?, ?, ?, ?, ?, ?)
                ON CONFLICT(student_id, skill_name)
                DO UPDATE SET
                    proficiency=excluded.proficiency,
                    progress=excluded.progress,
                    practice_minutes=excluded.practice_minutes,
                    notes=excluded.notes,
                    updated_at=CURRENT_TIMESTAMP
            """, (
                student_id, skill_name, proficiency,
                progress, practice_minutes, notes
            ))
    finally:
        con.close()


def skills(student_id):
    con = connect()
    try:
        return [dict(r) for r in con.execute("""
            SELECT * FROM skills
            WHERE student_id=?
            ORDER BY skill_name
        """, (student_id,))]
    finally:
        con.close()


def save_company(student_id, company_name, job_role,
                 required_skills, application_status,
                 aptitude_progress, coding_progress,
                 interview_progress, notes):
    con = connect()
    try:
        with con:
            con.execute("""
                INSERT INTO companies(
                    student_id, company_name, job_role,
                    required_skills, application_status,
                    aptitude_progress, coding_progress,
                    interview_progress, notes
                )
                VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                student_id, company_name.strip(), job_role.strip(),
                required_skills, application_status,
                aptitude_progress, coding_progress,
                interview_progress, notes
            ))
    finally:
        con.close()


def companies(student_id):
    con = connect()
    try:
        return [dict(r) for r in con.execute("""
            SELECT * FROM companies
            WHERE student_id=?
            ORDER BY company_name
        """, (student_id,))]
    finally:
        con.close()


def update_company(company_id, student_id, application_status,
                   aptitude_progress, coding_progress,
                   interview_progress, notes):
    con = connect()
    try:
        with con:
            con.execute("""
                UPDATE companies
                SET application_status=?,
                    aptitude_progress=?,
                    coding_progress=?,
                    interview_progress=?,
                    notes=?,
                    updated_at=CURRENT_TIMESTAMP
                WHERE company_id=? AND student_id=?
            """, (
                application_status, aptitude_progress,
                coding_progress, interview_progress,
                notes, company_id, student_id
            ))
    finally:
        con.close()


# Resume Tracker Functions

def save_resume(student_id, completion, technical_skills,
                projects, certifications, achievements,
                improvements):
    con = connect()
    try:
        with con:
            con.execute("""
                INSERT INTO resumes(
                    student_id, completion, technical_skills,
                    projects, certifications, achievements,
                    improvements
                )
                VALUES(?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(student_id)
                DO UPDATE SET
                    completion=excluded.completion,
                    technical_skills=excluded.technical_skills,
                    projects=excluded.projects,
                    certifications=excluded.certifications,
                    achievements=excluded.achievements,
                    improvements=excluded.improvements,
                    updated_at=CURRENT_TIMESTAMP
            """, (
                student_id, completion, technical_skills,
                projects, certifications, achievements,
                improvements
            ))
    finally:
        con.close()


def get_resume(student_id):
    con = connect()
    try:
        row = con.execute("""
            SELECT * FROM resumes
            WHERE student_id=?
        """, (student_id,)).fetchone()

        return dict(row) if row else None
    finally:
        con.close()
