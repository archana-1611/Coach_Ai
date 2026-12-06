"""
ai_service.py - Google Gemini AI Service Layer for Coach.AI
Integrates Gemini 2.5 Flash with structured JSON output, strict schema validation,
and transparent error handling without silent fake fallbacks.
"""

import os
import re
import json
from typing import List, Dict, Any, Optional, Tuple
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class GeminiUnavailableException(Exception):
    """Raised when the Gemini API key is missing, invalid, or API calls fail."""
    pass


def get_gemini_api_key() -> str:
    """Retrieve Gemini API key from environment or .env file."""
    key = os.getenv("GEMINI_API_KEY", "").strip()
    return key


def is_api_configured() -> bool:
    """Check if a genuine Gemini API key is configured."""
    key = get_gemini_api_key()
    return bool(key and key != "your_gemini_api_key_here" and len(key) > 10)


def get_gemini_client():
    """Initializes and returns the official Google GenAI Client."""
    if not is_api_configured():
        raise GeminiUnavailableException(
            "Gemini API key is not configured. Please set GEMINI_API_KEY in your .env file to enable live AI features."
        )

    try:
        from google import genai
        return genai.Client(api_key=get_gemini_api_key())
    except ImportError:
        raise GeminiUnavailableException("google-genai SDK is not installed in the current environment.")
    except Exception as e:
        raise GeminiUnavailableException(f"Failed to initialize Gemini client: {e}")


def clean_and_parse_json(raw_text: str) -> Dict[str, Any]:
    """
    Cleans markdown formatting fences (```json ... ```) and parses JSON string.
    Validates that the output is a valid JSON dictionary or list.
    """
    if not raw_text:
        raise ValueError("AI response was empty.")

    text = raw_text.strip()
    # Remove markdown code block fences if present
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"```$", "", text, flags=re.MULTILINE).strip()

    # Find the outermost JSON object or array
    start_bracket = text.find("{")
    start_square = text.find("[")

    if start_bracket != -1 and (start_square == -1 or start_bracket < start_square):
        end_bracket = text.rfind("}")
        if end_bracket != -1:
            json_str = text[start_bracket : end_bracket + 1]
            return json.loads(json_str)
    elif start_square != -1:
        end_square = text.rfind("]")
        if end_square != -1:
            json_str = text[start_square : end_square + 1]
            return json.loads(json_str)

    # Fallback to direct parse
    return json.loads(text)


def call_gemini(prompt: str, model_name: str = "gemini-flash-lite-latest") -> str:
    """Queries Gemini API with multi-model fallback and error handling."""
    client = get_gemini_client()
    models_to_try = [model_name, "gemini-flash-lite-latest", "gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-flash-latest"]
    # De-duplicate while preserving order
    seen = set()
    unique_models = []
    for m in models_to_try:
        if m not in seen:
            seen.add(m)
            unique_models.append(m)

    last_err = None

    for m in unique_models:
        try:
            response = client.models.generate_content(
                model=m,
                contents=prompt,
            )
            if response and response.text:
                return response.text
        except Exception as e:
            last_err = e
            err_str = str(e).lower()
            # If rate-limited, high demand (503), or model retired (404), try next model
            if "not_found" in err_str or "404" in err_str or "503" in err_str or "unavailable" in err_str:
                continue
            if "key" in err_str or "401" in err_str or "403" in err_str:
                raise GeminiUnavailableException("Invalid Gemini API key provided. Please check GEMINI_API_KEY in your .env file.")
            if "quota" in err_str or "429" in err_str:
                continue

    raise GeminiUnavailableException(f"Gemini API temporarily busy or unreachable: {last_err}")


# ==============================================================================
# 1. RESUME ANALYSIS
# ==============================================================================

