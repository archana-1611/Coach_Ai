"""
database.py - SQLite Database Service for Coach.AI
Provides robust schema management, transaction-safe queries, and data persistence
for resumes, speech evaluations, mock interview sessions, and career readiness.
"""

import os
import json
import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Optional

DB_PATH = os.path.join(os.path.dirname(__file__), "coach_ai.db")


def get_connection() -> sqlite3.Connection:
    """Create and return a SQLite database connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """Initializes the database schema if tables do not already exist."""
    with get_connection() as conn:
        cursor = conn.cursor()

        # 1. Resume Analyses Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resume_analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                candidate_name TEXT,
                target_role TEXT NOT NULL,
                file_name TEXT,
                file_type TEXT,
                resume_score INTEGER NOT NULL,
                score_breakdown_json TEXT,
                technical_skills_json TEXT,
                soft_skills_json TEXT,
                education_json TEXT,
                experience_summary TEXT,
                projects_summary TEXT,
                missing_skills_json TEXT,
                strengths_json TEXT,
                weaknesses_json TEXT,
                suggestions_json TEXT
            );
        """)

        # 2. Speech Evaluations Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS speech_evaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                source_type TEXT NOT NULL,
                file_name TEXT,
                duration_sec REAL NOT NULL,
                transcript TEXT NOT NULL,
                word_count INTEGER NOT NULL,
                wpm REAL NOT NULL,
                pace_status TEXT NOT NULL,
                pause_ratio REAL,
                pause_count INTEGER,
                filler_count INTEGER NOT NULL,
                filler_breakdown_json TEXT,
                clarity_score REAL NOT NULL,
                score_breakdown_json TEXT,
                feedback_tips_json TEXT
            );
        """)

        # 3. Interview Sessions Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interview_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                job_role TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                total_questions INTEGER NOT NULL,
                average_score REAL NOT NULL,
                technical_score REAL,
                communication_score REAL,
                performance_summary TEXT,
                strengths_json TEXT,
                weaknesses_json TEXT,
                improvement_plan_json TEXT
            );
        """)

        # 4. Individual Question Answers Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interview_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                question_number INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                user_answer TEXT NOT NULL,
                relevance_score REAL NOT NULL,
                technical_correctness TEXT,
                structure_rating TEXT,
                communication_quality TEXT,
                strengths TEXT,
                missing_points TEXT,
                suggestions TEXT,
                sample_answer TEXT,
                FOREIGN KEY (session_id) REFERENCES interview_sessions(id) ON DELETE CASCADE
            );
        """)

        # 5. Career Readiness Profiles Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS career_readiness_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                candidate_name TEXT,
                overall_score REAL NOT NULL,
                resume_score REAL,
                speech_score REAL,
                interview_score REAL,
                components_used_json TEXT,
                summary TEXT,
                skill_gaps_json TEXT,
                communication_gaps_json TEXT,
                action_plan_json TEXT
            );
        """)

        # 6. User Account & Profile Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profile (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                target_role TEXT NOT NULL,
                experience_level TEXT NOT NULL,
                bio TEXT,
                skills_json TEXT,
                resume_file_name TEXT,
                resume_upload_date TEXT,
                resume_text TEXT,
                avatar_url TEXT
            );
        """)

        # 7. AI Face Interview Sessions Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS face_interview_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                candidate_name TEXT NOT NULL,
                job_role TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                resume_file_name TEXT,
                total_questions INTEGER NOT NULL,
                overall_score REAL NOT NULL,
                content_score REAL NOT NULL,
                tone_score REAL NOT NULL,
                visual_score REAL NOT NULL,
                avg_wpm REAL,
                avg_eye_contact_pct REAL,
                head_stability_score REAL,
                dominant_tone TEXT,
                overall_verdict TEXT,
                executive_summary TEXT,
                pros_json TEXT,
                cons_json TEXT,
                improvements_json TEXT,
                tone_feedback TEXT,
                body_language_feedback TEXT,
                study_roadmap_json TEXT,
                metrics_json TEXT
            );
        """)

        # 8. AI Face Interview Per-Question Answers Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS face_interview_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                question_number INTEGER NOT NULL,
                category TEXT,
                resume_anchor TEXT,
                question_text TEXT NOT NULL,
                transcript TEXT NOT NULL,
                duration_sec REAL,
                relevance_score REAL NOT NULL,
                wpm REAL,
                filler_count INTEGER,
                tone_label TEXT,
                tone_score REAL,
                eye_contact_pct REAL,
                head_stability_score REAL,
                eye_shifts INTEGER,
                pros_json TEXT,
                cons_json TEXT,
                improvements TEXT,
                sample_answer TEXT,
                FOREIGN KEY (session_id) REFERENCES face_interview_sessions(id) ON DELETE CASCADE
            );
        """)

        conn.commit()


# ==============================================================================
# DASHBOARD STATS AGGREGATION
# ==============================================================================

def get_dashboard_stats() -> Dict[str, Any]:
    """
    Computes genuine dashboard statistics from actual database records.
    Returns None for empty statistics to allow clean empty-state UI rendering.
    """
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()

        # Interview stats
        cursor.execute("SELECT COUNT(*), AVG(average_score), MAX(average_score) FROM interview_sessions")
        int_row = cursor.fetchone()
        total_interviews = int_row[0] if int_row else 0
        avg_int_score = round(int_row[1], 1) if (int_row and int_row[1] is not None) else None
        max_int_score = round(int_row[2], 1) if (int_row and int_row[2] is not None) else None

        # Latest interview score
        cursor.execute("SELECT average_score FROM interview_sessions ORDER BY id DESC LIMIT 1")
        latest_int_row = cursor.fetchone()
        latest_int_score = round(latest_int_row[0], 1) if latest_int_row else None

        # Latest resume score
        cursor.execute("SELECT resume_score FROM resume_analyses ORDER BY id DESC LIMIT 1")
        res_row = cursor.fetchone()
        latest_resume_score = res_row[0] if res_row else None

        cursor.execute("SELECT COUNT(*) FROM resume_analyses")
        total_resumes = cursor.fetchone()[0]

        # Latest speech score
        cursor.execute("SELECT clarity_score FROM speech_evaluations ORDER BY id DESC LIMIT 1")
        speech_row = cursor.fetchone()
        latest_speech_score = round(speech_row[0], 1) if speech_row else None

        cursor.execute("SELECT COUNT(*) FROM speech_evaluations")
        total_speech = cursor.fetchone()[0]

        # Face interview stats
        cursor.execute("SELECT COUNT(*), AVG(overall_score) FROM face_interview_sessions")
        face_row = cursor.fetchone()
        total_face_interviews = face_row[0] if face_row else 0
        avg_face_score = round(face_row[1], 1) if (face_row and face_row[1] is not None) else None

        cursor.execute("SELECT overall_score FROM face_interview_sessions ORDER BY id DESC LIMIT 1")
        latest_face_row = cursor.fetchone()
        latest_face_score = round(latest_face_row[0], 1) if latest_face_row else None

        return {
            "total_interviews": total_interviews,
            "average_interview_score": avg_int_score,
            "highest_interview_score": max_int_score,
            "latest_interview_score": latest_int_score,
            "latest_resume_score": latest_resume_score,
            "total_resumes_analyzed": total_resumes,
            "latest_speech_score": latest_speech_score,
            "total_speech_evaluations": total_speech,
            "total_face_interviews": total_face_interviews,
            "average_face_score": avg_face_score,
            "latest_face_score": latest_face_score
        }


# ==============================================================================
# RESUME DATA PERSISTENCE
# ==============================================================================

def save_resume_analysis(data: Dict[str, Any]) -> int:
    """Saves a structured resume evaluation report into SQLite."""
    init_db()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO resume_analyses (
                timestamp, candidate_name, target_role, file_name, file_type,
                resume_score, score_breakdown_json, technical_skills_json,
                soft_skills_json, education_json, experience_summary,
                projects_summary, missing_skills_json, strengths_json,
                weaknesses_json, suggestions_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            data.get("candidate_name", "Student"),
            data.get("target_role", "Software Engineer"),
            data.get("file_name", "Uploaded_Resume"),
            data.get("file_type", "pdf"),
            int(data.get("resume_score", 0)),
            json.dumps(data.get("score_breakdown", {})),
            json.dumps(data.get("technical_skills", [])),
            json.dumps(data.get("soft_skills", [])),
            json.dumps(data.get("education", [])),
            data.get("experience_summary", ""),
            data.get("projects_summary", ""),
            json.dumps(data.get("missing_skills", [])),
            json.dumps(data.get("strengths", [])),
            json.dumps(data.get("weaknesses", [])),
            json.dumps(data.get("suggestions", []))
        ))
        conn.commit()
        return cursor.lastrowid


def get_all_resume_analyses() -> List[Dict[str, Any]]:
    """Retrieves all past resume analyses sorted newest to oldest."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM resume_analyses ORDER BY id DESC")
        rows = cursor.fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["technical_skills"] = json.loads(d["technical_skills_json"] or "[]")
            d["soft_skills"] = json.loads(d["soft_skills_json"] or "[]")
            d["missing_skills"] = json.loads(d["missing_skills_json"] or "[]")
            d["strengths"] = json.loads(d["strengths_json"] or "[]")
            d["weaknesses"] = json.loads(d["weaknesses_json"] or "[]")
            d["suggestions"] = json.loads(d["suggestions_json"] or "[]")
            d["score_breakdown"] = json.loads(d["score_breakdown_json"] or "{}")
            result.append(d)
        return result


