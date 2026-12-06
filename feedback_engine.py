"""
feedback_engine.py - Centralized AI Career Feedback & Readiness Synthesis Engine
Combines Resume Readiness, Speech Communication Performance, and Mock Interview Results
into a transparent, weighted career readiness assessment with personalized study roadmaps.
"""

from typing import Dict, Any, List, Optional
import database as db
import ai_service as ai


def calculate_career_readiness(
    resume_analysis: Optional[Dict[str, Any]] = None,
    speech_eval: Optional[Dict[str, Any]] = None,
    interview_sessions: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Computes an overall career readiness index by synthesizing the 3 core pillars:
    - Resume Readiness (Score / 100)
    - Speech Communication Quality (Score / 100)
    - Technical Interview Performance (Average Score * 10 / 100)

    Dynamic Weighting:
    - If all 3 present: Resume 30%, Speech 30%, Interview 40%.
    - If 2 present: normalized across available pillars.
    - If 1 present: 100% of available pillar.
    - If 0 present: returns readiness uncalculated.
    """
    weights = {}
    scores = {}

    # 1. Resume Score
    if resume_analysis and "resume_score" in resume_analysis:
        scores["resume"] = float(resume_analysis["resume_score"])
        weights["resume"] = 0.30

    # 2. Speech Score
    if speech_eval and "clarity_score" in speech_eval:
        scores["speech"] = float(speech_eval["clarity_score"])
        weights["speech"] = 0.30

    # 3. Interview Score
    if interview_sessions and len(interview_sessions) > 0:
        # Weighted toward recent interviews: average of past sessions
        avg_int = sum(s["average_score"] for s in interview_sessions) / len(interview_sessions)
        # Convert 10-point scale to 100-point scale
        scores["interview"] = float(avg_int * 10.0)
        weights["interview"] = 0.40

    if not scores:
        return {
            "status": "empty",
            "message": "No assessments completed yet. Analyze a resume, practice speech, or complete a mock interview to generate your career readiness profile.",
            "overall_score": None,
            "components_used": {}
        }

    # Normalize weights so they sum to 1.0
    total_raw_weight = sum(weights.values())
    normalized_weights = {k: round(v / total_raw_weight, 2) for k, v in weights.items()}

    overall_score = sum(scores[k] * (weights[k] / total_raw_weight) for k in scores)
    overall_score = max(0.0, min(100.0, round(overall_score, 1)))

    # Identify Skill Gaps from Resume & Interviews
    technical_gaps = []
    if resume_analysis and "missing_skills" in resume_analysis:
        technical_gaps.extend(resume_analysis["missing_skills"])

    if interview_sessions:
        for s in interview_sessions[-3:]:  # Last 3 sessions
            for w in s.get("weaknesses", []):
                if w not in technical_gaps:
                    technical_gaps.append(w)

    # Identify Communication Gaps from Speech
    communication_gaps = []
    if speech_eval:
        if speech_eval.get("wpm", 0) > 165:
            communication_gaps.append("Speaking tempo is too rapid; practice metering speed with silent pauses.")
        elif speech_eval.get("wpm", 0) < 110:
            communication_gaps.append("Speaking tempo is hesitant; increase vocal energy.")
        if speech_eval.get("filler_count", 0) > 3:
            communication_gaps.append(f"High verbal filler frequency ({speech_eval['filler_count']} filler words detected).")
        if speech_eval.get("pause_ratio") and speech_eval["pause_ratio"] > 0.35:
            communication_gaps.append("Extended silence gaps detected in acoustic delivery.")

    # Generate Summary & Next Steps
    if overall_score >= 82.0:
        readiness_tier = "Job Ready (Interview Strong)"
        summary_text = (
            f"Strong profile readiness of {overall_score}/100. You demonstrate solid alignment with candidate standards. "
            "Focus on refining system architecture edge cases and maintaining crisp STAR interview delivery."
        )
    elif overall_score >= 65.0:
        readiness_tier = "Progressing (Near Ready)"
        summary_text = (
            f"Moderate profile readiness of {overall_score}/100. Core competencies are demonstrated, but key skills or "
            "delivery refinements are needed to convert initial interviews into offers."
        )
    else:
        readiness_tier = "Foundational (Action Needed)"
        summary_text = (
            f"Profile readiness is currently {overall_score}/100. Focus on closing the technical skill gaps highlighted "
            "in your resume and practicing structured technical explanations."
        )

    action_plan = [
        f"Target Skill Study: Dedicate 3-5 hours this week addressing gaps in: {', '.join(technical_gaps[:3]) if technical_gaps else 'Core System Architecture'}.",
        "Communication Conditioning: Perform daily 30-second speech recordings aiming for 130-150 WPM with zero fillers.",
        "Mock Interview Drilling: Complete at least two Intermediate mock interview sessions and review the model sample answers."
    ]

    report = {
        "status": "ready",
        "overall_score": overall_score,
        "readiness_tier": readiness_tier,
        "summary": summary_text,
        "components_used": {
            "resume": {
                "included": "resume" in scores,
                "score": scores.get("resume"),
                "weight_percent": int(normalized_weights.get("resume", 0) * 100)
            },
            "speech": {
                "included": "speech" in scores,
                "score": scores.get("speech"),
                "weight_percent": int(normalized_weights.get("speech", 0) * 100)
            },
            "interview": {
                "included": "interview" in scores,
                "score": scores.get("interview"),
                "weight_percent": int(normalized_weights.get("interview", 0) * 100)
            }
        },
        "technical_gaps": technical_gaps[:6],
        "communication_gaps": communication_gaps,
        "action_plan": action_plan
    }

    # Save to SQLite
    db.save_career_readiness({
        "candidate_name": resume_analysis.get("candidate_name", "Student") if resume_analysis else "Student",
        "overall_score": overall_score,
        "resume_score": scores.get("resume"),
        "speech_score": scores.get("speech"),
        "interview_score": scores.get("interview"),
        "components_used": report["components_used"],
        "summary": summary_text,
        "skill_gaps": report["technical_gaps"],
        "communication_gaps": report["communication_gaps"],
        "action_plan": report["action_plan"]
    })

    return report