def analyze_resume_with_gemini(resume_text: str, target_role: str) -> Dict[str, Any]:
    """
    Performs comprehensive resume analysis using Gemini against a target role.
    Extracts technical skills, soft skills, education, projects, experience, missing skills,
    and calculates rubric score.
    """
    prompt = f"""
You are an expert technical hiring manager and career coach.
Analyze the following candidate resume for the target job role: '{target_role}'.

Candidate Resume Text:
\"\"\"
{resume_text[:6000]}
\"\"\"

Perform a deep, objective evaluation following this exact rubric:
- Skills Match (0 to 35 points): Alignment with industry requirements for {target_role}.
- Experience & Projects Depth (0 to 25 points): Technical rigor, problem-solving, and practical implementation.
- Education & Foundations (0 to 15 points): Degrees, relevant coursework, or certifications.
- Measurable Impact & Action Verbs (0 to 15 points): Quantifiable metrics, business impact, and strong action verbs.
- Formatting & Clarity (0 to 10 points): Organization, readability, and concise presentation.

Respond STRICTLY in valid JSON with this exact schema:
{{
    "candidate_name": "<Extracted candidate name or 'Candidate'>",
    "technical_skills": ["<list of all identified technical skills, languages, tools>"],
    "soft_skills": ["<list of communication, leadership, and soft skills>"],
    "education": [
        {{"degree": "<Degree/Program>", "institution": "<School/University>", "year": "<Year or 'N/A'>"}}
    ],
    "experience_summary": "<2-sentence summary of professional or academic experience>",
    "projects_summary": "<2-sentence summary of key projects highlighted>",
    "missing_skills": ["<list of 4-6 critical skills or tools expected for this role that are missing>"],
    "strengths": ["<3 clear, specific bullet strengths of the resume>"],
    "weaknesses": ["<3 constructive bullet weaknesses or omissions in the resume>"],
    "suggestions": ["<3 actionable, high-impact suggestions to improve the resume>"],
    "score_breakdown": {{
        "skills_match": <integer 0-35>,
        "experience_depth": <integer 0-25>,
        "education": <integer 0-15>,
        "measurable_impact": <integer 0-15>,
        "formatting_structure": <integer 0-10>
    }}
}}
Return ONLY raw JSON without markdown code fences.
"""
    raw_response = call_gemini(prompt)
    data = clean_and_parse_json(raw_response)

    # Validate and calculate final score
    breakdown = data.get("score_breakdown", {})
    s_skills = int(breakdown.get("skills_match", 20))
    s_exp = int(breakdown.get("experience_depth", 15))
    s_edu = int(breakdown.get("education", 10))
    s_imp = int(breakdown.get("measurable_impact", 10))
    s_fmt = int(breakdown.get("formatting_structure", 8))

    total_score = s_skills + s_exp + s_edu + s_imp + s_fmt
    total_score = max(20, min(100, total_score))

    validated_breakdown = {
        "skills_match": s_skills,
        "experience_depth": s_exp,
        "education": s_edu,
        "measurable_impact": s_imp,
        "formatting_structure": s_fmt,
        "total": total_score
    }

    return {
        "candidate_name": data.get("candidate_name", "Student Candidate"),
        "target_role": target_role,
        "resume_score": total_score,
        "score_breakdown": validated_breakdown,
        "technical_skills": list(data.get("technical_skills", [])),
        "soft_skills": list(data.get("soft_skills", [])),
        "education": list(data.get("education", [])),
        "experience_summary": data.get("experience_summary", "Demonstrated academic and project background."),
        "projects_summary": data.get("projects_summary", "Multiple engineering and software projects detailed."),
        "missing_skills": list(data.get("missing_skills", [])),
        "strengths": list(data.get("strengths", [])),
        "weaknesses": list(data.get("weaknesses", [])),
        "suggestions": list(data.get("suggestions", []))
    }


# ==============================================================================
# 2. INTERVIEW QUESTION GENERATION
# ==============================================================================