def get_latest_resume_analysis() -> Optional[Dict[str, Any]]:
    """Retrieves the most recent resume analysis."""
    all_res = get_all_resume_analyses()
    return all_res[0] if all_res else None


# ==============================================================================
# SPEECH EVALUATION PERSISTENCE
# ==============================================================================

def save_speech_evaluation(data: Dict[str, Any]) -> int:
    """Saves a speech communication evaluation record into SQLite."""
    init_db()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO speech_evaluations (
                timestamp, source_type, file_name, duration_sec, transcript,
                word_count, wpm, pace_status, pause_ratio, pause_count,
                filler_count, filler_breakdown_json, clarity_score,
                score_breakdown_json, feedback_tips_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            data.get("source_type", "microphone"),
            data.get("file_name", "audio_sample"),
            float(data.get("duration_sec", 0.0)),
            data.get("transcript", ""),
            int(data.get("word_count", 0)),
            float(data.get("wpm", 0.0)),
            data.get("pace_status", "Optimal Pace"),
            float(data.get("pause_ratio", 0.0)) if data.get("pause_ratio") is not None else None,
            int(data.get("pause_count", 0)) if data.get("pause_count") is not None else None,
            int(data.get("filler_count", 0)),
            json.dumps(data.get("filler_breakdown", {})),
            float(data.get("clarity_score", 0.0)),
            json.dumps(data.get("score_breakdown", {})),
            json.dumps(data.get("feedback_tips", []))
        ))
        conn.commit()
        return cursor.lastrowid


