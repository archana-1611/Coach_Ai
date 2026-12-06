"""
server.py - FastAPI Backend Service for Coach.AI React Frontend
Exposes robust REST API endpoints for Resume Analysis, Speech DSP,
AI Mock Interviews, Career Readiness, and SQLite Data Persistence.
"""

import os
import io
import json
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import database as db
import ai_service as ai
import resume_service as rs
import speech_service as sp
import feedback_engine as fe
import face_analysis_service as fa

app = FastAPI(title="Coach.AI API", version="2.0.0")

# Enable Cross-Origin Resource Sharing for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def prevent_stale_html_cache(request, call_next):
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.endswith(".html"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    return response


# ==============================================================================
# SCHEMAS
# ==============================================================================

class StartInterviewRequest(BaseModel):
    job_role: str = "Software Engineer"
    difficulty: str = "Intermediate"
    count: int = 5


class EvaluateAnswerRequest(BaseModel):
    question: str
    user_answer: str
    job_role: str = "Software Engineer"
    difficulty: str = "Intermediate"


class FinishInterviewRequest(BaseModel):
    job_role: str
    difficulty: str
    answers: List[Dict[str, Any]]


class TextSpeechEvaluateRequest(BaseModel):
    transcript: str
    duration_sec: float = 25.0


class UserProfileUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    target_role: Optional[str] = None
    experience_level: Optional[str] = None
    bio: Optional[str] = None
    skills: Optional[List[str]] = None


class SkillActionRequest(BaseModel):
    skill: str


# ==============================================================================
# ENDPOINTS
# ==============================================================================

@app.get("/api/status")
def get_system_status():
    """Checks whether Gemini AI is configured and ready."""
    return {
        "status": "online",
        "api_configured": ai.is_api_configured(),
        "model": "gemini-flash-lite-latest / gemini-3.8-flash"
    }


@app.get("/api/stats")
def get_dashboard_statistics():
    """Fetches genuine database statistics."""
    return db.get_dashboard_stats()


@app.post("/api/resume/analyze")
async def analyze_resume_endpoint(
    file: Optional[UploadFile] = File(None),
    target_role: str = Form("Software Engineer"),
    candidate_name: str = Form("Student"),
    sample_text: Optional[str] = Form(None)
):
    """Parses PDF/DOCX resume and performs AI skill gap analysis."""
    if not ai.is_api_configured():
        raise HTTPException(
            status_code=400,
            detail="Gemini API Key is not configured. Please add GEMINI_API_KEY in your .env file."
        )

    resume_text = ""
    file_type = "TEXT"
    file_name = "Sample_Resume.txt"

    if file:
        file_name = file.filename
        file_bytes = await file.read()
        try:
            resume_text, file_type, _ = rs.parse_resume_document(file_name, file_bytes)
        except (rs.ScannedPDFException, rs.InvalidResumeException) as e:
            raise HTTPException(status_code=422, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to parse file: {e}")
    elif sample_text and sample_text.strip():
        resume_text = sample_text.strip()
    else:
        raise HTTPException(status_code=400, detail="No resume document or text provided.")

    try:
        analysis = ai.analyze_resume_with_gemini(resume_text, target_role)
        analysis["candidate_name"] = candidate_name.strip() if candidate_name.strip() else analysis.get("candidate_name", "Student")
        analysis["file_name"] = file_name
        analysis["file_type"] = file_type

        report_id = db.save_resume_analysis(analysis)
        analysis["id"] = report_id
        return analysis
    except ai.GeminiUnavailableException as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {e}")


@app.post("/api/speech/evaluate")
async def evaluate_speech_endpoint(
    file: Optional[UploadFile] = File(None),
    transcript: Optional[str] = Form(None),
    duration_sec: float = Form(20.0)
):
    """Evaluates speech delivery, pauses, WPM, and filler words from audio or text."""
    audio_bytes = None
    source_type = "text"
    file_name = "manual_entry.txt"
    final_transcript = transcript or ""

    if file:
        audio_bytes = await file.read()
        source_type = "microphone" if "mic" in file.filename.lower() else "upload"
        file_name = file.filename

        # If transcript not provided directly, run speech recognition
        if not final_transcript.strip():
            tx, err = sp.transcribe_audio_bytes(audio_bytes)
            final_transcript = tx
            if not final_transcript:
                return {
                    "error": True,
                    "message": err or "Could not transcribe audio. Please verify your microphone or speak clearly."
                }

    if not final_transcript.strip():
        raise HTTPException(status_code=400, detail="No audio or transcript provided for speech evaluation.")

    try:
        report = sp.evaluate_speech_delivery(
            transcript=final_transcript,
            duration_sec=duration_sec,
            audio_bytes=audio_bytes,
            source_type=source_type,
            file_name=file_name
        )
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Speech analysis failed: {e}")


@app.post("/api/interview/start")
def start_interview_endpoint(req: StartInterviewRequest):
    """Generates tailored mock interview questions for a selected role and tier."""
    if not ai.is_api_configured():
        raise HTTPException(
            status_code=400,
            detail="Gemini API Key is required to generate mock interview questions."
        )

    try:
        questions = ai.generate_interview_questions(req.job_role, req.difficulty, req.count)
        return {
            "job_role": req.job_role,
            "difficulty": req.difficulty,
            "total_questions": len(questions),
            "questions": questions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate questions: {e}")


@app.post("/api/interview/evaluate-answer")
def evaluate_answer_endpoint(req: EvaluateAnswerRequest):
    """Evaluates candidate response using the STAR and technical correctness rubric."""
    if not ai.is_api_configured():
        raise HTTPException(
            status_code=400,
            detail="Gemini API Key is required to evaluate interview answers."
        )

    try:
        evaluation = ai.evaluate_interview_answer(
            question=req.question,
            user_answer=req.user_answer,
            job_role=req.job_role,
            difficulty=req.difficulty
        )
        return evaluation
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to evaluate answer: {e}")


@app.post("/api/interview/finish")
def finish_interview_endpoint(req: FinishInterviewRequest):
    """Generates final performance summary and saves entire session to SQLite."""
    answers = req.answers
    avg_score = round(sum(a.get("relevance_score", 0.0) for a in answers) / max(1, len(answers)), 1)

    summary_obj = {"performance_summary": "Session completed.", "strengths": [], "weaknesses": [], "improvement_plan": []}
    if ai.is_api_configured():
        try:
            summary_obj = ai.generate_interview_summary(req.job_role, req.difficulty, answers)
        except Exception:
            pass

    session_id = db.save_interview_session(
        job_role=req.job_role,
        difficulty=req.difficulty,
        total_questions=len(answers),
        average_score=avg_score,
        performance_summary=summary_obj["performance_summary"],
        answers=answers,
        strengths=summary_obj.get("strengths"),
        weaknesses=summary_obj.get("weaknesses"),
        improvement_plan=summary_obj.get("improvement_plan")
    )

    return {
        "session_id": session_id,
        "job_role": req.job_role,
        "difficulty": req.difficulty,
        "average_score": avg_score,
        "performance_summary": summary_obj["performance_summary"],
        "strengths": summary_obj.get("strengths", []),
        "weaknesses": summary_obj.get("weaknesses", []),
        "improvement_plan": summary_obj.get("improvement_plan", [])
    }


@app.get("/api/readiness")
def get_career_readiness_endpoint():
    """Returns synthesized career readiness profile."""
    latest_resume = db.get_latest_resume_analysis()
    latest_speech = db.get_latest_speech_evaluation()
    all_sessions = db.get_all_interview_sessions()

    return fe.calculate_career_readiness(
        resume_analysis=latest_resume,
        speech_eval=latest_speech,
        interview_sessions=all_sessions
    )


@app.get("/api/history")
def get_history_endpoint():
    """Returns all past interview sessions, resumes, and speech logs."""
    return {
        "sessions": db.get_all_interview_sessions(),
        "resumes": db.get_all_resume_analyses(),
        "speeches": db.get_all_speech_evaluations()
    }


@app.get("/api/session/{session_id}/answers")
def get_session_answers_endpoint(session_id: int):
    """Returns detailed answers for a specific interview session."""
    return db.get_session_answers(session_id)


@app.post("/api/history/clear")
def clear_history_endpoint():
    """Wipes student history from SQLite."""
    db.clear_all_history()
    return {"success": True, "message": "All database records cleared."}


# ==============================================================================
# USER ACCOUNT & PROFILE ENDPOINTS
# ==============================================================================

@app.get("/api/user/profile")
def get_user_profile_endpoint():
    """Returns the currently logged in student profile, skills, and resume details."""
    return db.get_user_profile()


@app.post("/api/user/profile")
def update_user_profile_endpoint(req: UserProfileUpdate):
    """Updates candidate profile information."""
    update_data = {k: v for k, v in req.model_dump().items() if v is not None}
    return db.update_user_profile(update_data)


@app.post("/api/user/skills/add")
def add_user_skill_endpoint(req: SkillActionRequest):
    """Adds a skill tag to the logged in user profile."""
    updated_skills = db.add_user_skill(req.skill)
    return {"skills": updated_skills}


@app.post("/api/user/skills/remove")
def remove_user_skill_endpoint(req: SkillActionRequest):
    """Removes a skill tag from the logged in user profile."""
    updated_skills = db.remove_user_skill(req.skill)
    return {"skills": updated_skills}


@app.post("/api/user/resume/upload")
async def upload_user_resume_endpoint(
    file: UploadFile = File(...)
):
    """Uploads, parses, and attaches a new resume directly to the user account profile."""
    file_bytes = await file.read()
    try:
        text, file_type, stats = rs.parse_resume_document(file.filename, file_bytes)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    from datetime import datetime
    upload_date = datetime.now().strftime("%Y-%m-%d %H:%M")

    profile = db.update_user_profile({
        "resume_file_name": file.filename,
        "resume_upload_date": upload_date,
        "resume_text": text
    })

    # Trigger automatic resume analysis if Gemini is configured
    analysis_result = None
    if ai.is_api_configured():
        try:
            analysis_result = ai.analyze_resume_with_gemini(text, profile["target_role"])
            analysis_result["candidate_name"] = profile["name"]
            analysis_result["file_name"] = file.filename
            analysis_result["file_type"] = file_type
            db.save_resume_analysis(analysis_result)
        except Exception:
            pass

    return {
        "profile": profile,
        "document_stats": stats,
        "analysis": analysis_result
    }


# ==============================================================================
# AI FACE INTERVIEW ENDPOINTS (VIDEO + EYE TRACKING + TONE + RESUME)
# ==============================================================================

class FinishFaceInterviewRequest(BaseModel):
    candidate_name: str
    job_role: str
    difficulty: str = "Intermediate"
    resume_file_name: str = ""
    resume_text: str = ""
    answers: List[Dict[str, Any]]
    all_frame_metrics: List[Dict[str, Any]] = []


@app.post("/api/face-interview/start")
async def start_face_interview_endpoint(
    candidate_name: str = Form("Alex Rivera"),
    job_role: str = Form("Software Engineer"),
    difficulty: str = Form("Intermediate"),
    use_profile_resume: bool = Form(True),
    file: Optional[UploadFile] = File(None)
):
    """
    Starts an AI Face Interview session.
    Accepts candidate name, selected role, and uploaded (or profile-attached) resume,
    then generates 5 tailored questions grounded in that resume & role.
    """
    if not ai.is_api_configured():
        raise HTTPException(
            status_code=400,
            detail="Gemini API Key is required to generate personalized face interview questions."
        )

    profile = db.get_user_profile()
    clean_name = candidate_name.strip() or profile.get("name", "Candidate")
    clean_role = job_role.strip() or profile.get("target_role", "Software Engineer")
    skills = profile.get("skills", [])

    resume_text = ""
    resume_file_name = ""

    if file is not None and file.filename:
        file_bytes = await file.read()
        try:
            resume_text, _, _ = rs.parse_resume_document(file.filename, file_bytes)
            resume_file_name = file.filename
            from datetime import datetime
            db.update_user_profile({
                "name": clean_name,
                "target_role": clean_role,
                "resume_file_name": file.filename,
                "resume_upload_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "resume_text": resume_text
            })
        except (rs.ScannedPDFException, rs.InvalidResumeException) as e:
            raise HTTPException(status_code=422, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to parse uploaded resume: {e}")
    elif use_profile_resume and profile.get("resume_text"):
        resume_text = profile.get("resume_text", "")
        resume_file_name = profile.get("resume_file_name", "Profile_Resume.pdf")
        db.update_user_profile({"name": clean_name, "target_role": clean_role})
    else:
        db.update_user_profile({"name": clean_name, "target_role": clean_role})

    try:
        questions = ai.generate_face_interview_questions(
            candidate_name=clean_name,
            job_role=clean_role,
            resume_text=resume_text,
            skills=skills,
            difficulty=difficulty,
            count=5
        )
        return {
            "candidate_name": clean_name,
            "job_role": clean_role,
            "difficulty": difficulty,
            "resume_file_name": resume_file_name or "Profile & Skills Context",
            "resume_text": resume_text,
            "total_questions": len(questions),
            "questions": questions
        }
    except ai.GeminiUnavailableException as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate face interview questions: {e}")


@app.post("/api/face-interview/analyze-frame")
async def analyze_face_frame_endpoint(file: UploadFile = File(...)):
    """Runs OpenCV face, eye movement, gaze direction, and lighting analysis on a webcam frame."""
    image_bytes = await file.read()
    return fa.analyze_frame_bytes(image_bytes)


@app.post("/api/face-interview/evaluate-answer")
async def evaluate_face_answer_endpoint(
    question: str = Form(...),
    category: str = Form("Technical"),
    resume_anchor: str = Form(""),
    job_role: str = Form("Software Engineer"),
    difficulty: str = Form("Intermediate"),
    candidate_name: str = Form("Candidate"),
    resume_context: str = Form(""),
    duration_sec: float = Form(15.0),
    browser_transcript: str = Form(""),
    frame_metrics_json: str = Form("[]"),
    audio_file: Optional[UploadFile] = File(None)
):
    """
    Evaluates a single spoken & camera-recorded answer:
    - Transcribes WAV audio (with browser Web Speech fallback if offline/noisy)
    - Computes Speaking Tone & Acoustic DSP (WPM, pitch F0, energy, pauses, fillers)
    - Aggregates Face & Eye Contact telemetry across sampled webcam frames
    - Runs Gemini holistic per-question evaluation (Pros, Cons, Improvements, Sample Answer)
    """
    if not ai.is_api_configured():
        raise HTTPException(
            status_code=400,
            detail="Gemini API Key is required to evaluate face interview answers."
        )

    audio_bytes = await audio_file.read() if audio_file else None
    transcript = ""
    transcription_source = "none"

    if audio_bytes and len(audio_bytes) > 500:
        tx, _ = sp.transcribe_audio_bytes(audio_bytes)
        if tx and tx.strip():
            transcript = tx.strip()
            transcription_source = "google_wav"

    if not transcript and browser_transcript and browser_transcript.strip():
        transcript = browser_transcript.strip()
        transcription_source = "browser_speech"

    if not transcript:
        transcript = "(No clear spoken words detected in recording)"
        transcription_source = "empty"

    # Speaking Tone & Fluency evaluation (do not clutter standalone speech_evaluations table)
    if transcription_source == "empty":
        speech_report = {
            "duration_sec": round(duration_sec, 1),
            "transcript": transcript,
            "word_count": 0,
            "wpm": 0.0,
            "pace_status": "No Speech Detected",
            "filler_count": 0,
            "detected_fillers": {},
            "pause_ratio": 1.0,
            "pause_count": 0,
            "pitch_mean_hz": None,
            "pitch_std_hz": None,
            "energy_mean": None,
            "dsp_available": False,
            "tone_label": "Silent / Inaudible",
            "tone_summary": "No audible transcript was captured for this response.",
            "clarity_score": 25.0,
            "feedback_tips": ["Speak clearly near your microphone and verify browser microphone permissions."]
        }
    else:
        speech_report = sp.evaluate_speech_delivery(
            transcript=transcript,
            duration_sec=duration_sec,
            audio_bytes=audio_bytes,
            source_type="face_interview",
            file_name="face_interview_answer.wav",
            save_to_db=False
        )

    # Face & Eye Movement aggregation
    try:
        frames = json.loads(frame_metrics_json) if frame_metrics_json else []
    except Exception:
        frames = []
    face_report = fa.aggregate_face_telemetry(frames)

    # AI Holistic Evaluation
    try:
        ai_eval = ai.evaluate_face_interview_answer(
            question=question,
            user_answer="" if transcription_source == "empty" else transcript,
            job_role=job_role,
            difficulty=difficulty,
            candidate_name=candidate_name,
            resume_context=resume_context,
            speech_metrics=speech_report,
            face_metrics=face_report
        )
    except ai.GeminiUnavailableException as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI evaluation error: {e}")

    return {
        "question_text": question,
        "category": category,
        "resume_anchor": resume_anchor,
        "transcript": transcript,
        "transcription_source": transcription_source,
        "duration_sec": speech_report["duration_sec"],
        "speech": speech_report,
        "face": face_report,
        "evaluation": ai_eval
    }


@app.post("/api/face-interview/finish")
def finish_face_interview_endpoint(req: FinishFaceInterviewRequest):
    """
    Aggregates all 5 answers, speaking tone telemetry, and face/eye movement metrics,
    generates final comprehensive Pros/Cons/Improvements feedback, and persists to SQLite.
    """
    answers = req.answers or []
    if not answers:
        raise HTTPException(status_code=400, detail="No answers provided to finalize face interview.")

    # Aggregate Content Score (0-10 -> 0-100 scale)
    content_score = round(sum(float(a.get("relevance_score", 0.0)) for a in answers) / len(answers), 1)

    # Aggregate Speech Tone Telemetry
    tone_scores = [float(a.get("tone_score", 0.0)) for a in answers]
    wpms = [float(a.get("wpm", 0.0)) for a in answers if float(a.get("wpm", 0.0)) > 0]
    pitches = [float(a.get("pitch_mean_hz")) for a in answers if a.get("pitch_mean_hz") is not None]
    pitch_stds = [float(a.get("pitch_std_hz")) for a in answers if a.get("pitch_std_hz") is not None]
    tone_labels = [a.get("tone_label", "Conversational") for a in answers if a.get("tone_label")]
    total_fillers = sum(int(a.get("filler_count", 0)) for a in answers)

    avg_tone_score = round(sum(tone_scores) / len(tone_scores), 1)
    avg_wpm = round(sum(wpms) / len(wpms), 1) if wpms else 0.0
    avg_pitch_hz = round(sum(pitches) / len(pitches), 1) if pitches else None
    avg_pitch_std_hz = round(sum(pitch_stds) / len(pitch_stds), 1) if pitch_stds else None
    dominant_tone = max(set(tone_labels), key=tone_labels.count) if tone_labels else "Conversational"

    overall_speech_metrics = {
        "avg_tone_score": avg_tone_score,
        "avg_wpm": avg_wpm,
        "avg_pitch_hz": avg_pitch_hz,
        "avg_pitch_std_hz": avg_pitch_std_hz,
        "dominant_tone": dominant_tone,
        "total_fillers": total_fillers
    }

    # Aggregate Face & Eye Telemetry across all frames (or average per-question face scores)
    if req.all_frame_metrics:
        overall_face_metrics = fa.aggregate_face_telemetry(req.all_frame_metrics)
    else:
        eye_pcts = [float(a.get("eye_contact_pct", 0.0)) for a in answers]
        stab_scores = [float(a.get("head_stability_score", 0.0)) for a in answers]
        vis_scores = [float(a.get("visual_score", 0.0)) for a in answers]
        overall_face_metrics = {
            "frames_analyzed": 0,
            "face_detected_pct": 100.0 if eye_pcts else 0.0,
            "eye_contact_pct": round(sum(eye_pcts) / len(eye_pcts), 1) if eye_pcts else 0.0,
            "head_stability_score": round(sum(stab_scores) / len(stab_scores), 1) if stab_scores else 0.0,
            "smile_composure_pct": 0.0,
            "eye_movement_shifts": sum(int(a.get("eye_shifts", 0)) for a in answers),
            "dominant_gaze": "Centered",
            "visual_score": round(sum(vis_scores) / len(vis_scores), 1) if vis_scores else 0.0
        }

    visual_score = float(overall_face_metrics.get("visual_score", 0.0))

    # Weighted Overall Readiness Score (0-100):
    # Technical/Resume Answer Content: 50% | Speaking Tone & Clarity: 25% | Face & Eye Contact Presence: 25%
    overall_score = round((content_score * 10.0) * 0.50 + avg_tone_score * 0.25 + visual_score * 0.25, 1)

    final_ai_report = {
        "overall_verdict": "Interview Completed",
        "executive_summary": f"{req.candidate_name} completed the 5-question AI Face Interview for {req.job_role}.",
        "pros": overall_face_metrics.get("visual_pros", []),
        "cons": overall_face_metrics.get("visual_cons", []),
        "improvements": ["Practice concise STAR stories while keeping eyes focused on the camera lens."],
        "tone_feedback": f"Average speaking pace was {avg_wpm} WPM with a {dominant_tone} vocal tone.",
        "body_language_feedback": f"Maintained {overall_face_metrics.get('eye_contact_pct', 0)}% camera eye contact.",
        "study_roadmap": []
    }

    if ai.is_api_configured():
        try:
            final_ai_report = ai.generate_face_interview_final_feedback(
                candidate_name=req.candidate_name,
                job_role=req.job_role,
                difficulty=req.difficulty,
                resume_text=req.resume_text,
                answers=answers,
                overall_face_metrics=overall_face_metrics,
                overall_speech_metrics=overall_speech_metrics
            )
        except Exception:
            pass

    session_payload = {
        "candidate_name": req.candidate_name,
        "job_role": req.job_role,
        "difficulty": req.difficulty,
        "resume_file_name": req.resume_file_name,
        "overall_score": overall_score,
        "content_score": content_score,
        "tone_score": avg_tone_score,
        "visual_score": visual_score,
        "avg_wpm": avg_wpm,
        "avg_eye_contact_pct": overall_face_metrics.get("eye_contact_pct", 0.0),
        "head_stability_score": overall_face_metrics.get("head_stability_score", 0.0),
        "dominant_tone": dominant_tone,
        "overall_verdict": final_ai_report["overall_verdict"],
        "executive_summary": final_ai_report["executive_summary"],
        "pros": final_ai_report["pros"],
        "cons": final_ai_report["cons"],
        "improvements": final_ai_report["improvements"],
        "tone_feedback": final_ai_report["tone_feedback"],
        "body_language_feedback": final_ai_report["body_language_feedback"],
        "study_roadmap": final_ai_report["study_roadmap"],
        "metrics": {
            "face": overall_face_metrics,
            "speech": overall_speech_metrics
        }
    }

    session_id = db.save_face_interview_session(session_payload, answers)

    return {
        "session_id": session_id,
        **session_payload,
        "answers": answers
    }


@app.get("/api/face-interview/history")
def get_face_interview_history_endpoint():
    """Returns all saved AI Face Interview sessions."""
    return db.get_all_face_interview_sessions()


@app.get("/api/face-interview/{session_id}/answers")
def get_face_interview_answers_endpoint(session_id: int):
    """Returns detailed answers and telemetry for a saved AI Face Interview session."""
    return db.get_face_interview_answers(session_id)


# Mount React frontend static assets if built
from fastapi.staticfiles import StaticFiles

frontend_dist = os.path.join(os.path.dirname(__file__), "frontend", "dist")
if os.path.exists(frontend_dist):
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
