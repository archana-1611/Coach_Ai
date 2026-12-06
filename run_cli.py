"""
Coach AI - Unified Command Line Interface (CLI)
Provides an interactive or batch command-line runner for all modules:
- Module 1: Intelligent Search Planning & A* Matching
- Module 2: Knowledge Representation, FOL Inference & CSP Matching
- Module 3: ML Resume Classification, Speech Evaluation & Scalability
"""

import sys
import argparse
from coach_ai.module1_search.benchmark_search import run_full_module1_benchmarks
from coach_ai.module1_search.search_comparator import SearchQualityComparator
from coach_ai.module2_reasoning.evaluate_reasoning import ReasoningEvaluationSuite
from coach_ai.module3_ml_speech.train_classifier import train_and_evaluate_resume_models
from coach_ai.module3_ml_speech.scalability_tests import run_scalability_benchmark
from coach_ai.module3_ml_speech.speech_evaluator import SpeechCommunicationEvaluator, AcousticSignalAnalyzer
from coach_ai.module3_ml_speech.interview_engine import PersonalizedInterviewEngine
from coach_ai.module1_search.dataset_generator import generate_candidate, generate_job


def demo_module1():
    print("\n" + "=" * 70)
    print("RUNNING MODULE 1: SEARCH PLANNING & A* JOB ROLE MATCHING")
    print("=" * 70)
    results = run_full_module1_benchmarks(input_sizes=(10, 50, 200, 1000))
    table = SearchQualityComparator.format_markdown_table(results["results"])
    print("\nSummary Comparison Table:")
    print(table)


def demo_module2():
    print("\n" + "=" * 70)
    print("RUNNING MODULE 2: KNOWLEDGE BASE, FOL INFERENCE & CSP MATCHING")
    print("=" * 70)
    evaluator = ReasoningEvaluationSuite()
    evaluator.run_full_evaluation()


def demo_module3_ml():
    print("\n" + "=" * 70)
    print("RUNNING MODULE 3: DECISION TREE RESUME CLASSIFICATION")
    print("=" * 70)
    train_and_evaluate_resume_models(num_samples=600)


def demo_module3_speech():
    print("\n" + "=" * 70)
    print("RUNNING MODULE 3: SPEECH EVALUATION & MOCK INTERVIEW INTELLIGENCE")
    print("=" * 70)
    # Generate test candidate and job
    cand = generate_candidate("CAND_DEMO_01", seed=42)
    job = generate_job("JOB_DEMO_01", seed=100)
    print(f"Candidate: {cand.name} ({cand.seniority_level} in {cand.domain})")
    print(f"Target Job: {job.title} in {job.location}")

    engine = PersonalizedInterviewEngine()
    questions = engine.generate_personalized_questions(cand, job, max_questions=2)
    print(f"\nGenerated {len(questions)} Personalized Interview Questions:")
    for q in questions:
        print(f"\n[{q.category}] {q.question_text}")
        print(f"Rationale: {q.rationale}")

    # Audio synthesis and evaluation (approx 37 words spoken over 15.0s yields ~148 WPM optimal pacing)
    audio_path = "coach_ai/data/sample_audio/demo_speech.wav"
    AcousticSignalAnalyzer.generate_synthetic_speech_wav(audio_path, duration_sec=15.0, has_pauses=True)
    sample_answer = (
        "In my previous role, I was responsible for designing and deploying microservices using Python and Docker. "
        "Um, I implemented a distributed caching strategy with Redis, like, improving throughput by 45%. "
        "As a result, our latency dropped below 50 milliseconds."
    )
    print(f"\nEvaluating Spoken Answer:\n\"{sample_answer}\"")
    result = engine.evaluate_candidate_answer(questions[0], sample_answer, wav_audio_path=audio_path)

    print("\n" + "-" * 50)
    print(f"Overall Interview Score: {result['overall_score']} / 100 ({result['performance_tier']})")
    print(f"Speech Pacing:          {result['fluency_analysis']['wpm']} WPM ({result['fluency_analysis']['pacing_feedback']})")
    print(f"Filler Words:           {result['fluency_analysis']['total_filler_words']} detected: {result['fluency_analysis']['filler_breakdown']}")
    print(f"Acoustic Clarity:       {result['acoustic_analysis']['clarity_score']} / 100 (Pitch F0: {result['acoustic_analysis']['pitch_mean_hz']} Hz)")
    print(f"Technical Relevance:    {result['relevance_analysis']['relevance_score']} / 100 (STAR detected: {result['relevance_analysis']['star_structure_detected']})")
    print("Coaching Tips:")
    for tip in result['coaching_tips']:
        print(f"  • {tip}")
    print("-" * 50)


def demo_module3_scalability():
    print("\n" + "=" * 70)
    print("RUNNING MODULE 3: SCALABILITY & STRESS TESTING (1x, 10x, 100x)")
    print("=" * 70)
    run_scalability_benchmark()


def main():
    parser = argparse.ArgumentParser(description="Coach AI Master CLI")
    parser.add_argument("--module", choices=["1", "2", "3ml", "3speech", "scale", "all"], default="all",
                        help="Select module to run (1, 2, 3ml, 3speech, scale, all)")
    args = parser.parse_args()

    if args.module == "1":
        demo_module1()
    elif args.module == "2":
        demo_module2()
    elif args.module == "3ml":
        demo_module3_ml()
    elif args.module == "3speech":
        demo_module3_speech()
    elif args.module == "scale":
        demo_module3_scalability()
    elif args.module == "all":
        demo_module1()
        demo_module2()
        demo_module3_ml()
        demo_module3_speech()
        print("\n" + "=" * 70)
        print("ALL COACH AI MODULE DEMONSTRATIONS COMPLETED SUCCESSFULLY!")
        print("=" * 70)


if __name__ == "__main__":
    main()