def get_all_speech_evaluations() -> List[Dict[str, Any]]:
    """Retrieves all past speech evaluation records sorted newest to oldest."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM speech_evaluations ORDER BY id DESC")
        rows = cursor.fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["filler_breakdown"] = json.loads(d["filler_breakdown_json"] or "{}")
            d["score_breakdown"] = json.loads(d["score_breakdown_json"] or "{}")
            d["feedback_tips"] = json.loads(d["feedback_tips_json"] or "[]")
            result.append(d)
        return result


def get_latest_speech_evaluation() -> Optional[Dict[str, Any]]:
    """Retrieves the most recent speech evaluation record."""
    all_sp = get_all_speech_evaluations()
    return all_sp[0] if all_sp else None


# ==============================================================================
# MOCK INTERVIEW SESSION PERSISTENCE
# ==============================================================================

def save_interview_session(
    job_role: str,
    difficulty: str,
    total_questions: int,
    average_score: float,
    performance_summary: str,
    answers: List[Dict[str, Any]],
    strengths: Optional[List[str]] = None,
    weaknesses: Optional[List[str]] = None,
    improvement_plan: Optional[List[str]] = None,
    technical_score: Optional[float] = None,
    communication_score: Optional[float] = None
) -> int:
    """
    Saves an entire mock interview session and all answered questions inside
    a single atomic database transaction.
    """
    init_db()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO interview_sessions (
                timestamp, job_role, difficulty, total_questions, average_score,
                technical_score, communication_score, performance_summary,
                strengths_json, weaknesses_json, improvement_plan_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            job_role,
            difficulty,
            total_questions,
            round(average_score, 1),
            technical_score,
            communication_score,
            performance_summary,
            json.dumps(strengths or []),
            json.dumps(weaknesses or []),
            json.dumps(improvement_plan or [])
        ))
        session_id = cursor.lastrowid

        for idx, ans in enumerate(answers, 1):
            cursor.execute("""
                INSERT INTO interview_answers (
                    session_id, question_number, question_text, difficulty,
                    user_answer, relevance_score, technical_correctness,
                    structure_rating, communication_quality, strengths,
                    missing_points, suggestions, sample_answer
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id,
                idx,
                ans.get("question_text", ""),
                ans.get("difficulty", difficulty),
                ans.get("user_answer", ""),
                float(ans.get("relevance_score", 0.0)),
                ans.get("technical_correctness", ""),
                ans.get("structure_rating", ""),
                ans.get("communication_quality", ""),
                ans.get("strengths", ""),
                ans.get("missing_points", ""),
                ans.get("suggestions", ""),
                ans.get("sample_answer", "")
            ))

        conn.commit()
        return session_id


