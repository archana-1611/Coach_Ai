"""
Module 3: Scalability & Stress Testing Suite
Executes 1x, 10x, and 100x workload stress benchmarks across the integrated
Coach AI engine (NLP classification, Speech evaluation, and Interview scoring).
Measures latency, throughput, memory footprint, and failure rates.
"""

import time
import json
import os
import tracemalloc
import numpy as np
from typing import List, Dict, Any, Tuple

from coach_ai.module1_search.dataset_generator import generate_dataset
from coach_ai.module3_ml_speech.speech_evaluator import (
    SpeechCommunicationEvaluator, AcousticSignalAnalyzer
)
from coach_ai.module3_ml_speech.interview_engine import PersonalizedInterviewEngine
from coach_ai.module3_ml_speech.nlp_pipeline import ResumeFeaturePipeline
from coach_ai.module3_ml_speech.resume_classifier import StandardDecisionTreeModel


def run_scalability_benchmark(
    scales: Dict[str, int] = None,
    save_path: str = "coach_ai/data/scalability_results.json"
) -> Dict[str, Any]:
    if scales is None:
        scales = {
            "1x": 10,
            "10x": 100,
            "100x": 1000
        }

    print("=" * 70)
    print("Coach AI - Module 3: Scalability & Stress Benchmark (1x, 10x, 100x)")
    print(f"Workload configurations: {scales}")
    print("=" * 70)

    # Initialize components
    speech_evaluator = SpeechCommunicationEvaluator()
    interview_engine = PersonalizedInterviewEngine()
    
    # Generate test corpus
    max_count = max(scales.values())
    candidates, jobs = generate_dataset(num_candidates=max_count, num_jobs=max_count, base_seed=777)

    # Generate synthetic WAV for acoustic audio profiling
    audio_dir = "coach_ai/data/sample_audio"
    os.makedirs(audio_dir, exist_ok=True)
    sample_wav = os.path.join(audio_dir, "benchmark_sample.wav")
    AcousticSignalAnalyzer.generate_synthetic_speech_wav(sample_wav, duration_sec=3.5, has_pauses=True)

    sample_transcript = (
        "In my previous role, I was responsible for designing and deploying microservices using Python and Docker. "
        "I implemented a distributed caching strategy with Redis that improved throughput by 45%. "
        "As a result, our latency dropped below 50 milliseconds."
    )
    sample_model_answer = (
        "Designed and deployed scalable microservices using Python, Docker, and Redis caching. "
        "Optimized throughput and reduced latency below 50ms with distributed architectural patterns."
    )
    sample_keywords = ["python", "docker", "redis", "microservices", "latency", "throughput"]

    benchmark_records: List[Dict[str, Any]] = []

    for scale_name, count in scales.items():
        print(f"\n[*] Executing {scale_name} Workload ({count} evaluations)...")
        tracemalloc.start()
        start_wall = time.perf_counter()

        latencies_ms = []
        errors = 0

        for i in range(count):
            t0 = time.perf_counter()
            cand = candidates[i % len(candidates)]
            job = jobs[i % len(jobs)]

            try:
                # 1. Generate interview questions tailored to profile
                questions = interview_engine.generate_personalized_questions(cand, job, max_questions=2)
                
                # 2. Evaluate candidate response (Speech DSP + Fluency + Relevance)
                eval_res = speech_evaluator.evaluate_interview_performance(
                    candidate_response=sample_transcript,
                    question=questions[0].question_text if questions else "Tell me about your technical projects",
                    model_benchmark_answer=sample_model_answer,
                    expected_keywords=sample_keywords,
                    wav_audio_path=sample_wav
                )
            except Exception as e:
                errors += 1

            t_elapsed = (time.perf_counter() - t0) * 1000.0
            latencies_ms.append(t_elapsed)

        total_wall_sec = time.perf_counter() - start_wall
        _, peak_mem_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        latencies_np = np.array(latencies_ms)
        mean_lat = float(np.mean(latencies_np))
        p50_lat = float(np.percentile(latencies_np, 50))
        p95_lat = float(np.percentile(latencies_np, 95))
        throughput = count / max(0.001, total_wall_sec)
        peak_mem_mb = peak_mem_bytes / (1024.0 * 1024.0)
        error_rate_pct = (errors / count) * 100.0

        record = {
            "scale": scale_name,
            "items_processed": count,
            "total_time_sec": round(total_wall_sec, 3),
            "throughput_items_per_sec": round(throughput, 2),
            "mean_latency_ms": round(mean_lat, 2),
            "p50_latency_ms": round(p50_lat, 2),
            "p95_latency_ms": round(p95_lat, 2),
            "peak_memory_mb": round(peak_mem_mb, 2),
            "error_rate_pct": round(error_rate_pct, 2)
        }
        benchmark_records.append(record)

        print(
            f"    -> Total Time: {total_wall_sec:.2f}s | "
            f"Throughput: {throughput:.1f} evals/sec | "
            f"Mean Latency: {mean_lat:.2f}ms | "
            f"P95: {p95_lat:.2f}ms | "
            f"Peak RAM: {peak_mem_mb:.2f}MB | "
            f"Errors: {errors}"
        )

    output_data = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "benchmarks": benchmark_records
    }

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)

    print(f"\n[+] Scalability benchmark results successfully saved to {save_path}")
    return output_data


if __name__ == "__main__":
    run_scalability_benchmark()

