"""
app.py - Main Streamlit Web Application for Coach.AI
A complete, fully functional AI Interview Coaching Platform.
Integrates:
- Real SQLite Data Persistence
- PDF & DOCX Resume Parsing with Scanned PDF Detection
- Real Speech Recognition & Acoustic DSP Analysis
- Step-by-Step AI Mock Interview with Multi-Level Difficulty & STAR Rubric
- Centralized Career Readiness Synthesis
- Dynamic Plotly Progress Dashboard
"""

import os
import sys
import json
import time
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Import core modules
import database as db
import ai_service as ai
import resume_service as rs
import speech_service as sp
import feedback_engine as fe

# ==============================================================================
# STREAMLIT PAGE CONFIGURATION & MODERN EDUCATIONAL LIGHT THEME
# ==============================================================================
st.set_page_config(
    page_title="Coach.AI - AI Interview Coach",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for modern, light, professional educational UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    .stApp {
        background-color: #F8FAFC;
    }

    h1, h2, h3, h4 {
        color: #0F172A;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    /* Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%);
        color: white;
        padding: 2.2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 1.8rem;
        box-shadow: 0 10px 25px -5px rgba(37, 99, 235, 0.22);
    }
    .hero-banner h1 {
        color: #FFFFFF !important;
        margin-bottom: 0.5rem;
        font-size: 2.1rem;
    }
    .hero-banner p {
        color: #E2E8F0;
        font-size: 1.05rem;
        max-width: 820px;
        margin-bottom: 0;
    }

    /* Cards */
    .clean-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 3px 6px -1px rgba(0, 0, 0, 0.04);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .clean-card:hover {
        border-color: #CBD5E1;
        box-shadow: 0 8px 15px -3px rgba(0, 0, 0, 0.06);
    }

    /* Metric Display */
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #2563EB;
        line-height: 1.2;
    }
    .metric-label {
        font-size: 0.85rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 4px;
    }

    /* Badges */
    .skill-pill {
        display: inline-block;
        background: #EFF6FF;
        color: #2563EB;
        border: 1px solid #BFDBFE;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-right: 6px;
        margin-bottom: 6px;
    }
    .missing-pill {
        display: inline-block;
        background: #FEF2F2;
        color: #DC2626;
        border: 1px solid #FECACA;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-right: 6px;
        margin-bottom: 6px;
    }
    .status-badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.82rem;
        font-weight: 600;
    }

    /* Question & Answer Box */
    .question-card {
        background: #FFFFFF;
        border-left: 6px solid #2563EB;
        border: 1px solid #E2E8F0;
        border-left-width: 6px;
        padding: 1.3rem 1.6rem;
        border-radius: 12px;
        margin: 1.2rem 0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.03);
    }
    .sample-answer-box {
        background: #F5F3FF;
        border: 1px solid #DDD6FE;
        border-radius: 10px;
        padding: 1.2rem;
        margin-top: 1rem;
    }

    /* Buttons */
    div.stButton > button:first-child {
        border-radius: 10px;
        font-weight: 600;
        padding: 0.55rem 1.3rem;
        transition: all 0.2s ease;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%);
        border: none;
        color: white;
    }
    div.stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #1D4ED8 0%, #6D28D9 100%);
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
    }