def get_all_interview_sessions() -> List[Dict[str, Any]]:
    """Retrieves all completed mock interview sessions sorted oldest to newest for trend analysis."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM interview_sessions ORDER BY id ASC")
        rows = cursor.fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["strengths"] = json.loads(d["strengths_json"] or "[]")
            d["weaknesses"] = json.loads(d["weaknesses_json"] or "[]")
            d["improvement_plan"] = json.loads(d["improvement_plan_json"] or "[]")
            result.append(d)
        return result


def get_session_answers(session_id: int) -> List[Dict[str, Any]]:
    """Retrieves all answered questions for a given interview session ID."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM interview_answers WHERE session_id = ? ORDER BY question_number ASC", (session_id,))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]


# ==============================================================================
# CAREER READINESS PROFILES
# ==============================================================================

def save_career_readiness(data: Dict[str, Any]) -> int:
    """Saves a synthesized overall career readiness profile."""
    init_db()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO career_readiness_profiles (
                timestamp, candidate_name, overall_score, resume_score,
                speech_score, interview_score, components_used_json,
                summary, skill_gaps_json, communication_gaps_json, action_plan_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            data.get("candidate_name", "Student"),
            float(data.get("overall_score", 0.0)),
            data.get("resume_score"),
            data.get("speech_score"),
            data.get("interview_score"),
            json.dumps(data.get("components_used", {})),
            data.get("summary", ""),
            json.dumps(data.get("skill_gaps", [])),
            json.dumps(data.get("communication_gaps", [])),
            json.dumps(data.get("action_plan", []))
        ))
        conn.commit()
        return cursor.lastrowid


def get_latest_career_readiness() -> Optional[Dict[str, Any]]:
    """Retrieves the most recent synthesized career readiness profile."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM career_readiness_profiles ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        if not row:
            return None
        d = dict(row)
        d["components_used"] = json.loads(d["components_used_json"] or "{}")
        d["skill_gaps"] = json.loads(d["skill_gaps_json"] or "[]")
        d["communication_gaps"] = json.loads(d["communication_gaps_json"] or "[]")
        d["action_plan"] = json.loads(d["action_plan_json"] or "[]")
        return d


# ==============================================================================
# USER PROFILE & ACCOUNT MANAGEMENT
# ==============================================================================

DEFAULT_PROFILE = {
    "name": "Alex Rivera",
    "email": "alex.rivera@example.com",
    "target_role": "Software Engineer",
    "experience_level": "Undergraduate / Entry Level",
    "bio": "Passionate Computer Science student preparing for technical engineering interviews. Focused on Python, React, scalable backend architectures, and API design.",
    "skills": ["Python", "React", "FastAPI", "PostgreSQL", "Docker", "Git", "REST APIs", "Data Structures", "Tailwind CSS"],
    "resume_file_name": "Alex_Rivera_Resume.pdf",
    "resume_upload_date": "2026-11-28 20:30",
    "resume_text": """ALEX RIVERA
