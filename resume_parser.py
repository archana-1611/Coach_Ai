"""
resume_parser.py - Resume PDF Parser and Text Extraction Utility for Coach.AI
Uses PyPDF2 to extract text from candidate resumes with robust error handling.
"""

import io
import re
from typing import Optional, Dict, Any
import PyPDF2


def extract_text_from_pdf(file_bytes_or_buffer) -> str:
    """
    Extracts text from an uploaded PDF file buffer or byte stream.
    
    Args:
        file_bytes_or_buffer: UploadedFile from streamlit or bytes.
        
    Returns:
        Extracted plain text string.
    """
    if file_bytes_or_buffer is None:
        return ""

    try:
        # Wrap bytes in BytesIO if needed
        if isinstance(file_bytes_or_buffer, bytes):
            stream = io.BytesIO(file_bytes_or_buffer)
        elif hasattr(file_bytes_or_buffer, "read"):
            content = file_bytes_or_buffer.read()
            stream = io.BytesIO(content)
            # Reset seek position if file object has seek
            if hasattr(file_bytes_or_buffer, "seek"):
                file_bytes_or_buffer.seek(0)
        else:
            return ""

        reader = PyPDF2.PdfReader(stream)
        extracted_pages = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            if text.strip():
                extracted_pages.append(text)

        full_text = "\n\n".join(extracted_pages).strip()
        # Clean up multiple whitespaces while preserving paragraphs
        full_text = re.sub(r"[ \t]+", " ", full_text)
        return full_text

    except Exception as e:
        print(f"[Error in extract_text_from_pdf]: {e}")
        return ""


def get_resume_stats(text: str) -> Dict[str, Any]:
    """Calculates basic stats from extracted resume text."""
    if not text:
        return {"word_count": 0, "char_count": 0, "line_count": 0, "estimated_pages": 0}
        
    words = text.split()
    lines = [l for l in text.split("\n") if l.strip()]
    return {
        "word_count": len(words),
        "char_count": len(text),
        "line_count": len(lines),
        "estimated_pages": max(1, round(len(words) / 350, 1))
    }


SAMPLE_RESUMES = {
    "Full-Stack Web Developer": """
ALEX RIVERA
alex.rivera@example.com | (555) 234-5678 | linkedin.com/in/alexrivera | github.com/alexrivera

PROFESSIONAL SUMMARY
Motivated Computer Science graduate with strong experience building full-stack web applications using React, Node.js, Python, and SQL databases. Passionate about clean code, responsive UI design, and scalable backend APIs.

TECHNICAL SKILLS
- Languages: JavaScript (ES6+), TypeScript, Python, HTML5, CSS3, SQL
- Frontend: React, Redux, Next.js, Tailwind CSS, Responsive Web Design
- Backend: Node.js, Express, FastAPI, Django, RESTful APIs, JWT Auth
- Databases & Tools: PostgreSQL, MongoDB, Git, GitHub, Docker, Postman, Linux

PROJECTS
1. E-Commerce Marketplace Platform (React, Node.js, PostgreSQL)
- Developed an end-to-end shopping platform featuring user auth, cart management, and Stripe integration.
- Designed REST APIs with Express and implemented indexing on Postgres, reducing query latency by 35%.
- Built responsive client UI using React and Tailwind CSS.

2. Campus Event Management Portal (Python, FastAPI, SQLite)
- Engineered a campus event registration web application serving 1,200+ active student users.
- Automated email confirmations using background tasks and integrated QR check-in codes.

EDUCATION
B.S. in Computer Science | University of Technology | May 2024
Relevant Coursework: Data Structures & Algorithms, Database Systems, Web Development, Software Engineering
""",
    "Data Scientist / Analyst": """
PRIYA PATEL
priya.patel@example.com | (555) 789-0123 | github.com/priyapatel-ds

SUMMARY
Analytical Data Science student with proven expertise in Python data pipelines, statistical modeling, machine learning, and interactive dashboards in Tableau and Streamlit.

TECHNICAL PROFICIENCIES
- Programming: Python (Pandas, NumPy, Scikit-Learn, PyTorch, Matplotlib, Seaborn), SQL, R
- Analytics & ML: Linear Regression, Random Forests, K-Means Clustering, NLP, A/B Testing, Feature Engineering
- Tools & Databases: PostgreSQL, SQLite, Tableau, Power BI, Git, Jupyter Notebooks

FEATURED PROJECTS
1. Customer Churn Prediction Engine (Python, Scikit-Learn, XGBoost)
- Built classification model predicting telecom customer churn with 88% ROC-AUC.
- Formulated actionable retention strategies targeting high-risk customer segments.

2. Global Carbon Emissions Interactive Dashboard (Streamlit, Plotly, Pandas)
- Aggregated 20+ years of World Bank climate indicators to build exploratory visualizations.
- Published open-source web application visited by over 800 community researchers.

EDUCATION
B.S. in Data Analytics & Applied Statistics | State University | GPA: 3.8/4.0
"""
}