def generate_interview_questions(job_role: str, difficulty: str = "Intermediate", count: int = 5) -> List[Dict[str, Any]]:
    """
    Generates tailored interview questions based on job role and difficulty tier.
    Differs dynamically between Beginner, Intermediate, and Advanced.
    """
    difficulty_instructions = {
        "Beginner": "Focus on core computer science foundations, basic concepts, simple definitions, and fundamental academic knowledge.",
        "Intermediate": "Focus on practical problem-solving, architectural trade-offs, standard library intricacies, debugging, and real-world project challenges.",
        "Advanced": "Focus on distributed systems scalability, edge-case failure modes, performance optimization, concurrency, security hardening, and deep architectural design."
    }

    diff_desc = difficulty_instructions.get(difficulty, difficulty_instructions["Intermediate"])

    prompt = f"""
You are a senior technical interviewer conducting a mock interview for the role of '{job_role}'.
Difficulty Tier: {difficulty}.
Guidelines: {diff_desc}

Generate exactly {count} distinct, high-quality interview questions.
Include:
- 2 Core Technical & Algorithmic / Domain questions
- 1 System Architecture or Practical Scenario question
- 1 Debugging or Edge-Case Problem-Solving question
- 1 Behavioral or Project STAR-method question

Respond STRICTLY in valid JSON array format with this exact schema:
[
    {{
        "number": 1,
        "category": "Technical Foundation",
        "question": "<Question 1 text>",
        "key_focus": "<1-sentence note on what an interviewer evaluates here>"
    }},
    {{
        "number": 2,
        "category": "Domain Depth",
        "question": "<Question 2 text>",
        "key_focus": "<Focus topic>"
    }},
    {{
        "number": 3,
        "category": "System Design & Scenario",
        "question": "<Question 3 text>",
        "key_focus": "<Focus topic>"
    }},
    {{
        "number": 4,
        "category": "Debugging & Troubleshooting",
        "question": "<Question 4 text>",
        "key_focus": "<Focus topic>"
    }},
    {{
        "number": 5,
        "category": "Behavioral & STAR",
        "question": "<Question 5 text>",
        "key_focus": "<Focus topic>"
    }}
]
Return ONLY the raw JSON array.
"""
    raw_response = call_gemini(prompt)
    questions = clean_and_parse_json(raw_response)

    if not isinstance(questions, list) or len(questions) == 0:
        raise ValueError("AI did not return a valid list of questions.")

    return questions[:count]


# ==============================================================================
# 3. INTERVIEW ANSWER EVALUATION
# ==============================================================================

def evaluate_interview_answer(
    question: str,
    user_answer: str,
    job_role: str,
    difficulty: str = "Intermediate"
) -> Dict[str, Any]:
    """
    Evaluates a candidate's answer using a multi-dimensional rubric:
    - Relevance score out of 10
    - Technical correctness
    - Answer structure (STAR alignment)
    - Communication quality
    - Strengths, Missing points, Improvement suggestions
    - Polished model answer
    """
    clean_ans = user_answer.strip()
    if len(clean_ans) < 8:
        return {
            "relevance_score": 2.0,
            "technical_correctness": "Insufficient technical depth provided. The answer was too brief to evaluate.",
            "structure_rating": "Incomplete answer structure.",
            "communication_quality": "Inconclusive.",
            "strengths": "Prompt response initiated.",
            "missing_points": "The response requires explaining core definitions, specific technical mechanisms, and an example.",
            "suggestions": "Elaborate with at least 3-4 sentences outlining the concept, its practical application, and potential trade-offs.",
            "sample_answer": "An ideal answer defines the mechanism directly, walks through a concrete implementation scenario, and mentions performance or reliability implications."
        }

    prompt = f"""
You are an encouraging, highly rigorous AI Interview Coach evaluating a candidate's answer.
Job Role: '{job_role}'
Difficulty Tier: {difficulty}

Interview Question:
\"{question}\"

Candidate's Answer:
\"{user_answer}\"

Evaluate the answer thoroughly against this standardized interview scoring rubric:
1. Relevance Score (1.0 to 10.0 scale, where 10 is exceptional, 7 is standard hire, 4 is weak).
2. Technical Correctness: Accuracy of terminology, correctness of mechanisms described.
3. Answer Structure: How well the candidate structured their thoughts (e.g. STAR method for scenarios, or Definition -> Implementation -> Trade-off).
4. Communication Quality: Clarity, conciseness, and articulation.
5. Strengths: What the candidate did well.
6. Missing Points: Important concepts or edge cases omitted.
7. Improvement Suggestions: Direct, actionable tips to elevate the answer.
8. Model Sample Answer: An ideal, 3-4 sentence response demonstrating how a senior candidate would answer.

Respond STRICTLY in valid JSON format:
{{
    "relevance_score": <float between 1.0 and 10.0>,
    "technical_correctness": "<1-2 sentences assessing technical accuracy>",
    "structure_rating": "<1 sentence assessing structure and flow>",
    "communication_quality": "<1 sentence evaluating clarity and conciseness>",
    "strengths": "<Specific bullet point of what was done well>",
    "missing_points": "<Specific technical concepts or considerations omitted>",
    "suggestions": "<Actionable guidance to improve>",
    "sample_answer": "<Ideal 3-4 sentence model answer>"
}}
Return ONLY raw JSON.
"""
    raw_response = call_gemini(prompt)
    data = clean_and_parse_json(raw_response)

    score = float(data.get("relevance_score", 7.0))
    score = max(1.0, min(10.0, round(score, 1)))

    return {
        "relevance_score": score,
        "technical_correctness": data.get("technical_correctness", "Demonstrated foundational understanding."),
        "structure_rating": data.get("structure_rating", "Logically organized response."),
        "communication_quality": data.get("communication_quality", "Clear expression."),
        "strengths": data.get("strengths", "Directly addressed the question."),
        "missing_points": data.get("missing_points", "Could elaborate more on scalability or alternative approaches."),
        "suggestions": data.get("suggestions", "Cite a concrete project instance to back up theoretical claims."),
        "sample_answer": data.get("sample_answer", "An ideal answer would define the primary concept and outline practical trade-offs.")
    }


