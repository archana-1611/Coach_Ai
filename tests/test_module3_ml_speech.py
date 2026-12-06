"""
Unit tests for Module 3: ML Resume Classification, Speech Evaluation, and Interview Intelligence
"""

import os
import unittest
import numpy as np
from coach_ai.module3_ml_speech.nlp_pipeline import ResumeNLPPreprocessor, ResumeFeaturePipeline
from coach_ai.module3_ml_speech.resume_classifier import (
    StandardDecisionTreeModel, CostComplexityPrunedDecisionTreeModel,
    RandomForestBenchmarkModel
)
from coach_ai.module3_ml_speech.train_classifier import synthesize_resume_text_corpus
from coach_ai.module3_ml_speech.speech_evaluator import (
    AcousticSignalAnalyzer, SpeechCommunicationEvaluator
)
from coach_ai.module3_ml_speech.interview_engine import PersonalizedInterviewEngine
from coach_ai.module1_search.dataset_generator import generate_candidate, generate_job


class TestModule3MLSpeech(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.audio_path = "coach_ai/data/sample_audio/test_speech.wav"
        AcousticSignalAnalyzer.generate_synthetic_speech_wav(cls.audio_path, duration_sec=3.0, has_pauses=True)

    def test_nlp_preprocessor(self):
        prep = ResumeNLPPreprocessor()
        text = "Senior Python engineer with experience in PyTorch, Docker, and Kubernetes. Contact: dev@example.com"
        cleaned = prep.clean_text(text)
        self.assertNotIn("dev@example.com", cleaned)
        skills = prep.extract_skills_from_text(text)
        self.assertIn("python", skills)
        self.assertIn("pytorch", skills)
        self.assertIn("docker", skills)

    def test_decision_tree_variants(self):
        texts, labels, metadata = synthesize_resume_text_corpus(num_samples=100, seed=99)
        pipeline = ResumeFeaturePipeline(max_tfidf_features=100)
        X = pipeline.fit_transform(texts, metadata)
        y = np.array(labels)

        # Variant 1: Standard Tree
        dt_std = StandardDecisionTreeModel(max_depth=6)
        dt_std.fit(X, y)
        preds_std = dt_std.predict(X[:10])
        self.assertEqual(len(preds_std), 10)

        # Variant 2: Cost-Complexity Pruned Tree
        dt_pruned = CostComplexityPrunedDecisionTreeModel()
        dt_pruned.fit_with_pruning(X[:70], y[:70], X[70:], y[70:])
        preds_pruned = dt_pruned.predict(X[:10])
        self.assertEqual(len(preds_pruned), 10)

    def test_acoustic_dsp_analysis(self):
        analyzer = AcousticSignalAnalyzer()
        metrics = analyzer.analyze_wav_file(self.audio_path)
        self.assertGreater(metrics["duration_sec"], 2.0)
        self.assertGreater(metrics["pitch_mean_hz"], 50.0)
        self.assertGreaterEqual(metrics["clarity_score"], 0.0)
        self.assertLessEqual(metrics["clarity_score"], 100.0)

    def test_speech_fluency_and_filler_words(self):
        evaluator = SpeechCommunicationEvaluator()
        transcript = "Um, in my last role, like, I actually built a, uh, distributed microservice."
        res = evaluator.evaluate_fluency(transcript, duration_sec=5.0)
        self.assertGreater(res["total_filler_words"], 2)
        self.assertIn("um", res["filler_breakdown"])
        self.assertGreater(res["wpm"], 0.0)

    def test_semantic_relevance(self):
        evaluator = SpeechCommunicationEvaluator()
        question = "How do you handle memory management in Python?"
        cand_resp = "Python uses reference counting and cyclic generational garbage collection to prevent memory leaks."
        model_ans = "Python manages memory through reference counting and generational cyclic garbage collector."
        res = evaluator.evaluate_response_relevance(
            candidate_response=cand_resp,
            question=question,
            model_benchmark_answer=model_ans,
            expected_keywords=["reference counting", "garbage collection", "memory leaks"]
        )
        self.assertGreater(res["relevance_score"], 60.0)
        self.assertGreater(res["keyword_coverage_pct"], 60.0)

    def test_personalized_question_generation(self):
        cand = generate_candidate("CAND_TEST_01", seed=50)
        job = generate_job("JOB_TEST_01", seed=100)
        engine = PersonalizedInterviewEngine()
        questions = engine.generate_personalized_questions(cand, job, max_questions=3)
        self.assertGreater(len(questions), 0)
        self.assertIsNotNone(questions[0].question_text)
        self.assertIsNotNone(questions[0].model_answer)


if __name__ == "__main__":
    unittest.main()

