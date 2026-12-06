# 🎓 Coach.AI – AI Interview Coaching Platform

A complete, modern AI interview preparation web application built with **React**, **FastAPI**, **Streamlit**, **Python**, **Google Gemini AI**, **SpeechRecognition**, and **SQLite**.

Coach.AI helps students and candidates prepare for job interviews through genuine, data-driven AI coaching:
1. **Resume Analysis & Skill Gap Audit** (PDF & DOCX with scanned image detection)
2. **Speech & Fluency Evaluation** (Real audio DSP, WPM, filler word detection, acoustic pause segmentation)
3. **AI Mock Interview** (Multi-tier difficulty: Beginner, Intermediate, Advanced with STAR rubric scoring)
4. **Centralized AI Career Readiness Engine** (Synthesizes Resume + Speech + Interview into a weighted readiness index)
5. **Dynamic Progress Dashboard** (Persistent SQLite queries and real-time trend visualizations)

---

## 🛠️ Technology Stack

- **Modern Frontend**: [React 19](https://react.dev/), [Vite](https://vitejs.dev/), [Lucide React Icons](https://lucide.dev/), and custom responsive design system
- **Backend API**: [FastAPI](https://fastapi.tiangolo.com/) & [Uvicorn](https://www.uvicorn.org/)
- **Alternative UI**: [Streamlit](https://streamlit.io/)
- **AI Engine**: Google Gemini API (`gemini-flash-lite-latest` / `gemini-3.8-flash` via official `google-genai` SDK)
- **Document Extraction**: [PyPDF2](https://pypdf2.readthedocs.io/) (PDF) and [python-docx](https://python-docx.readthedocs.io/) (DOCX)
- **Audio & Speech Processing**: [SpeechRecognition](https://pypi.org/project/SpeechRecognition/), `scipy.io.wavfile`, `numpy` (Acoustic Voice Activity Detection & pauses)
- **Database**: SQLite3 (`coach_ai.db`) with atomic transactions and relational foreign keys

---

## 📁 Project Architecture

```
COACH AI/
├── frontend/              # Modern React 19 + Vite Single Page Application
│   ├── src/
│   │   ├── App.jsx        # Complete React UI with all 6 modules
│   │   └── index.css      # Design system, cards, animations
│   ├── package.json
│   └── vite.config.js
├── server.py              # FastAPI REST backend & static React file server
├── run_react_app.py       # Single-command launcher for React + FastAPI platform
├── app.py                 # Streamlit alternative UI
├── run_app.py             # Streamlit launcher
├── ai_service.py          # Gemini AI service & JSON parsing
├── resume_service.py      # PDF & DOCX text extraction, scanned PDF detection & rubric
├── speech_service.py      # SpeechRecognition, acoustic DSP waveform & fluency analysis
├── database.py            # SQLite schema, transaction-safe queries & persistence
├── feedback_engine.py     # Centralized Career Readiness synthesis & study planning
├── requirements.txt       # Python dependencies
├── .env.example           # API key template
├── .env                   # Local environment variable file (never commit your key)
└── README.md              # Documentation & setup guide
```

---

## 🚀 Running the Application

### Option 1: Modern React Full-Stack UI (Recommended)
```powershell
python run_react_app.py
```
Then open your web browser at:
👉 **`http://localhost:8000`**

*(API documentation is automatically available at `http://localhost:8000/docs`)*

### Option 2: Streamlit Dashboard UI
```powershell
python run_app.py
```
*(Runs at `http://localhost:8501`)*

---

## 🚀 Installation & Setup Guide

### 1. Clone or Open Workspace
```powershell
cd "COACH AI"
```

### 2. Install Required Packages
```powershell
pip install -r requirements.txt
```

### 3. Configure Google Gemini API Key
To enable live AI resume parsing, dynamic question generation, and answer scoring:
1. Obtain a free API key from [Google AI Studio](https://aistudio.google.com/).
2. Open or create `.env` in the project root:
   ```env
   GEMINI_API_KEY=AIzaSy...your_actual_key_here
   ```
*(Note: If the key is omitted, the application clearly explains that AI features are offline rather than displaying misleading fake data).*

---

## ▶️ Running the Application

Launch with the runner script:
```powershell
python run_app.py
```

Or run directly with Streamlit:
```powershell
streamlit run app.py
```

Open your browser at **`http://localhost:8501`**.

---

## 📋 Evaluation Rubrics

### 1. Resume Readiness Rubric (100 Points)
- **Skills Match (35 pts)**: Alignment with industry prerequisites for the target role.
- **Experience & Projects (25 pts)**: Depth of hands-on implementation and technical rigor.
- **Education & Foundations (15 pts)**: Degrees, coursework, and relevant certifications.
- **Measurable Impact (15 pts)**: Quantified achievements and active action verbs.
- **Formatting & Clarity (10 pts)**: Clean organization and readability.

### 2. Speech Communication Rubric (100 Points)
- **Speaking Pace (30 pts)**: Conversational tempo (Optimal: 120–155 WPM).
- **Filler Word Control (25 pts)**: Penalties for verbal crutches (`um`, `uh`, `like`, `you know`, `basically`).
- **Fluency & Pause Cadence (25 pts)**: Measured via acoustic Voice Activity Detection (VAD).
- **Articulation & Content (20 pts)**: Completeness and vocal energy.

### 3. Mock Interview Rubric
- **Relevance Score (1.0 to 10.0 scale)**
- **Technical Correctness**: Evaluation of concepts, terminology, and accuracy.
- **Answer Structure**: Alignment with the STAR method (Situation, Task, Action, Result).
- **Communication Quality**: Articulation, conciseness, and delivery.
- **Strengths & Missing Points**: Specific gaps identified.
- **Model Sample Answer**: Polished example of an ideal senior response.

### 4. Overall Career Readiness Index
Synthesizes all completed activities:
$$\text{Career Readiness} = 0.30 \times \text{Resume} + 0.30 \times \text{Speech} + 0.40 \times (\text{Interview Avg} \times 10)$$
*(Weights dynamically re-normalize if only 1 or 2 activities have been completed).*