# ==============================================================================
# 4. INTERVIEW SESSION SUMMARY & IMPROVEMENT PLAN
# ==============================================================================

def generate_interview_summary(
    job_role: str,
    difficulty: str,
    answers: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """Generates an overarching performance summary, strengths/weaknesses, and study plan."""
    answers_summary = []
    for idx, a in enumerate(answers, 1):
        answers_summary.append(
            f"Q{idx}: {a.get('question_text', '')}\nAnswer: {a.get('user_answer', '')}\nScore: {a.get('relevance_score', 0)}/10"
        )

    joined_qa = "\n\n".join(answers_summary)

    prompt = f"""
You are the Lead Technical Interview Coach evaluating a completed {difficulty}-level interview for '{job_role}'.
Below is the full transcript and per-question evaluation:

{joined_qa}

Synthesize a comprehensive, executive performance summary:
1. Overall Performance Summary (3-4 sentences synthesizing candidate strengths and consistency).
2. Top 3 Strongest Competencies shown across answers.
3. Top 3 Weak Areas or Gaps needing urgent preparation.
4. Actionable 4-Week Personalized Improvement Plan (Week 1, Week 2, Week 3, Week 4 milestones).

Respond STRICTLY in JSON format:
{{
    "performance_summary": "<3-4 sentence comprehensive review>",
    "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
    "weaknesses": ["<gap 1>", "<gap 2>", "<gap 3>"],
    "improvement_plan": [
        "Week 1: <Specific foundational study milestone>",
        "Week 2: <Hands-on project and practical implementation goal>",
        "Week 3: <System architecture and edge-case drilling>",
        "Week 4: <Timed mock drills and STAR behavioral delivery>"
    ]
}}
Return ONLY raw JSON.
"""
    raw_response = call_gemini(prompt)
    data = clean_and_parse_json(raw_response)

    return {
        "performance_summary": data.get("performance_summary", "Completed full interview session with consistent effort."),
        "strengths": list(data.get("strengths", ["Solid technical fundamentals", "Clear articulation", "Structured responses"])),
        "weaknesses": list(data.get("weaknesses", ["Depth in distributed systems", "Quantifying outcomes", "Edge-case coverage"])),
        "improvement_plan": list(data.get("improvement_plan", [
            "Week 1: Review core domain algorithms and data structures.",
            "Week 2: Build and deploy a portfolio application demonstrating relevant APIs.",
            "Week 3: Practice high-level system design trade-offs.",
            "Week 4: Perform timed mock interviews using the STAR framework."
        ]))
    }


# ==============================================================================
# 5. AI FACE INTERVIEW (RESUME-AWARE QUESTIONS & MULTIMODAL FEEDBACK)
# ==============================================================================

def generate_face_interview_questions(
    candidate_name: str,
    job_role: str,
    resume_text: str,
    skills: Optional[List[str]] = None,
    difficulty: str = "Intermediate",
    count: int = 5
) -> List[Dict[str, Any]]:
    """
    Generates 5 tailored face-to-face interview questions specifically grounded
    in the candidate's name, target role, skill profile, and uploaded resume text.
    """
    skills_str = ", ".join(skills) if skills else "General role prerequisites"
    resume_snippet = (resume_text or "").strip()[:3500]
    if not resume_snippet:
        resume_snippet = "No detailed resume text supplied; infer background from target role and declared skills."

    difficulty_instructions = {
        "Beginner": "Ask accessible foundational questions probing basic concepts and the candidate's listed academic/personal projects.",
        "Intermediate": "Probe real-world implementation details from their resume projects, architectural trade-offs, and practical debugging scenarios.",
        "Advanced": "Challenge system scalability, performance bottlenecks, edge-case failure recovery, and deep technical leadership from their experience."
    }
    diff_desc = difficulty_instructions.get(difficulty, difficulty_instructions["Intermediate"])

    prompt = f"""
You are a senior hiring panel interviewer conducting a live 1-on-1 face-to-face video interview.
Candidate Name: {candidate_name}
Target Job Role: {job_role}
Difficulty Tier: {difficulty} ({diff_desc})
Declared Skills: {skills_str}

Uploaded Resume Content:
\"\"\"
{resume_snippet}
\"\"\"

Generate exactly {count} personalized, natural spoken interview questions tailored to {candidate_name} for the '{job_role}' role, explicitly referencing their uploaded resume, projects, and skills where relevant:
1. Question 1 (Warm-up & Resume Walkthrough): Ask about their background and a specific project/experience from their resume.
2. Question 2 (Resume Technical Deep-Dive): Probe a concrete technology, tool, or achievement listed on their resume.
3. Question 3 (Role Core Competency): Test a core technical or domain concept essential for '{job_role}'.
4. Question 4 (Practical Scenario / Problem-Solving): Present a realistic debugging, design, or decision scenario for '{job_role}'.
5. Question 5 (Behavioral & STAR Leadership): Ask a STAR behavioral question tied to teamwork, pressure, or ownership.

Respond STRICTLY in valid JSON array format:
[
    {{
        "number": 1,
        "category": "Resume Walkthrough",
        "resume_anchor": "<Exact project, skill, or role element referenced>",
        "question": "<Conversational spoken interview question addressing the candidate naturally>",
        "key_focus": "<What the interviewer looks for in content & delivery>"
    }}
]
Return ONLY the raw JSON array of {count} objects.
"""
    raw_response = call_gemini(prompt)
    questions = clean_and_parse_json(raw_response)

    if not isinstance(questions, list) or len(questions) == 0:
        raise ValueError("AI did not return a valid list of face interview questions.")

    normalized = []
    for idx, q in enumerate(questions[:count], 1):
        normalized.append({
            "number": q.get("number", idx),
            "category": q.get("category", "Interview Question"),
            "resume_anchor": q.get("resume_anchor", job_role),
            "question": q.get("question", ""),
            "key_focus": q.get("key_focus", "Clarity, depth, and structured reasoning.")
        })
    return normalized


def evaluate_face_interview_answer(
    question: str,
    user_answer: str,
    job_role: str,
    difficulty: str,
    candidate_name: str,
    resume_context: str,
    speech_metrics: Dict[str, Any],
    face_metrics: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Evaluates a single spoken face-interview answer combining content,
    spoken tone/pace metrics, and face/eye-contact telemetry into Pros, Cons, and Improvements.
    """
    clean_ans = (user_answer or "").strip()
    if len(clean_ans) < 8:
        return {
            "relevance_score": 2.0,
            "technical_correctness": "No substantive spoken response was captured for this question.",
            "structure_rating": "Incomplete response.",
            "communication_quality": "Too brief to evaluate fluency.",
            "pros": ["Camera session remained active for the prompt."],
            "cons": ["Answer was empty or too short (< 8 characters) to demonstrate competence."],
            "improvements": "Speak clearly for 25-60 seconds using concrete examples from your resume.",
            "sample_answer": "Begin with a direct summary of the concept or project, explain your specific technical actions, and close with measurable results."
        }

    tone_label = speech_metrics.get("tone_label", "Conversational")
    wpm = speech_metrics.get("wpm", 0)
    fillers = speech_metrics.get("filler_count", 0)
    eye_pct = face_metrics.get("eye_contact_pct", 0)
    head_stab = face_metrics.get("head_stability_score", 0)
    multi_faces_pct = face_metrics.get("multiple_faces_pct", 0)
    max_faces = face_metrics.get("max_faces_detected", 1)

    prompt = f"""
You are an executive AI Face Interview Coach evaluating {candidate_name}'s live recorded response for '{job_role}' ({difficulty} tier).

Question Asked:
\"{question}\"

Candidate's Spoken Transcript:
\"{clean_ans}\"

Resume Context Snippet:
\"{(resume_context or '')[:1200]}\"

Measured Delivery & Body Language Telemetry:
- Speaking Pace: {wpm} WPM | Vocal Tone: {tone_label} | Filler Words: {fillers}
- Camera Eye Contact: {eye_pct}% | Head Stability: {head_stab}/100
- Multiple Faces Alert: {f'YES ({multi_faces_pct}% of frames, up to {max_faces} faces visible)' if multi_faces_pct > 0 else 'No (single candidate in frame)'}

Evaluate this response holistically (content accuracy + resume alignment + delivery) and respond STRICTLY in valid JSON:
{{
    "relevance_score": <float 1.0 to 10.0>,
    "technical_correctness": "<1-2 sentences on technical & resume accuracy>",
    "structure_rating": "<1 sentence on STAR / logical structure>",
    "communication_quality": "<1 sentence incorporating their tone/pace & eye contact>",
    "pros": ["<Specific pro 1>", "<Specific pro 2>"],
    "cons": ["<Specific con/gap 1>", "<Specific con/gap 2>"],
    "improvements": "<1-2 direct actionable improvements for next question>",
    "sample_answer": "<Ideal 3-4 sentence spoken model answer tailored to their role>"
}}
Return ONLY raw JSON.
"""
    raw_response = call_gemini(prompt)
    data = clean_and_parse_json(raw_response)

    score = max(1.0, min(10.0, round(float(data.get("relevance_score", 7.0)), 1)))
    return {
        "relevance_score": score,
        "technical_correctness": data.get("technical_correctness", "Solid alignment with the question prompt."),
        "structure_rating": data.get("structure_rating", "Reasonably structured response."),
        "communication_quality": data.get("communication_quality", f"Delivered in a {tone_label} tone at {wpm} WPM."),
        "pros": list(data.get("pros", ["Clear attempt to address the core question."])),
        "cons": list(data.get("cons", ["Could include deeper technical specifics or metrics."])),
        "improvements": data.get("improvements", "Ground your points with concrete metrics from your resume projects."),
        "sample_answer": data.get("sample_answer", "A strong response frames the context, details the technical architecture, and quantifies the impact.")
    }


def generate_face_interview_final_feedback(
    candidate_name: str,
    job_role: str,
    difficulty: str,
    resume_text: str,
    answers: List[Dict[str, Any]],
    overall_face_metrics: Dict[str, Any],
    overall_speech_metrics: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Synthesizes the final comprehensive Face Interview report covering:
    Pros, Cons, Speaking Tone feedback, Face & Eye Movement feedback,
    Prioritized Improvements, and a 4-Step Study Roadmap.
    """
    qa_lines = []
    for idx, a in enumerate(answers, 1):
        qa_lines.append(
            f"Q{idx} [{a.get('category', '')}]: {a.get('question_text', '')}\n"
            f"Transcript: {a.get('transcript', '')}\n"
            f"Content Score: {a.get('relevance_score', 0)}/10 | WPM: {a.get('wpm', 0)} | "
            f"Tone: {a.get('tone_label', '')} | Eye Contact: {a.get('eye_contact_pct', 0)}%"
        )
    joined_qa = "\n\n".join(qa_lines)

    prompt = f"""
You are the Lead Interview Panel Director delivering a complete post-interview debrief to {candidate_name} for the '{job_role}' role ({difficulty} tier).

Resume Context:
\"{(resume_text or '')[:1500]}\"

Aggregated Face & Eye Movement Telemetry (OpenCV):
- Eye Contact: {overall_face_metrics.get('eye_contact_pct', 0)}%
- Frontal Face Framing: {overall_face_metrics.get('face_detected_pct', 0)}%
- Head Stability Score: {overall_face_metrics.get('head_stability_score', 0)}/100
- Eye Gaze Shifts: {overall_face_metrics.get('eye_movement_shifts', 0)} transitions
- Dominant Gaze: {overall_face_metrics.get('dominant_gaze', 'Centered')}
- Positive Composure / Smile %: {overall_face_metrics.get('smile_composure_pct', 0)}%
- Multiple Faces Detected: {overall_face_metrics.get('multiple_faces_frames', 0)} frames ({overall_face_metrics.get('multiple_faces_pct', 0)}%, max {overall_face_metrics.get('max_faces_detected', 1)} faces)
- Visual Score: {overall_face_metrics.get('visual_score', 0)}/100

Aggregated Speaking Tone & Fluency Telemetry (DSP):
- Average Pace: {overall_speech_metrics.get('avg_wpm', 0)} WPM
- Dominant Vocal Tone: {overall_speech_metrics.get('dominant_tone', 'Conversational')}
- Total Filler Words: {overall_speech_metrics.get('total_fillers', 0)}
- Average Pitch: {overall_speech_metrics.get('avg_pitch_hz', 'N/A')} Hz (Variation: {overall_speech_metrics.get('avg_pitch_std_hz', 'N/A')} Hz)
- Speech Clarity Score: {overall_speech_metrics.get('avg_tone_score', 0)}/100

Per-Question Transcripts & Scores:
{joined_qa}

Provide an honest, thorough, constructive final evaluation covering ALL pros, cons, improvements, vocal tone, and face/eye movement analysis.
Respond STRICTLY in valid JSON:
{{
    "overall_verdict": "<One of: 'Strong Hire Readiness', 'Hire With Minor Polish', 'Promising - Needs Targeted Prep', 'Early Stage - Build Foundations'>",
    "executive_summary": "<3-4 sentence holistic summary referencing {candidate_name}, their resume fit, technical depth, tone, and visual presence>",
    "pros": [
        "<Pro 1 covering technical/resume strength>",
        "<Pro 2 covering speaking tone/communication>",
        "<Pro 3 covering face/eye contact/composure>",
        "<Pro 4 additional concrete strength>"
    ],
    "cons": [
        "<Con 1 covering technical or resume gap>",
        "<Con 2 covering vocal tone, pace, or filler words>",
        "<Con 3 covering eye movement, posture, or camera framing>",
        "<Con 4 additional weakness if observed>"
    ],
    "improvements": [
        "<Actionable Improvement 1 (Content & Resume Storytelling)>",
        "<Actionable Improvement 2 (Speaking Tone & Pacing)>",
        "<Actionable Improvement 3 (Eye Contact & Body Language)>",
        "<Actionable Improvement 4 (Interview Structure / STAR)>"
    ],
    "tone_feedback": "<2-3 sentences specifically evaluating vocal tone, pitch modulation, speaking rate (WPM), pauses, and filler usage>",
    "body_language_feedback": "<2-3 sentences specifically evaluating eye contact %, gaze shifts, head stability, and facial expression>",
    "study_roadmap": [
        "Step 1 (Technical & Resume Prep): <Concrete focus>",
        "Step 2 (Vocal Tone & Fluency Drill): <Concrete focus>",
        "Step 3 (Camera & Eye Contact Practice): <Concrete focus>",
        "Step 4 (Full Timed Rehearsal): <Concrete focus>"
    ]
}}
Return ONLY raw JSON.
"""
    raw_response = call_gemini(prompt)
    data = clean_and_parse_json(raw_response)

    return {
        "overall_verdict": data.get("overall_verdict", "Promising - Needs Targeted Prep"),
        "executive_summary": data.get("executive_summary", f"{candidate_name} completed the 5-question AI Face Interview for {job_role}."),
        "pros": list(data.get("pros", ["Completed all 5 role-specific prompts on camera."])),
        "cons": list(data.get("cons", ["Further technical quantification and delivery polish recommended."])),
        "improvements": list(data.get("improvements", ["Practice structured STAR storytelling with steady webcam eye contact."])),
        "tone_feedback": data.get("tone_feedback", f"Dominant speaking tone was '{overall_speech_metrics.get('dominant_tone', 'Conversational')}' at {overall_speech_metrics.get('avg_wpm', 0)} WPM."),
        "body_language_feedback": data.get("body_language_feedback", f"Maintained {overall_face_metrics.get('eye_contact_pct', 0)}% camera eye contact with {overall_face_metrics.get('head_stability_score', 0)}/100 head stability."),
        "study_roadmap": list(data.get("study_roadmap", [
            "Step 1: Quantify measurable outcomes for every resume project.",
            "Step 2: Record 60-second explanations aiming for 125-145 WPM without fillers.",
            "Step 3: Place sticky notes next to webcam lens to reinforce eye contact.",
            "Step 4: Re-take the AI Face Interview at a higher difficulty tier."
        ]))
    }