Email: alex.rivera@example.com | Phone: (555) 234-5678
EDUCATION: B.S. in Computer Science | State University | GPA: 3.8/4.0
TECHNICAL SKILLS: Python, React, FastAPI, JavaScript, PostgreSQL, Docker, Git, REST APIs
EXPERIENCE & PROJECTS:
- E-Commerce Microservice: Designed backend order processing service reducing query latency by 35% with Postgres indexing.
- Campus Event Portal: Built full-stack registration web application serving 1,200 active students.""",
    "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=AlexRivera"
}


def get_user_profile() -> Dict[str, Any]:
    """Retrieves the active user account profile, seeding default candidate if empty."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user_profile LIMIT 1")
        row = cursor.fetchone()
        if not row:
            # Seed initial user account
            cursor.execute("""
                INSERT INTO user_profile (
                    name, email, target_role, experience_level, bio,
                    skills_json, resume_file_name, resume_upload_date,
                    resume_text, avatar_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                DEFAULT_PROFILE["name"],
                DEFAULT_PROFILE["email"],
                DEFAULT_PROFILE["target_role"],
                DEFAULT_PROFILE["experience_level"],
                DEFAULT_PROFILE["bio"],
                json.dumps(DEFAULT_PROFILE["skills"]),
                DEFAULT_PROFILE["resume_file_name"],
                DEFAULT_PROFILE["resume_upload_date"],
                DEFAULT_PROFILE["resume_text"],
                DEFAULT_PROFILE["avatar_url"]
            ))
            conn.commit()
            return DEFAULT_PROFILE.copy()

        d = dict(row)
        d["skills"] = json.loads(d["skills_json"] or "[]")
        return d


def update_user_profile(data: Dict[str, Any]) -> Dict[str, Any]:
    """Updates user profile attributes."""
    init_db()
    current = get_user_profile()
    name = data.get("name", current["name"])
    email = data.get("email", current["email"])
    target_role = data.get("target_role", current["target_role"])
    experience_level = data.get("experience_level", current["experience_level"])
    bio = data.get("bio", current["bio"])
    skills = data.get("skills", current["skills"])
    resume_file_name = data.get("resume_file_name", current.get("resume_file_name"))
    resume_upload_date = data.get("resume_upload_date", current.get("resume_upload_date"))
    resume_text = data.get("resume_text", current.get("resume_text"))
    avatar_url = data.get("avatar_url", current.get("avatar_url"))

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE user_profile SET
                name = ?, email = ?, target_role = ?, experience_level = ?,
                bio = ?, skills_json = ?, resume_file_name = ?,
                resume_upload_date = ?, resume_text = ?, avatar_url = ?
            WHERE id = (SELECT id FROM user_profile LIMIT 1)
        """, (
            name, email, target_role, experience_level, bio,
            json.dumps(skills), resume_file_name, resume_upload_date,
            resume_text, avatar_url
        ))
        conn.commit()

    return get_user_profile()


def add_user_skill(skill: str) -> List[str]:
    """Adds a new skill tag to the user's account profile."""
    profile = get_user_profile()
    clean_skill = skill.strip()
    if clean_skill and clean_skill not in profile["skills"]:
        profile["skills"].append(clean_skill)
        update_user_profile({"skills": profile["skills"]})
    return profile["skills"]


def remove_user_skill(skill: str) -> List[str]:
    """Removes a skill tag from the user's account profile."""
    profile = get_user_profile()
    if skill in profile["skills"]:
        profile["skills"] = [s for s in profile["skills"] if s != skill]
        update_user_profile({"skills": profile["skills"]})
    return profile["skills"]


# ==============================================================================
# AI FACE INTERVIEW SESSIONS & ANSWERS
# ==============================================================================

