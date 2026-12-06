"""
Module 1: Intelligent Career Agent Architecture and Search Planning
"""

from coach_ai.module1_search.agent_environment import (
    CandidateProfile, JobDescription, SearchState, SearchAction,
    PEASFramework, CareerMatchingEnvironment
)
from coach_ai.module1_search.dataset_generator import (
    generate_candidate, generate_job, generate_dataset,
    save_dataset_to_json, load_dataset_from_json
)
from coach_ai.module1_search.search_algorithms import (
    CareerSearchPlanner, CareerSearchHeuristics, SearchResult, SearchNode
)
from coach_ai.module1_search.benchmark_search import (
    run_single_size_benchmark, run_full_module1_benchmarks, BenchmarkEntry
)
from coach_ai.module1_search.search_comparator import SearchQualityComparator