</style>
""", unsafe_allow_html=True)


# ==============================================================================
# SIDEBAR NAVIGATION & GENUINE API STATUS
# ==============================================================================
user_profile = db.get_user_profile()

with st.sidebar:
    st.markdown("""
    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 12px;">
        <div style="background: linear-gradient(135deg, #2563EB, #7C3AED); width: 44px; height: 44px; border-radius: 10px; display: flex; align-items: center; justify-content: center; color: white; font-size: 24px;">
            🎓
        </div>
        <div>
            <h3 style="margin: 0; font-size: 1.25rem; color: #0F172A;">Coach.AI</h3>
            <p style="margin: 0; font-size: 0.8rem; color: #64748B;">AI Interview Coaching</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Active Logged-in Candidate Badge
    initial_letter = user_profile.get('name', 'A')[0] if user_profile.get('name') else 'A'
    st.markdown(f"""
    <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 12px; padding: 10px 12px; margin-bottom: 14px;">
        <div style="display: flex; align-items: center; gap: 10px;">
            <div style="width: 38px; height: 38px; border-radius: 50%; background: #EFF6FF; color: #2563EB; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.95rem; border: 2px solid #BFDBFE;">
                {initial_letter}
            </div>
            <div style="overflow: hidden;">
                <div style="font-weight: 700; font-size: 0.88rem; color: #0F172A; white-space: nowrap; text-overflow: ellipsis; overflow: hidden;">{user_profile.get('name', 'Student Candidate')}</div>
                <div style="font-size: 0.72rem; color: #16A34A; font-weight: 600;">● Active Student • {len(user_profile.get('skills', []))} Skills</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("👤 Candidate Account & Skills", expanded=False):
        st.markdown(f"**Email:** `{user_profile.get('email', '')}`")
        st.markdown(f"**Role:** `{user_profile.get('target_role', '')}`")
        st.markdown(f"**Resume:** `{user_profile.get('resume_file_name', 'None')}`")
        st.markdown(f"**Skills:** {', '.join(user_profile.get('skills', [])[:5])}...")
        st.caption("Manage full profile details on the Home Dashboard.")

    page = st.radio(
        "Navigation Menu",
        [
            "🏠 Home Dashboard",
            "📄 Resume Analysis",
            "🎙️ Speech Evaluation",
            "💼 AI Mock Interview",
            "🎯 Centralized Career Readiness",
            "📈 Progress Dashboard"
        ],
        index=0,
        label_visibility="collapsed"
    )

    st.markdown("---")

    # API Status Check
    api_ready = ai.is_api_configured()
    if api_ready:
        st.markdown("""
        <div style="background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 8px; padding: 10px 12px; margin-bottom: 10px;">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="height: 10px; width: 10px; background-color: #22C55E; border-radius: 50%; display: inline-block;"></span>
                <span style="font-size: 0.85rem; font-weight: 600; color: #166534;">Gemini AI Active</span>
            </div>
            <p style="font-size: 0.74rem; color: #15803D; margin: 4px 0 0 0;">Connected to Gemini AI.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background: #FEF2F2; border: 1px solid #FECACA; border-radius: 8px; padding: 10px 12px; margin-bottom: 10px;">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="height: 10px; width: 10px; background-color: #EF4444; border-radius: 50%; display: inline-block;"></span>
                <span style="font-size: 0.85rem; font-weight: 600; color: #991B1B;">Gemini API Offline</span>
            </div>
            <p style="font-size: 0.74rem; color: #B91C1C; margin: 4px 0 0 0;">
                AI parsing & evaluation require a key in <code>.env</code>.
            </p>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("🔑 How to enable Gemini AI"):
            st.markdown("""
            1. Visit [Google AI Studio](https://aistudio.google.com/) and create a free API key.
            2. Open the file `.env` in this project directory.
            3. Add your key:
               ```env
               GEMINI_API_KEY=AIzaSy...
               ```
            4. Restart or refresh this page.
            """)

    st.markdown("""
    <div style="font-size: 0.76rem; color: #94A3B8; text-align: center; margin-top: 25px;">
        Coach.AI Platform • Production Build<br>
        SQLite Persistence • Speech DSP
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# 1. HOME DASHBOARD
# ==============================================================================
if page == "🏠 Home Dashboard":
    user_profile = db.get_user_profile()

    st.markdown(f"""
    <div class="hero-banner">
        <h1>Welcome back, {user_profile.get('name', 'Alex')} 👋</h1>
        <p>A full-stack career development and interview preparation platform. Tailored for your target role as <b>{user_profile.get('target_role', 'Software Engineer')}</b>. Analyze resumes with real AI, practice spoken communication with audio DSP, and test your skills in structured mock interviews.</p>
    </div>
    """, unsafe_allow_html=True)

    # Logged-In Candidate Profile & Skills Snapshot Card
    skills_chips_html = "".join([f'<span class="skill-pill">{s}</span>' for s in user_profile.get('skills', [])])
    st.markdown(f"""
    <div class="clean-card" style="border-left: 6px solid #2563EB; margin-bottom: 1.5rem;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 12px;">
            <div>
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
                    <span style="font-size: 0.8rem; font-weight: 700; color: #2563EB; text-transform: uppercase;">Logged-In Candidate Profile</span>
                    <span class="status-badge" style="background: #DCFCE7; color: #166534; font-size: 0.75rem;">Verified Student Profile</span>
                </div>
                <h3 style="margin: 0; font-size: 1.3rem; color: #0F172A;">
                    {user_profile.get('name', 'Alex Rivera')} • <span style="font-size: 1.05rem; color: #475569; font-weight: 600;">{user_profile.get('target_role', 'Software Engineer')}</span>
                </h3>
                <p style="margin: 4px 0 0 0; font-size: 0.85rem; color: #64748B;">
                    <b>Email:</b> {user_profile.get('email', 'alex.rivera@example.com')} &nbsp;|&nbsp; <b>Level:</b> {user_profile.get('experience_level', 'Undergraduate / Entry Level')}
                </p>
                {f'<p style="margin: 6px 0 0 0; font-size: 0.88rem; color: #334155;"><i>"{user_profile.get("bio")}"</i></p>' if user_profile.get("bio") else ''}
            </div>
            <div style="text-align: right; min-width: 210px; background: #F8FAFC; border: 1px solid #E2E8F0; padding: 10px 14px; border-radius: 10px;">
                <div style="font-size: 0.8rem; font-weight: 700; color: #7C3AED;">📄 Attached Resume:</div>
                <div style="font-size: 0.88rem; font-weight: 700; color: #0F172A; margin: 2px 0;">{user_profile.get('resume_file_name', 'Alex_Rivera_Resume.pdf')}</div>
                <div style="font-size: 0.74rem; color: #16A34A; font-weight: 600;">✓ Synced with Analysis Engine</div>
            </div>
        </div>
        <hr style="border: none; border-top: 1px solid #E2E8F0; margin: 12px 0;">
        <div>
            <span style="font-size: 0.82rem; font-weight: 700; color: #1E293B;">Verified Profile Skills ({len(user_profile.get('skills', []))}):</span>
            <div style="margin-top: 6px;">
                {skills_chips_html}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("✏️ Manage Candidate Profile & Skills", expanded=False):
        c_p1, c_p2 = st.columns(2)
        with c_p1:
            new_name = st.text_input("Full Name:", value=user_profile.get('name', ''), key="prof_name")
            new_email = st.text_input("Email Address:", value=user_profile.get('email', ''), key="prof_email")
            role_options = [
                "Software Engineer", "Frontend Developer", "Backend Developer", "Full-Stack Developer",
                "Data Scientist", "Data Analyst", "Machine Learning Engineer", "Cyber Security Analyst",
                "Cloud / DevOps Engineer", "Product Manager"
            ]
            current_role_idx = role_options.index(user_profile.get('target_role', 'Software Engineer')) if user_profile.get('target_role') in role_options else 0
            new_role = st.selectbox("Target Career Role:", role_options, index=current_role_idx, key="prof_role")
            new_level = st.selectbox("Experience Level:", ["Undergraduate / Entry Level", "Junior Engineer (1-2 yrs)", "Mid-Level (3-5 yrs)"], key="prof_level")
            new_bio = st.text_area("Professional Bio / Goals:", value=user_profile.get('bio', ''), height=70, key="prof_bio")
            if st.button("💾 Save Profile Details", type="primary", key="save_prof_btn"):
                db.update_user_profile({
                    "name": new_name,
                    "email": new_email,
                    "target_role": new_role,
                    "experience_level": new_level,
                    "bio": new_bio,
                    "skills": user_profile.get('skills', [])
                })
                st.success("Profile updated successfully!")
                st.rerun()

        with c_p2:
            st.markdown("<b>Skills & Resume Management:</b>", unsafe_allow_html=True)
            new_skill = st.text_input("Add a New Skill:", placeholder="e.g. Kubernetes, TypeScript, PyTorch", key="prof_new_skill")
            if st.button("➕ Add Skill", key="add_skill_btn"):
                if new_skill.strip():
                    db.add_user_skill(new_skill.strip())
                    st.success(f"Added skill '{new_skill.strip()}'.")
                    st.rerun()

            if user_profile.get('skills'):
                skill_to_remove = st.selectbox("Remove a Skill:", ["-- Select Skill to Remove --"] + user_profile.get('skills', []), key="prof_rm_skill")
                if st.button("🗑️ Remove Selected Skill", key="rm_skill_btn"):
                    if skill_to_remove and skill_to_remove != "-- Select Skill to Remove --":
                        db.remove_user_skill(skill_to_remove)
                        st.success(f"Removed skill '{skill_to_remove}'.")
                        st.rerun()

            st.markdown(f"**Attached Resume File:** `{user_profile.get('resume_file_name', 'None')}`")
            if user_profile.get('resume_text'):
                with st.expander("👁️ View Stored Resume Text", expanded=False):
                    st.text_area("Resume Plaintext:", user_profile.get('resume_text', ''), height=150, disabled=True, key="home_res_text")

    # Fetch Genuine Database Stats
    stats = db.get_dashboard_stats()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="clean-card" style="text-align: center;">
            <div class="metric-label">Completed Interviews</div>
            <div class="metric-value">{stats['total_interviews']}</div>
            <span style="font-size: 0.78rem; color: #64748B;">Recorded sessions in SQLite</span>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        val_str = f"{stats['average_interview_score']} <span style='font-size: 1rem; color: #94A3B8;'>/ 10</span>" if stats['average_interview_score'] is not None else "—"
        st.markdown(f"""
        <div class="clean-card" style="text-align: center;">
            <div class="metric-label">Avg Interview Score</div>
            <div class="metric-value">{val_str}</div>
            <span style="font-size: 0.78rem; color: #64748B;">From real completed answers</span>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        res_str = f"{stats['latest_resume_score']} <span style='font-size: 1rem; color: #94A3B8;'>/ 100</span>" if stats['latest_resume_score'] is not None else "—"
        st.markdown(f"""
        <div class="clean-card" style="text-align: center;">
            <div class="metric-label">Resume Readiness</div>
            <div class="metric-value" style="color: #7C3AED;">{res_str}</div>
            <span style="font-size: 0.78rem; color: #64748B;">{'Latest resume evaluation' if stats['latest_resume_score'] is not None else 'No resume analyzed yet'}</span>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        speech_str = f"{stats['latest_speech_score']} <span style='font-size: 1rem; color: #94A3B8;'>/ 100</span>" if stats['latest_speech_score'] is not None else "—"
        st.markdown(f"""
        <div class="clean-card" style="text-align: center;">
            <div class="metric-label">Speech Clarity</div>
            <div class="metric-value" style="color: #10B981;">{speech_str}</div>
            <span style="font-size: 0.78rem; color: #64748B;">{'Latest communication score' if stats['latest_speech_score'] is not None else 'No audio evaluated yet'}</span>
        </div>
        """, unsafe_allow_html=True)

    # Empty State Notice if no history exists yet
    if stats['total_interviews'] == 0 and stats['total_resumes_analyzed'] == 0:
        st.markdown("""
        <div style="background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 12px; padding: 1.2rem 1.5rem; margin-top: 0.5rem; margin-bottom: 1.5rem;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 1.5rem;">ℹ️</span>
                <div>
                    <h4 style="margin: 0; color: #1E40AF; font-size: 1.05rem;">Fresh Profile Ready</h4>
                    <p style="margin: 3px 0 0 0; color: #1E3A8A; font-size: 0.92rem;">
                        You have not recorded any interview or resume evaluations yet. The dashboard statistics above will update automatically once you complete an activity below.
                    </p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<h3 style='margin-top: 1.5rem;'>Interactive Preparation Modules</h3>", unsafe_allow_html=True)

    fcol1, fcol2 = st.columns(2)
    with fcol1:
        st.markdown("""
        <div class="clean-card">
            <div style="font-size: 1.8rem; margin-bottom: 0.4rem;">📄</div>
            <h4 style="margin-top: 0; font-size: 1.2rem;">Resume Analysis & Skill Gap Audit</h4>
            <p style="color: #64748B; font-size: 0.92rem; line-height: 1.5;">
                Upload your PDF or Word DOCX resume. Our AI extracts your technical & soft skills, education, and project background, cross-checks against industry prerequisites, and scores your profile out of 100 using a defined 5-part rubric.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="clean-card">
            <div style="font-size: 1.8rem; margin-bottom: 0.4rem;">🎙️</div>
            <h4 style="margin-top: 0; font-size: 1.2rem;">Speech & Fluency Evaluation</h4>
            <p style="color: #64748B; font-size: 0.92rem; line-height: 1.5;">
                Record your practice responses directly from your browser or upload WAV audio. Convert speech to text, analyze speaking cadence (WPM), detect verbal fillers ('um', 'like', 'basically'), and measure acoustic pauses using digital signal processing.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with fcol2:
        st.markdown("""
        <div class="clean-card">
            <div style="font-size: 1.8rem; margin-bottom: 0.4rem;">💼</div>
            <h4 style="margin-top: 0; font-size: 1.2rem;">AI Mock Interview Session</h4>
            <p style="color: #64748B; font-size: 0.92rem; line-height: 1.5;">
                Choose your role and difficulty level (Beginner, Intermediate, Advanced). Answer 5 tailored questions one by one via text or voice. Receive instant AI scoring out of 10, technical accuracy feedback, structure ratings, and ideal model answers.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="clean-card">
            <div style="font-size: 1.8rem; margin-bottom: 0.4rem;">🎯</div>
            <h4 style="margin-top: 0; font-size: 1.2rem;">Centralized Career Readiness</h4>
            <p style="color: #64748B; font-size: 0.92rem; line-height: 1.5;">
                Synthesizes your Resume Score (30%), Speech Clarity (30%), and Mock Interview Performance (40%) into a transparent readiness score with personalized technical roadmaps and actionable study steps.
            </p>
        </div>
        """, unsafe_allow_html=True)


# ==============================================================================
# 2. RESUME ANALYSIS MODULE
# ==============================================================================
elif page == "📄 Resume Analysis":
    st.markdown("""
    <h2>Resume Analysis & Skill Gap Audit</h2>
    <p style="color: #64748B;">Upload your PDF or Word DOCX resume to extract technical credentials, identify missing prerequisite keywords, and receive a rubric-based readiness score.</p>
    """, unsafe_allow_html=True)

    r_col1, r_col2 = st.columns([2, 1])
    with r_col1:
        res_role_options = [
            "Software Engineer",
            "Frontend Developer",
            "Backend Developer",
            "Full-Stack Developer",
            "Data Scientist",
            "Data Analyst",
            "Machine Learning Engineer",
            "Cyber Security Analyst",
            "Cloud / DevOps Engineer",
            "Product Manager"
        ]
        user_p_role = user_profile.get('target_role', 'Software Engineer')
        res_role_idx = res_role_options.index(user_p_role) if user_p_role in res_role_options else 0
        target_role = st.selectbox(
            "Select Target Job Role:",
            res_role_options,
            index=res_role_idx
        )
        custom_role = st.text_input("Or enter a custom role title (optional):", placeholder="e.g. Distributed Systems Engineer")
        if custom_role.strip():
            target_role = custom_role.strip()

        candidate_name = st.text_input("Candidate Name:", value=user_profile.get('name', 'Alex Rivera'))

    with r_col2:
        st.markdown("""
        <div class="clean-card" style="padding: 1.1rem; margin-top: 25px;">
            <p style="font-weight: 600; margin: 0 0 4px 0; font-size: 0.9rem;">Evaluation Rubric (100 Pts):</p>
            <ul style="font-size: 0.8rem; color: #475569; margin: 0; padding-left: 1.2rem;">
                <li>Skills Match: 35 pts</li>
                <li>Experience & Projects: 25 pts</li>
                <li>Education & Foundations: 15 pts</li>
                <li>Measurable Impact: 15 pts</li>
                <li>Structure & Formatting: 10 pts</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    # Offer Attached Profile Resume if available
    if user_profile.get("resume_text"):
        st.markdown(f"""
        <div style="background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 10px; padding: 12px 16px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;">
            <div>
                <b style="color: #166534; font-size: 0.92rem;">📄 Profile Resume Attached:</b> 
                <span style="color: #15803D; font-size: 0.9rem; font-weight: 600;">{user_profile.get('resume_file_name', 'Alex_Rivera_Resume.pdf')}</span>
                <span style="font-size: 0.78rem; color: #166534; margin-left: 8px;">({len(user_profile.get('resume_text', '').split())} words parsed)</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("⚡ Use Attached Profile Resume to Analyze", type="secondary", key="use_attached_res"):
            st.session_state["active_resume_text"] = user_profile["resume_text"]
            st.session_state["active_resume_name"] = user_profile.get("resume_file_name", "Resume.pdf")
            st.session_state["active_resume_type"] = "PDF"
            st.rerun()

    uploaded_file = st.file_uploader(
        "Or Upload New Resume Document (.pdf or .docx):",
        type=["pdf", "docx"],
        help="Upload a standard text-based PDF or Word document."
    )

    resume_text = ""
    file_type = ""
    doc_stats = {}

    if not uploaded_file and st.session_state.get("active_resume_text"):
        resume_text = st.session_state["active_resume_text"]
        file_type = st.session_state.get("active_resume_type", "PDF")
        st.info(f"Loaded active profile resume: {st.session_state.get('active_resume_name')}")
        with st.expander("👁️ View Extracted Document Text", expanded=False):
            st.text_area("Extracted Plaintext:", resume_text, height=200, disabled=True, key="attached_res_preview")

    if uploaded_file is not None:
        file_bytes = uploaded_file.read()
        try:
            with st.spinner("Parsing document and extracting text..."):
                resume_text, file_type, doc_stats = rs.parse_resume_document(uploaded_file.name, file_bytes)

            st.success(
                f"✓ Document parsed ({file_type}): {doc_stats['word_count']} words, "
                f"{doc_stats['line_count']} lines. "
                + (f"Contact: {doc_stats['detected_email']}" if doc_stats['detected_email'] else "")
            )

            with st.expander("👁️ View Extracted Document Text", expanded=False):
                st.text_area("Extracted Plaintext:", resume_text, height=220, disabled=True)

        except rs.ScannedPDFException as spe:
            st.error(f"⚠️ {spe}")
        except rs.InvalidResumeException as ire:
            st.error(f"⚠️ {ire}")
        except Exception as e:
            st.error(f"Unexpected file error: {e}")

    if resume_text:
        analyze_btn = st.button("🚀 Analyze Resume with Gemini AI", type="primary")

        if analyze_btn:
            if not ai.is_api_configured():
                st.error(
                    "⚠️ Gemini API Key Required: Cannot perform live AI resume analysis without a valid GEMINI_API_KEY. "
                    "Please add your key to the .env file in the project folder and try again."
                )
            else:
                try:
                    with st.spinner(f"Analyzing resume against '{target_role}' industry standards..."):
                        analysis = ai.analyze_resume_with_gemini(resume_text, target_role)

                        # Save to SQLite
                        c_name = candidate_name.strip() if candidate_name.strip() else analysis.get("candidate_name", "Student")
                        analysis["candidate_name"] = c_name
                        analysis["file_name"] = uploaded_file.name if uploaded_file else "Uploaded_Resume"
                        analysis["file_type"] = file_type

                        report_id = db.save_resume_analysis(analysis)

                        st.markdown("---")
                        st.markdown(f"<h3>Resume Analysis Report: {target_role}</h3>", unsafe_allow_html=True)

                        # Top Score Display with Rubric Breakdown
                        score = analysis["resume_score"]
                        score_color = "#10B981" if score >= 80 else ("#2563EB" if score >= 65 else "#EF4444")
                        bd = analysis["score_breakdown"]

                        sc_col1, sc_col2 = st.columns([1, 2])
                        with sc_col1:
                            st.markdown(f"""
                            <div class="clean-card" style="text-align: center; border-top: 5px solid {score_color};">
                                <div class="metric-label">Overall Readiness Score</div>
                                <div class="metric-value" style="color: {score_color};">{score} <span style="font-size: 1.1rem; color: #94A3B8;">/ 100</span></div>
                                <p style="font-size: 0.82rem; color: #64748B; margin-top: 8px;">Candidate: <b>{c_name}</b></p>
                            </div>
                            """, unsafe_allow_html=True)

                        with sc_col2:
                            st.markdown(f"""
                            <div class="clean-card">
                                <h4 style="margin-top: 0; font-size: 1rem; color: #0F172A;">Rubric Score Breakdown:</h4>
                                <div style="font-size: 0.88rem; color: #334155; line-height: 1.8;">
                                    <b>Skills Match:</b> {bd.get('skills_match', 0)} / 35 pts<br>
                                    <b>Experience & Projects:</b> {bd.get('experience_depth', 0)} / 25 pts<br>
                                    <b>Education & Foundations:</b> {bd.get('education', 0)} / 15 pts<br>
                                    <b>Measurable Impact:</b> {bd.get('measurable_impact', 0)} / 15 pts<br>
                                    <b>Structure & Formatting:</b> {bd.get('formatting_structure', 0)} / 10 pts
                                </div>
                            </div>
                            """, unsafe_allow_html=True)

                        # Skills Detected vs Missing
                        st.markdown("""
                        <div class="clean-card">
                            <h4 style="margin-top: 0; color: #1E3A8A;">Identified Technical & Soft Skills</h4>
                            <div>
                        """, unsafe_allow_html=True)
                        for sk in analysis["technical_skills"]:
                            st.markdown(f"<span class='skill-pill'>✓ {sk}</span>", unsafe_allow_html=True)
                        for ssk in analysis["soft_skills"]:
                            st.markdown(f"<span class='skill-pill' style='background: #F3E8FF; color: #7C3AED; border-color: #E9D5FF;'>★ {ssk}</span>", unsafe_allow_html=True)
                        
                        st.markdown("""
                            </div>
                            <h4 style="margin-top: 1.2rem; color: #991B1B;">Missing Prerequisites for Target Role:</h4>
                            <div>
                        """, unsafe_allow_html=True)
                        for msk in analysis["missing_skills"]:
                            st.markdown(f"<span class='missing-pill'>+ {msk}</span>", unsafe_allow_html=True)
                        st.markdown("</div></div>", unsafe_allow_html=True)

                        # Strengths & Suggestions
                        str_col, sug_col = st.columns(2)
                        with str_col:
                            st.markdown("""
                            <div class="clean-card" style="border-left: 4px solid #10B981;">
                                <h4 style="color: #065F46; margin-top: 0;">✨ Key Resume Strengths</h4>
                                <ul style="color: #334155; padding-left: 1.2rem; font-size: 0.92rem; line-height: 1.6;">
                            """, unsafe_allow_html=True)
                            for s_item in analysis["strengths"]:
                                st.markdown(f"<li>{s_item}</li>", unsafe_allow_html=True)
                            st.markdown("</ul></div>", unsafe_allow_html=True)

                        with sug_col:
                            st.markdown("""
                            <div class="clean-card" style="border-left: 4px solid #7C3AED;">
                                <h4 style="color: #5B21B6; margin-top: 0;">🎯 Actionable Improvement Tips</h4>
                                <ul style="color: #334155; padding-left: 1.2rem; font-size: 0.92rem; line-height: 1.6;">
                            """, unsafe_allow_html=True)
                            for sg_item in analysis["suggestions"]:
                                st.markdown(f"<li>{sg_item}</li>", unsafe_allow_html=True)
                            st.markdown("</ul></div>", unsafe_allow_html=True)

                        st.success(f"Analysis saved to database (Record #{report_id}). Check the Progress Dashboard to view historical records.")

                except ai.GeminiUnavailableException as gue:
                    st.error(f"⚠️ {gue}")
                except Exception as e:
                    st.error(f"Analysis Error: {e}")


# ==============================================================================
# 3. SPEECH EVALUATION MODULE
# ==============================================================================
elif page == "🎙️ Speech Evaluation":
    st.markdown("""
    <h2>Speech & Fluency Evaluation</h2>
    <p style="color: #64748B;">Record or upload your spoken practice responses. Uses speech recognition to transcribe your audio, detect verbal fillers ('um', 'like', 'you know'), compute speaking pace (WPM), and evaluate clarity.</p>
    """, unsafe_allow_html=True)

    tab_mic, tab_file, tab_text = st.tabs(["🎙️ Microphone Recording", "📁 Audio File Upload", "✍️ Manual Transcript Input"])

    audio_bytes = None
    source_type = "microphone"
    file_name = "mic_recording.wav"
    manual_text = ""

    with tab_mic:
        st.markdown("<p style='font-size: 0.9rem; color: #475569;'>Click the red button below to record your practice answer (15 to 60 seconds recommended):</p>", unsafe_allow_html=True)
        rec = st.audio_input("Record Practice Speech:")
        if rec is not None:
            audio_bytes = rec.read()
            source_type = "microphone"
            file_name = "microphone_recording.wav"
            st.audio(audio_bytes, format="audio/wav")

    with tab_file:
        st.markdown("<p style='font-size: 0.9rem; color: #475569;'>Upload a pre-recorded WAV or audio answer:</p>", unsafe_allow_html=True)
        up_audio = st.file_uploader("Upload audio (.wav):", type=["wav"])
        if up_audio is not None:
            audio_bytes = up_audio.read()
            source_type = "upload"
            file_name = up_audio.name
            st.audio(audio_bytes)

    with tab_text:
        st.markdown("<p style='font-size: 0.9rem; color: #475569;'>Or paste a transcribed answer if your microphone is unavailable:</p>", unsafe_allow_html=True)
        manual_text = st.text_area(
            "Spoken Transcript:",
            placeholder="Type or paste your spoken answer here (e.g. 'Um, basically in my last project, like we had 10,000 users...').",
            height=120
        )
        manual_duration = st.number_input("Estimated speaking duration (seconds):", min_value=5.0, max_value=300.0, value=25.0)

    # Transcription & Evaluation
    if audio_bytes is not None or (manual_text and manual_text.strip()):
        st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
        eval_speech_btn = st.button("📊 Evaluate Speech & Delivery", type="primary")

        if eval_speech_btn:
            transcript = ""
            duration_sec = 0.0

            if audio_bytes is not None:
                with st.spinner("Transcribing audio via SpeechRecognition..."):
                    tx, err = sp.transcribe_audio_bytes(audio_bytes)
                    if err:
                        st.warning(f"Speech Recognition Note: {err}")
                    transcript = tx

                # If speech recognition was unreachable or empty, prompt student
                if not transcript:
                    st.info("Could not extract speech text from the audio buffer. If using a sandbox without microphone drivers, you can enter the transcript text directly in the 'Manual Transcript Input' tab.")
            else:
                transcript = manual_text.strip()
                duration_sec = float(manual_duration)
                source_type = "text"
                file_name = "manual_entry.txt"

            if transcript:
                with st.spinner("Analyzing speaking cadence, verbal fillers, and acoustics..."):
                    try:
                        report = sp.evaluate_speech_delivery(
                            transcript=transcript,
                            duration_sec=duration_sec,
                            audio_bytes=audio_bytes,
                            source_type=source_type,
                            file_name=file_name
                        )

                        st.markdown("---")
                        st.markdown("<h3>Speech Analysis Results</h3>", unsafe_allow_html=True)

                        # 4 Core Metrics
                        m1, m2, m3, m4 = st.columns(4)
                        with m1:
                            st.markdown(f"""
                            <div class="clean-card" style="text-align: center;">
                                <div class="metric-label">Speaking Pace</div>
                                <div class="metric-value" style="color: {report['pace_color']};">{report['wpm']}</div>
                                <span style="font-size: 0.8rem; font-weight: 600; color: {report['pace_color']};">{report['pace_status']}</span>
                            </div>
                            """, unsafe_allow_html=True)

                        with m2:
                            st.markdown(f"""
                            <div class="clean-card" style="text-align: center;">
                                <div class="metric-label">Filler Words</div>
                                <div class="metric-value" style="color: {'#10B981' if report['filler_count'] <= 2 else '#EF4444'};">{report['filler_count']}</div>
                                <span style="font-size: 0.8rem; font-weight: 600; color: #64748B;">{report['filler_percentage']}% of speech</span>
                            </div>
                            """, unsafe_allow_html=True)

                        with m3:
                            st.markdown(f"""
                            <div class="clean-card" style="text-align: center;">
                                <div class="metric-label">Clarity Score</div>
                                <div class="metric-value" style="color: #7C3AED;">{report['clarity_score']} <span style="font-size: 1rem; color: #94A3B8;">/ 100</span></div>
                                <span style="font-size: 0.8rem; font-weight: 600; color: #7C3AED;">Communication Index</span>
                            </div>
                            """, unsafe_allow_html=True)

                        with m4:
                            st.markdown(f"""
                            <div class="clean-card" style="text-align: center;">
                                <div class="metric-label">Duration & Words</div>
                                <div class="metric-value" style="color: #0F172A; font-size: 1.8rem;">{report['word_count']} <span style="font-size: 0.85rem; color: #64748B;">words</span></div>
                                <span style="font-size: 0.8rem; color: #64748B;">{report['duration_sec']}s recorded</span>
                            </div>
                            """, unsafe_allow_html=True)

                        # Transcript & DSP breakdown
                        b1, b2 = st.columns(2)
                        with b1:
                            st.markdown(f"""
                            <div class="clean-card">
                                <h4 style="margin-top: 0; color: #0F172A;">🗣️ Spoken Transcript</h4>
                                <p style="color: #334155; font-size: 0.95rem; line-height: 1.6; font-style: italic;">
                                    "{report['transcript']}"
                                </p>
                                <hr style="border: none; border-top: 1px solid #E2E8F0; margin: 10px 0;">
                                <p style="font-size: 0.86rem; color: #475569; margin: 0;">
                                    <b>Pacing Assessment:</b> {report['pace_feedback']}
                                </p>
                            </div>
                            """, unsafe_allow_html=True)

                            if report["detected_fillers"]:
                                st.markdown("""
                                <div class="clean-card">
                                    <h4 style="margin-top: 0; color: #0F172A;">Identified Filler Words:</h4>
                                """, unsafe_allow_html=True)
                                for fw, count in report["detected_fillers"].items():
                                    st.markdown(f"<span class='missing-pill'>'{fw}': {count}x</span>", unsafe_allow_html=True)
                                st.markdown("</div>", unsafe_allow_html=True)

                        with b2:
                            st.markdown("""
                            <div class="clean-card" style="border-left: 4px solid #2563EB;">
                                <h4 style="margin-top: 0; color: #1E40AF;">🎯 Delivery & Communication Tips</h4>
                                <ul style="color: #334155; font-size: 0.92rem; line-height: 1.6; padding-left: 1.2rem;">
                            """, unsafe_allow_html=True)
                            for tip in report["feedback_tips"]:
                                st.markdown(f"<li>{tip}</li>", unsafe_allow_html=True)
                            st.markdown("</ul></div>", unsafe_allow_html=True)

                            # Rubric Breakdown
                            rb = report["score_breakdown"]
                            st.markdown(f"""
                            <div class="clean-card">
                                <h4 style="margin-top: 0; color: #0F172A; font-size: 0.95rem;">Communication Scoring Rubric:</h4>
                                <div style="font-size: 0.85rem; color: #475569; line-height: 1.7;">
                                    <b>Cadence & Pacing:</b> {rb['pacing']} / 30 pts<br>
                                    <b>Filler Word Control:</b> {rb['filler_control']} / 25 pts<br>
                                    <b>Pause & Rhythm:</b> {rb['fluency_cadence']} / 25 pts<br>
                                    <b>Articulation:</b> {rb['articulation']} / 20 pts
                                </div>
                            </div>
                            """, unsafe_allow_html=True)

                        st.success(f"Speech evaluation saved to SQLite (Record #{report['id']}).")

                    except Exception as e:
                        st.error(f"Speech Evaluation Error: {e}")


# ==============================================================================
# 4. AI MOCK INTERVIEW MODULE
# ==============================================================================
elif page == "💼 AI Mock Interview":
    st.markdown("""
    <h2>AI Mock Interview Session</h2>
    <p style="color: #64748B;">Practice technical and behavioral interview questions tailored to your chosen role and difficulty tier. Evaluated one question at a time with real-time AI scoring, STAR structure feedback, and model sample answers.</p>
    """, unsafe_allow_html=True)

    # State Initialization
    if "interview_active" not in st.session_state:
        st.session_state.interview_active = False
    if "interview_role" not in st.session_state:
        st.session_state.interview_role = "Software Engineer"
    if "interview_difficulty" not in st.session_state:
        st.session_state.interview_difficulty = "Intermediate"
    if "interview_questions" not in st.session_state:
        st.session_state.interview_questions = []
    if "current_q_index" not in st.session_state:
        st.session_state.current_q_index = 0
    if "session_answers" not in st.session_state:
        st.session_state.session_answers = []
    if "session_completed" not in st.session_state:
        st.session_state.session_completed = False

    # 1. SETUP VIEW (Not yet active)
    if not st.session_state.interview_active:
        st.markdown("""
        <div class="clean-card">
            <h3 style="margin-top: 0; font-size: 1.25rem;">Configure Mock Interview</h3>
            <p style="color: #64748B; font-size: 0.95rem;">Select your desired engineering domain and difficulty tier. Gemini AI will generate 5 targeted interview questions tested in real-world technical hiring loops.</p>
        </div>
        """, unsafe_allow_html=True)

        scol1, scol2 = st.columns(2)
        with scol1:
            mock_role_options = [
                "Software Engineer",
                "Frontend Developer",
                "Backend Developer",
                "Full-Stack Developer",
                "Data Scientist",
                "Data Analyst",
                "Machine Learning Engineer",
                "Cyber Security Analyst",
                "Cloud / DevOps Engineer",
                "Product Manager"
            ]
            up_role = user_profile.get('target_role', 'Software Engineer')
            mock_idx = mock_role_options.index(up_role) if up_role in mock_role_options else 0
            sel_role = st.selectbox(
                "Target Job Role:",
                mock_role_options,
                index=mock_idx
            )
            custom_mock_role = st.text_input("Or custom role title (optional):")
            if custom_mock_role.strip():
                sel_role = custom_mock_role.strip()

        with scol2:
            sel_difficulty = st.select_slider(
                "Interview Difficulty Level:",
                options=["Beginner", "Intermediate", "Advanced"],
                value="Intermediate",
                help="Beginner: Foundations & definitions. Intermediate: Architecture & trade-offs. Advanced: Scalability & edge-cases."
            )

            st.markdown(f"""
            <div style="font-size: 0.85rem; color: #475569; padding-top: 10px;">
                <b>{sel_difficulty} Tier:</b> {'Core fundamentals, definitions, and basic logic.' if sel_difficulty == 'Beginner' else ('Practical implementation, architectural trade-offs, and project challenges.' if sel_difficulty == 'Intermediate' else 'High-concurrency systems, edge-case failure modes, and security hardening.')}
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
        start_interview_btn = st.button("🚀 Start 5-Question Interview", type="primary")

        if start_interview_btn:
            if not ai.is_api_configured():
                st.error(
                    "⚠️ Gemini API Key Required: Cannot generate live interview questions without a valid GEMINI_API_KEY. "
                    "Please add your key to the .env file in the project directory."
                )
            else:
                try:
                    with st.spinner(f"Generating 5 {sel_difficulty} interview questions for '{sel_role}'..."):
                        qs = ai.generate_interview_questions(sel_role, sel_difficulty, count=5)
                        st.session_state.interview_role = sel_role
                        st.session_state.interview_difficulty = sel_difficulty
                        st.session_state.interview_questions = qs
                        st.session_state.current_q_index = 0
                        st.session_state.session_answers = []
                        st.session_state.session_completed = False
                        st.session_state.interview_active = True
                        st.rerun()
                except ai.GeminiUnavailableException as gue:
                    st.error(f"⚠️ {gue}")
                except Exception as e:
                    st.error(f"Failed to generate questions: {e}")

    # 2. ACTIVE INTERVIEW (Step-by-Step Question Interface)
    elif st.session_state.interview_active and not st.session_state.session_completed:
        idx = st.session_state.current_q_index
        total_q = len(st.session_state.interview_questions)
        q_obj = st.session_state.interview_questions[idx]

        # Top progress bar
        progress_val = (idx + 1) / total_q
        st.progress(progress_val)

        st.markdown(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
            <span style="font-weight: 700; color: #2563EB; font-size: 0.95rem;">QUESTION {idx + 1} OF {total_q}</span>
            <div>
                <span class="status-badge" style="background: #EFF6FF; color: #2563EB; margin-right: 6px;">Role: {st.session_state.interview_role}</span>
                <span class="status-badge" style="background: #F3E8FF; color: #7C3AED;">Tier: {st.session_state.interview_difficulty}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Question Presentation Card
        st.markdown(f"""
        <div class="question-card">
            <span style="font-size: 0.8rem; font-weight: 600; color: #64748B; text-transform: uppercase;">Category: {q_obj.get('category', 'Technical')}</span>
            <h3 style="margin: 6px 0 8px 0; font-size: 1.25rem; color: #0F172A; line-height: 1.4;">
                {q_obj['question']}
            </h3>
            <p style="font-size: 0.82rem; color: #64748B; margin: 0;">
                <b>Key Evaluation Focus:</b> {q_obj.get('key_focus', 'Depth of explanation, structural clarity, and trade-off awareness.')}
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Answer Input (Text or Voice)
        st.markdown("<p style='font-weight: 600; margin-bottom: 4px; color: #0F172A;'>Your Answer:</p>", unsafe_allow_html=True)
        user_answer_text = st.text_area(
            "Type your response:",
            key=f"ans_text_{idx}",
            placeholder="Structure your answer clearly: state the core concept, walk through an implementation example, and explain the result or trade-offs...",
            height=130,
            label_visibility="collapsed"
        )

        with st.expander("🎙️ Or record voice answer for this question"):
            q_rec = st.audio_input(f"Record audio for Q{idx + 1}:", key=f"q_rec_{idx}")
            if q_rec is not None:
                transcription, err = sp.transcribe_audio_bytes(q_rec.read())
                if transcription:
                    st.info(f"Transcribed audio: \"{transcription}\"")
                    if not user_answer_text:
                        user_answer_text = transcription

        # Submit Answer Button
        submit_ans_btn = st.button("✨ Submit Answer & Get AI Feedback", type="primary")

        if submit_ans_btn:
            if not user_answer_text or len(user_answer_text.strip()) < 8:
                st.warning("Please provide a substantive response before submitting.")
            elif not ai.is_api_configured():
                st.error("⚠️ Gemini API Key Required: Cannot evaluate answers without an active API key in .env.")
            else:
                try:
                    with st.spinner("AI Interview Coach is evaluating your response..."):
                        eval_res = ai.evaluate_interview_answer(
                            question=q_obj["question"],
                            user_answer=user_answer_text,
                            job_role=st.session_state.interview_role,
                            difficulty=st.session_state.interview_difficulty
                        )

                        record = {
                            "question_text": q_obj["question"],
                            "difficulty": st.session_state.interview_difficulty,
                            "user_answer": user_answer_text,
                            "relevance_score": eval_res["relevance_score"],
                            "technical_correctness": eval_res["technical_correctness"],
                            "structure_rating": eval_res["structure_rating"],
                            "communication_quality": eval_res["communication_quality"],
                            "strengths": eval_res["strengths"],
                            "missing_points": eval_res["missing_points"],
                            "suggestions": eval_res["suggestions"],
                            "sample_answer": eval_res["sample_answer"]
                        }
                        st.session_state.session_answers.append(record)

                        # Render Question Evaluation Card
                        st.markdown("---")
                        st.markdown(f"<h4>Feedback for Question {idx + 1}</h4>", unsafe_allow_html=True)

                        rel_score = eval_res["relevance_score"]
                        score_color = "#10B981" if rel_score >= 8.0 else ("#2563EB" if rel_score >= 6.0 else "#EF4444")

                        sc_c1, sc_c2 = st.columns([1, 3])
                        with sc_c1:
                            st.markdown(f"""
                            <div class="clean-card" style="text-align: center; border-top: 4px solid {score_color};">
                                <div class="metric-label">Relevance Score</div>
                                <div class="metric-value" style="color: {score_color};">{rel_score} <span style="font-size: 1rem; color: #94A3B8;">/ 10</span></div>
                            </div>
                            """, unsafe_allow_html=True)

                        with sc_c2:
                            st.markdown(f"""
                            <div class="clean-card">
                                <p style="margin: 0 0 6px 0;"><b>Technical Correctness:</b> {eval_res['technical_correctness']}</p>
                                <p style="margin: 0 0 6px 0; color: #047857;"><b>✨ Strengths:</b> {eval_res['strengths']}</p>
                                <p style="margin: 0 0 6px 0; color: #B45309;"><b>⚠️ Missing Points:</b> {eval_res['missing_points']}</p>
                                <p style="margin: 0; color: #6B21A8;"><b>💡 Improvement Tip:</b> {eval_res['suggestions']}</p>
                            </div>
                            """, unsafe_allow_html=True)

                        st.markdown(f"""
                        <div class="sample-answer-box">
                            <h5 style="color: #5B21B6; margin-top: 0; font-size: 0.95rem;">🌟 Polished Model Sample Answer:</h5>
                            <p style="color: #3730A3; font-size: 0.92rem; margin: 0; line-height: 1.6;">{eval_res['sample_answer']}</p>
                        </div>
                        """, unsafe_allow_html=True)

                        # Navigation to next question or completion
                        st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
                        if idx + 1 < total_q:
                            if st.button(f"Next: Question {idx + 2} ➔", type="primary"):
                                st.session_state.current_q_index += 1
                                st.rerun()
                        else:
                            if st.button("🏁 Finish Interview & Generate Comprehensive Report", type="primary"):
                                st.session_state.session_completed = True
                                st.rerun()

                except ai.GeminiUnavailableException as gue:
                    st.error(f"⚠️ {gue}")
                except Exception as e:
                    st.error(f"Evaluation Error: {e}")

    # 3. INTERVIEW COMPLETED SUMMARY VIEW
    elif st.session_state.session_completed:
        st.balloons()
        ans_list = st.session_state.session_answers
        avg_score = round(sum(a["relevance_score"] for a in ans_list) / len(ans_list), 1) if ans_list else 0.0

        # Generate Executive Summary & 4-Week Plan with Gemini
        summary_obj = {"performance_summary": "Completed session.", "strengths": [], "weaknesses": [], "improvement_plan": []}
        if ai.is_api_configured():
            try:
                with st.spinner("Generating final interview performance synthesis and improvement roadmap..."):
                    summary_obj = ai.generate_interview_summary(
                        job_role=st.session_state.interview_role,
                        difficulty=st.session_state.interview_difficulty,
                        answers=ans_list
                    )
            except Exception:
                pass

        # Save to SQLite
        session_id = db.save_interview_session(
            job_role=st.session_state.interview_role,
            difficulty=st.session_state.interview_difficulty,
            total_questions=len(ans_list),
            average_score=avg_score,
            performance_summary=summary_obj["performance_summary"],
            answers=ans_list,
            strengths=summary_obj.get("strengths"),
            weaknesses=summary_obj.get("weaknesses"),
            improvement_plan=summary_obj.get("improvement_plan")
        )

        st.markdown(f"""
        <div class="hero-banner" style="text-align: center; padding: 2rem;">
            <h1>🎉 Mock Interview Completed!</h1>
            <p>You completed all 5 questions for <b>{st.session_state.interview_role}</b> ({st.session_state.interview_difficulty} Tier).</p>
            <div style="font-size: 3.2rem; font-weight: 800; color: #FFFFFF; margin: 12px 0;">
                {avg_score} <span style="font-size: 1.5rem; color: #E2E8F0;">/ 10</span>
            </div>
            <p style="font-size: 0.95rem;">Session officially saved to SQLite Database (Session #{session_id}).</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<h3>Executive Performance Synthesis</h3>", unsafe_allow_html=True)
        st.markdown(f"""
        <div class="clean-card">
            <p style="font-size: 1rem; color: #1E293B; line-height: 1.6; margin: 0;">
                {summary_obj['performance_summary']}
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Strengths & Weaknesses
        f1, f2 = st.columns(2)
        with f1:
            st.markdown("""
            <div class="clean-card" style="border-left: 4px solid #10B981;">
                <h4 style="color: #065F46; margin-top: 0;">🌟 Top Demonstrated Competencies</h4>
                <ul style="color: #334155; padding-left: 1.2rem; font-size: 0.92rem; line-height: 1.6;">
            """, unsafe_allow_html=True)
            for st_item in summary_obj.get("strengths", []):
                st.markdown(f"<li>{st_item}</li>", unsafe_allow_html=True)
            st.markdown("</ul></div>", unsafe_allow_html=True)

        with f2:
            st.markdown("""
            <div class="clean-card" style="border-left: 4px solid #EF4444;">
                <h4 style="color: #991B1B; margin-top: 0;">⚠️ Gaps to Target</h4>
                <ul style="color: #334155; padding-left: 1.2rem; font-size: 0.92rem; line-height: 1.6;">
            """, unsafe_allow_html=True)
            for w_item in summary_obj.get("weaknesses", []):
                st.markdown(f"<li>{w_item}</li>", unsafe_allow_html=True)
            st.markdown("</ul></div>", unsafe_allow_html=True)

        # Personalized 4-Week Study Plan
        st.markdown("<h3>📅 Personalized 4-Week Action Plan</h3>", unsafe_allow_html=True)
        st.markdown("<div class='clean-card'><ol style='color: #1E293B; padding-left: 1.3rem; line-height: 1.8;'>", unsafe_allow_html=True)
        for plan_step in summary_obj.get("improvement_plan", []):
            st.markdown(f"<li><b>{plan_step}</b></li>", unsafe_allow_html=True)
        st.markdown("</ol></div>", unsafe_allow_html=True)

        # Question by question review expander
        with st.expander("📝 Review All Answers & Model Solutions", expanded=False):
            for idx, a in enumerate(ans_list, 1):
                st.markdown(f"**Q{idx}: {a['question_text']}** (Score: {a['relevance_score']}/10)")
                st.markdown(f"*Your Answer:* {a['user_answer']}")
                st.markdown(f"*Model Answer:* {a['sample_answer']}")
                st.markdown("---")

        if st.button("🔄 Start Another Mock Interview", type="primary"):
            st.session_state.interview_active = False
            st.session_state.session_completed = False
            st.session_state.session_answers = []
            st.session_state.current_q_index = 0
            st.rerun()


# ==============================================================================
# 5. CENTRALIZED CAREER READINESS (AI FEEDBACK ENGINE)
# ==============================================================================
elif page == "🎯 Centralized Career Readiness":
    st.markdown("""
    <h2>Centralized AI Career Readiness Engine</h2>
    <p style="color: #64748B;">Synthesizes your Resume Readiness (30%), Spoken Communication Quality (30%), and Mock Interview Performance (40%) into a transparent readiness index with a unified study roadmap.</p>
    """, unsafe_allow_html=True)

    # Fetch latest records from SQLite
    latest_resume = db.get_latest_resume_analysis()
    latest_speech = db.get_latest_speech_evaluation()
    all_sessions = db.get_all_interview_sessions()

    # Calculate readiness profile
    readiness = fe.calculate_career_readiness(
        resume_analysis=latest_resume,
        speech_eval=latest_speech,
        interview_sessions=all_sessions
    )

    if readiness.get("status") == "empty":
        st.info("ℹ️ " + readiness["message"])
    else:
        ov_score = readiness["overall_score"]
        tier_color = "#10B981" if ov_score >= 80 else ("#2563EB" if ov_score >= 65 else "#EF4444")

        # Top Synthesis Banner
        col_s1, col_s2 = st.columns([1, 2])
        with col_s1:
            st.markdown(f"""
            <div class="clean-card" style="text-align: center; border-top: 5px solid {tier_color};">
                <div class="metric-label">Overall Career Readiness</div>
                <div class="metric-value" style="color: {tier_color};">{ov_score} <span style="font-size: 1.1rem; color: #94A3B8;">/ 100</span></div>
                <span class="status-badge" style="background: #EFF6FF; color: {tier_color}; margin-top: 8px;">{readiness['readiness_tier']}</span>
            </div>
            """, unsafe_allow_html=True)

        with col_s2:
            st.markdown("""
            <div class="clean-card">
                <h4 style="margin-top: 0; color: #0F172A; font-size: 1rem;">Component Weights & Contributing Assessments:</h4>
                <div style="font-size: 0.9rem; color: #334155; line-height: 1.8;">
            """, unsafe_allow_html=True)
            comp = readiness["components_used"]
            if comp["resume"]["included"]:
                st.markdown(f"✓ <b>Resume Readiness:</b> {comp['resume']['score']}/100 (Weight: {comp['resume']['weight_percent']}%)", unsafe_allow_html=True)
            else:
                st.markdown("— <i>Resume Analysis: Not completed yet (0% weight)</i>", unsafe_allow_html=True)

            if comp["speech"]["included"]:
                st.markdown(f"✓ <b>Speech Communication:</b> {comp['speech']['score']}/100 (Weight: {comp['speech']['weight_percent']}%)", unsafe_allow_html=True)
            else:
                st.markdown("— <i>Speech Evaluation: Not completed yet (0% weight)</i>", unsafe_allow_html=True)

            if comp["interview"]["included"]:
                st.markdown(f"✓ <b>Mock Interview Average:</b> {comp['interview']['score']}/100 (Weight: {comp['interview']['weight_percent']}%)", unsafe_allow_html=True)
            else:
                st.markdown("— <i>Mock Interviews: Not completed yet (0% weight)</i>", unsafe_allow_html=True)

            st.markdown("</div></div>", unsafe_allow_html=True)

        # Executive Summary
        st.markdown(f"""
        <div class="clean-card">
            <h4 style="margin-top: 0; color: #1E3A8A;">Career Readiness Executive Summary</h4>
            <p style="color: #334155; font-size: 0.95rem; line-height: 1.6; margin: 0;">
                {readiness['summary']}
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Technical & Communication Gaps
        g1, g2 = st.columns(2)
        with g1:
            st.markdown("""
            <div class="clean-card" style="border-left: 4px solid #EF4444;">
                <h4 style="color: #991B1B; margin-top: 0;">🛠️ Priority Technical Skill Gaps</h4>
                <ul style="color: #334155; padding-left: 1.2rem; font-size: 0.92rem; line-height: 1.6;">
            """, unsafe_allow_html=True)
            for tg in readiness.get("technical_gaps", []):
                st.markdown(f"<li>{tg}</li>", unsafe_allow_html=True)
            st.markdown("</ul></div>", unsafe_allow_html=True)

        with g2:
            st.markdown("""
            <div class="clean-card" style="border-left: 4px solid #F59E0B;">
                <h4 style="color: #92400E; margin-top: 0;">🎙️ Communication & Vocal Polish Areas</h4>
                <ul style="color: #334155; padding-left: 1.2rem; font-size: 0.92rem; line-height: 1.6;">
            """, unsafe_allow_html=True)
            for cg in readiness.get("communication_gaps", []):
                st.markdown(f"<li>{cg}</li>", unsafe_allow_html=True)
            if not readiness.get("communication_gaps"):
                st.markdown("<li>No significant communication barriers detected.</li>", unsafe_allow_html=True)
            st.markdown("</ul></div>", unsafe_allow_html=True)

        # Actionable Next Steps
        st.markdown("<h3>🎯 Recommended Immediate Next Steps</h3>", unsafe_allow_html=True)
        st.markdown("<div class='clean-card'><ol style='color: #1E293B; padding-left: 1.3rem; line-height: 1.8;'>", unsafe_allow_html=True)
        for act in readiness.get("action_plan", []):
            st.markdown(f"<li>{act}</li>", unsafe_allow_html=True)
        st.markdown("</ol></div>", unsafe_allow_html=True)


# ==============================================================================
# 6. PROGRESS DASHBOARD
# ==============================================================================
elif page == "📈 Progress Dashboard":
    st.markdown("""
    <h2>Candidate Progress & Performance Dashboard</h2>
    <p style="color: #64748B;">Monitor your interview improvement trajectory over time and review historical reports saved in SQLite.</p>
    """, unsafe_allow_html=True)

    # Fetch Real SQLite Data
    stats = db.get_dashboard_stats()
    all_sessions = db.get_all_interview_sessions()
    all_resumes = db.get_all_resume_analyses()
    all_speeches = db.get_all_speech_evaluations()

    # Empty State Check
    if stats["total_interviews"] == 0 and stats["total_resumes_analyzed"] == 0 and stats["total_speech_evaluations"] == 0:
        st.markdown("""
        <div class="clean-card" style="text-align: center; padding: 3rem 1.5rem;">
            <div style="font-size: 3rem; margin-bottom: 0.8rem;">📊</div>
            <h3 style="color: #0F172A; margin-bottom: 0.5rem;">No Practice Data Recorded Yet</h3>
            <p style="color: #64748B; max-width: 500px; margin: 0 auto 1.5rem auto;">
                Complete your first mock interview, analyze your resume, or record a speech sample to begin tracking your growth trajectory!
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Dynamic KPI Row
        k1, k2, k3, k4, k5 = st.columns(5)
        with k1:
            st.markdown(f"""
            <div class="clean-card" style="text-align: center;">
                <div class="metric-label">Completed Interviews</div>
                <div class="metric-value">{stats['total_interviews']}</div>
            </div>
            """, unsafe_allow_html=True)

        with k2:
            st.markdown(f"""
            <div class="clean-card" style="text-align: center;">
                <div class="metric-label">Average Score</div>
                <div class="metric-value">{stats['average_interview_score'] if stats['average_interview_score'] is not None else '—'}</div>
            </div>
            """, unsafe_allow_html=True)

        with k3:
            st.markdown(f"""
            <div class="clean-card" style="text-align: center;">
                <div class="metric-label">Highest Score</div>
                <div class="metric-value" style="color: #10B981;">{stats['highest_interview_score'] if stats['highest_interview_score'] is not None else '—'}</div>
            </div>
            """, unsafe_allow_html=True)

        with k4:
            st.markdown(f"""
            <div class="clean-card" style="text-align: center;">
                <div class="metric-label">Resume Readiness</div>
                <div class="metric-value" style="color: #7C3AED;">{stats['latest_resume_score'] if stats['latest_resume_score'] is not None else '—'}</div>
            </div>
            """, unsafe_allow_html=True)

        with k5:
            st.markdown(f"""
            <div class="clean-card" style="text-align: center;">
                <div class="metric-label">Speech Clarity</div>
                <div class="metric-value" style="color: #2563EB;">{stats['latest_speech_score'] if stats['latest_speech_score'] is not None else '—'}</div>
            </div>
            """, unsafe_allow_html=True)

        # Plotly Score Improvement Trend (If at least 1 interview exists)
        if len(all_sessions) > 0:
            st.markdown("<h3 style='margin-top: 1.5rem;'>📈 Interview Score Improvement Trajectory</h3>", unsafe_allow_html=True)

            df = pd.DataFrame(all_sessions)
            df["attempt_label"] = [f"#{row['id']} {row['job_role']} ({row['difficulty']})" for _, row in df.iterrows()]

            fig = go.Figure()

            # Score Line
            fig.add_trace(go.Scatter(
                x=df["attempt_label"],
                y=df["average_score"],
                mode="lines+markers+text",
                name="Session Score",
                text=[f"{s}/10" for s in df["average_score"]],
                textposition="top center",
                line=dict(color="#2563EB", width=3, shape="spline"),
                marker=dict(size=10, color="#7C3AED", line=dict(color="white", width=2))
            ))

            # Benchmark Line at 8.0/10
            fig.add_hline(
                y=8.0,
                line_dash="dot",
                line_color="#10B981",
                annotation_text="Target Benchmark (8.0/10)",
                annotation_position="bottom right"
            )

            fig.update_layout(
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                height=340,
                margin=dict(l=20, r=20, t=20, b=20),
                yaxis=dict(title="Score (out of 10)", range=[0, 10.8], gridcolor="#F1F5F9"),
                xaxis=dict(gridcolor="#F1F5F9"),
                hovermode="x unified"
            )

            st.plotly_chart(fig, use_container_width=True)

        # Historical Mock Interview Reports
        if all_sessions:
            st.markdown("<h3>Past Mock Interview Sessions</h3>", unsafe_allow_html=True)
            for s in reversed(all_sessions):
                with st.expander(f"Session #{s['id']}: {s['job_role']} ({s['difficulty']}) — Score: {s['average_score']}/10 ({s['timestamp']})"):
                    st.markdown(f"**Performance Summary:** {s['performance_summary']}")
                    if s.get("strengths"):
                        st.markdown(f"**Demonstrated Strengths:** {', '.join(s['strengths'])}")
                    if s.get("weaknesses"):
                        st.markdown(f"**Identified Gaps:** {', '.join(s['weaknesses'])}")

                    # Fetch question-by-question breakdown
                    qa_rows = db.get_session_answers(s["id"])
                    if qa_rows:
                        st.markdown("##### Detailed Questions & Answers:")
                        for qa in qa_rows:
                            st.markdown(f"""
                            <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 14px; margin-bottom: 8px;">
                                <div style="font-weight: 600; color: #0F172A;">Q{qa['question_number']}: {qa['question_text']}</div>
                                <div style="font-size: 0.88rem; color: #475569; margin: 4px 0;"><b>Answer:</b> {qa['user_answer']}</div>
                                <div style="font-size: 0.84rem; color: #2563EB;"><b>Score:</b> {qa['relevance_score']}/10 | <b>Feedback:</b> {qa['strengths']}</div>
                            </div>
                            """, unsafe_allow_html=True)

        # Historical Resumes & Speech Evaluations
        tcol1, tcol2 = st.columns(2)
        with tcol1:
            if all_resumes:
                st.markdown("<h3>Past Resume Evaluations</h3>", unsafe_allow_html=True)
                for r in all_resumes[:5]:
                    with st.expander(f"Resume #{r['id']}: {r['target_role']} — Score: {r['resume_score']}/100 ({r['timestamp']})"):
                        st.markdown(f"**Candidate:** {r['candidate_name']} | **File:** {r['file_name']} ({r['file_type']})")
                        st.markdown(f"**Key Skills:** {', '.join(r['technical_skills'][:5])}")
                        st.markdown(f"**Missing Skills:** {', '.join(r['missing_skills'][:4])}")

        with tcol2:
            if all_speeches:
                st.markdown("<h3>Past Speech Evaluations</h3>", unsafe_allow_html=True)
                for sp_row in all_speeches[:5]:
                    with st.expander(f"Speech #{sp_row['id']}: {sp_row['wpm']} WPM — Clarity: {sp_row['clarity_score']}/100 ({sp_row['timestamp']})"):
                        st.markdown(f"**Pace:** {sp_row['pace_status']} ({sp_row['wpm']} WPM) | **Fillers:** {sp_row['filler_count']}")
                        st.markdown(f"**Transcript:** *\"{sp_row['transcript'][:90]}...\"*")

        # History Reset Option
        st.markdown("<div style='margin-top: 30px;'></div>", unsafe_allow_html=True)
        with st.expander("⚙️ History Management (Reset Database)", expanded=False):
            st.warning("Resetting history will permanently wipe all completed interview sessions, resume reports, and speech evaluations from SQLite.")
            if st.button("🗑️ Reset All Student History", type="secondary"):
                db.clear_all_history()
                st.success("All database history successfully wiped. Refreshing...")
                time.sleep(1)
                st.rerun()
