"""
Module 3: Machine Learning, Speech Evaluation and Interview Intelligence
"""

from coach_ai.module3_ml_speech.nlp_pipeline import (
    ResumeNLPPreprocessor, ResumeFeaturePipeline, KNOWN_SKILLS_TAXONOMY
)
from coach_ai.module3_ml_speech.resume_classifier import (
    StandardDecisionTreeModel, CostComplexityPrunedDecisionTreeModel,
    RandomForestBenchmarkModel, compute_classification_metrics
)
from coach_ai.module3_ml_speech.train_classifier import (
    synthesize_resume_text_corpus, train_and_evaluate_resume_models
)
from coach_ai.module3_ml_speech.speech_evaluator import (
    AcousticSignalAnalyzer, SpeechCommunicationEvaluator
)
from coach_ai.module3_ml_speech.interview_engine import (
    InterviewQuestion, PersonalizedInterviewEngine, QUESTION_BANK
)
from coach_ai.module3_ml_speech.scalability_tests import (
    run_scalability_benchmark
)