def save_face_interview_session(session_data: Dict[str, Any], answers: List[Dict[str, Any]]) -> int:
    """Saves an entire AI Face Interview session and per-question multimodal telemetry atomically."""
    init_db()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO face_interview_sessions (
                timestamp, candidate_name, job_role, difficulty, resume_file_name,
                total_questions, overall_score, content_score, tone_score, visual_score,
                avg_wpm, avg_eye_contact_pct, head_stability_score, dominant_tone,
                overall_verdict, executive_summary, pros_json, cons_json,
                improvements_json, tone_feedback, body_language_feedback,
                study_roadmap_json, metrics_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            session_data.get("candidate_name", "Student"),
            session_data.get("job_role", "Software Engineer"),
            session_data.get("difficulty", "Intermediate"),
            session_data.get("resume_file_name", ""),
            len(answers),
            float(session_data.get("overall_score", 0.0)),
            float(session_data.get("content_score", 0.0)),
            float(session_data.get("tone_score", 0.0)),
            float(session_data.get("visual_score", 0.0)),
            session_data.get("avg_wpm"),
            session_data.get("avg_eye_contact_pct"),
            session_data.get("head_stability_score"),
            session_data.get("dominant_tone", "Conversational"),
            session_data.get("overall_verdict", ""),
            session_data.get("executive_summary", ""),
            json.dumps(session_data.get("pros", [])),
            json.dumps(session_data.get("cons", [])),
            json.dumps(session_data.get("improvements", [])),
            session_data.get("tone_feedback", ""),
            session_data.get("body_language_feedback", ""),
            json.dumps(session_data.get("study_roadmap", [])),
            json.dumps(session_data.get("metrics", {}))
        ))
        session_id = cursor.lastrowid

        for idx, ans in enumerate(answers, 1):
            cursor.execute("""
                INSERT INTO face_interview_answers (
                    session_id, question_number, category, resume_anchor,
                    question_text, transcript, duration_sec, relevance_score,
                    wpm, filler_count, tone_label, tone_score,
                    eye_contact_pct, head_stability_score, eye_shifts,
                    pros_json, cons_json, improvements, sample_answer
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id,
                idx,
                ans.get("category", ""),
                ans.get("resume_anchor", ""),
                ans.get("question_text", ""),
                ans.get("transcript", ""),
                float(ans.get("duration_sec", 0.0)),
                float(ans.get("relevance_score", 0.0)),
                ans.get("wpm"),
                int(ans.get("filler_count", 0)),
                ans.get("tone_label", ""),
                ans.get("tone_score"),
                ans.get("eye_contact_pct"),
                ans.get("head_stability_score"),
                int(ans.get("eye_shifts", 0)),
                json.dumps(ans.get("pros", [])),
                json.dumps(ans.get("cons", [])),
                ans.get("improvements", ""),
                ans.get("sample_answer", "")
            ))

        conn.commit()
        return session_id


def get_all_face_interview_sessions() -> List[Dict[str, Any]]:
    """Retrieves all completed AI Face Interview sessions newest first."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM face_interview_sessions ORDER BY id DESC")
        rows = cursor.fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["pros"] = json.loads(d["pros_json"] or "[]")
            d["cons"] = json.loads(d["cons_json"] or "[]")
            d["improvements"] = json.loads(d["improvements_json"] or "[]")
            d["study_roadmap"] = json.loads(d["study_roadmap_json"] or "[]")
            d["metrics"] = json.loads(d["metrics_json"] or "{}")
            result.append(d)
        return result


def get_face_interview_answers(session_id: int) -> List[Dict[str, Any]]:
    """Retrieves per-question answers and telemetry for a face interview session."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM face_interview_answers WHERE session_id = ? ORDER BY question_number ASC", (session_id,))
        rows = cursor.fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["pros"] = json.loads(d["pros_json"] or "[]")
            d["cons"] = json.loads(d["cons_json"] or "[]")
            result.append(d)
        return result


# ==============================================================================
# MAINTENANCE & RESET
# ==============================================================================

def clear_all_history():
    """Wipes all student history tables to allow clean reset when requested."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM face_interview_answers;")
        cursor.execute("DELETE FROM face_interview_sessions;")
        cursor.execute("DELETE FROM interview_answers;")
        cursor.execute("DELETE FROM interview_sessions;")
        cursor.execute("DELETE FROM resume_analyses;")
        cursor.execute("DELETE FROM speech_evaluations;")
        cursor.execute("DELETE FROM career_readiness_profiles;")
        conn.commit()


# Initialize database upon module import
init_db()
