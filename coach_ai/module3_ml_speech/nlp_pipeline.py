"""
Module 3: NLP Pipeline for Resume Analysis
Handles text preprocessing, skill extraction, TF-IDF vectorization,
and dense domain feature extraction.
"""

import re
from typing import List, Dict, Any, Tuple, Set, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


# Known skill vocabulary for regex entity matching
KNOWN_SKILLS_TAXONOMY = {
    "software_engineering": [
        "python", "java", "c++", "data structures", "algorithms", "system design",
        "git", "rest apis", "sql", "react", "typescript", "javascript", "html5",
        "css3", "next.js", "redux", "node.js", "django", "spring boot", "fastapi",
        "postgresql", "redis", "kafka", "microservices"
    ],
    "data_science_ai": [
        "machine learning", "deep learning", "statistics", "pytorch", "tensorflow",
        "scikit-learn", "pandas", "numpy", "nlp", "computer vision", "llms", "rag",
        "transformers", "spark", "airflow", "snowflake", "databricks", "dbt", "feature engineering"
    ],
    "cloud_devops": [
        "linux", "bash", "docker", "kubernetes", "terraform", "ci/cd", "gitlab ci",
        "github actions", "aws", "azure", "gcp", "ansible", "helm", "prometheus", "grafana"
    ],
    "cybersecurity": [
        "network security", "penetration testing", "vulnerability assessment", "siem",
        "incident response", "wireshark", "metasploit", "cryptography", "zero trust", "cissp"
    ],
    "product_management": [
        "product roadmap", "agile/scrum", "user research", "data analytics", "a/b testing",
        "kpi tracking", "wireframing", "figma", "jira", "pmp", "go-to-market strategy"
    ]
}


class ResumeNLPPreprocessor:
    """
    NLP Preprocessing and Feature Extraction for resumes.
    """

    def __init__(self):
        # Build flattened lowercase skill lookup
        self.all_skills = []
        for domain, skills in KNOWN_SKILLS_TAXONOMY.items():
            self.all_skills.extend([s.lower() for s in skills])
        self.all_skills = sorted(list(set(self.all_skills)), key=lambda s: len(s), reverse=True)

    def clean_text(self, text: str) -> str:
        """Clean raw resume text: lowercase, remove special characters, normalize whitespace."""
        if not text:
            return ""
        # Remove URLs and emails
        text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
        text = re.sub(r'\S+@\S+', ' ', text)
        # Keep alphanumeric, common punctuation for tech (c++, c#, .net)
        text = re.sub(r'[^a-zA-Z0-9\+\#\.\s]', ' ', text)
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text).strip().lower()
        return text

    def extract_skills_from_text(self, text: str) -> List[str]:
        """Extract domain skills using dictionary entity matching."""
        cleaned = self.clean_text(text)
        found_skills = set()
        for skill in self.all_skills:
            # Word boundary matching where applicable
            pattern = r'(?:\b|^)' + re.escape(skill) + r'(?:\b|$)'
            if re.search(pattern, cleaned):
                found_skills.add(skill)
        return sorted(list(found_skills))

    def extract_dense_features(
        self,
        resume_text: str,
        years_experience: float = 0.0,
        degree_tier: int = 2,
        num_certs: int = 0
    ) -> np.ndarray:
        """
        Extract numerical metadata features:
        [years_exp, degree_tier, num_certs, skill_count, word_count, domain_density_se, domain_density_ai, ...]
        """
        cleaned = self.clean_text(resume_text)
        words = cleaned.split()
        word_count = len(words)
        extracted_skills = self.extract_skills_from_text(cleaned)
        skill_count = len(extracted_skills)

        # Domain keyword densities
        domain_densities = []
        for domain, skills in KNOWN_SKILLS_TAXONOMY.items():
            count = sum(1 for s in skills if s in extracted_skills)
            density = count / max(1, len(skills))
            domain_densities.append(density)

        dense = [
            years_experience,
            float(degree_tier),
            float(num_certs),
            float(skill_count),
            float(word_count) / 100.0,
        ] + domain_densities

        return np.array(dense, dtype=np.float32)


class ResumeFeaturePipeline:
    """
    Combined TF-IDF text features + Dense numerical domain features.
    """

    def __init__(self, max_tfidf_features: int = 300):
        self.preprocessor = ResumeNLPPreprocessor()
        self.vectorizer = TfidfVectorizer(
            max_features=max_tfidf_features,
            ngram_range=(1, 2),
            sublinear_tf=True,
            stop_words='english'
        )
        self.is_fitted = False

    def fit(self, texts: List[str]):
        cleaned_texts = [self.preprocessor.clean_text(t) for t in texts]
        self.vectorizer.fit(cleaned_texts)
        self.is_fitted = True
        return self

    def transform(
        self,
        texts: List[str],
        metadata_list: Optional[List[Dict[str, Any]]] = None
    ) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Pipeline must be fitted before transforming.")

        cleaned_texts = [self.preprocessor.clean_text(t) for t in texts]
        tfidf_features = self.vectorizer.transform(cleaned_texts).toarray()

        if metadata_list is None:
            # Default metadata zeros
            dense_features = np.zeros((len(texts), 10), dtype=np.float32)
        else:
            dense_rows = []
            for text, meta in zip(cleaned_texts, metadata_list):
                row = self.preprocessor.extract_dense_features(
                    resume_text=text,
                    years_experience=meta.get("years_experience", 0.0),
                    degree_tier=meta.get("degree_tier", 2),
                    num_certs=len(meta.get("certifications", []))
                )
                dense_rows.append(row)
            dense_features = np.vstack(dense_rows)

        # Concatenate TF-IDF and dense domain features
        combined = np.hstack([tfidf_features, dense_features])
        return combined

    def fit_transform(
        self,
        texts: List[str],
        metadata_list: Optional[List[Dict[str, Any]]] = None
    ) -> np.ndarray:
        self.fit(texts)
        return self.transform(texts, metadata_list)
