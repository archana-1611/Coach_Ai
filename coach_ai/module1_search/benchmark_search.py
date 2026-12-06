"""
Module 1: Search Benchmark Suite
Runs comprehensive benchmarks across 4 input sizes (N = 10, 50, 200, 1000),
comparing Uninformed (BFS, UCS) vs Heuristic (Greedy Best-First, A*) Search.
Records expanded nodes, matching cost, execution time, and memory consumption.
"""

from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Tuple
import json
import time

from coach_ai.module1_search.agent_environment import CareerMatchingEnvironment
from coach_ai.module1_search.dataset_generator import generate_dataset
from coach_ai.module1_search.search_algorithms import (
    CareerSearchPlanner, CareerSearchHeuristics, SearchResult
)


@dataclass
class BenchmarkEntry:
    input_size: int
    algorithm: str
    nodes_expanded: int
    nodes_generated: int
    max_frontier_size: int
    matching_cost: float
    execution_time_ms: float
    peak_memory_kb: float
    goal_found: bool
    optimality_guaranteed: bool
    heuristic: str


def run_single_size_benchmark(
    input_size: int,
    base_seed: int = 100,
    max_acceptable_cost: float = 3.5
) -> List[BenchmarkEntry]:
    """
    Run all search methods for a given input size (N jobs, N candidates).
    """
    candidates, jobs = generate_dataset(
        num_candidates=max(10, input_size // 2),
        num_jobs=input_size,
        base_seed=base_seed
    )
    env = CareerMatchingEnvironment(candidates, jobs)
    planner = CareerSearchPlanner(env)

    # Test candidate: first candidate in the set
    test_cand_id = candidates[0].id
    results: List[BenchmarkEntry] = []

    # 1. BFS
    res_bfs = planner.breadth_first_search(
        candidate_id=test_cand_id,
        target_matches=1,
        max_acceptable_cost=max_acceptable_cost,
        max_expansions=input_size * 2
    )
    results.append(BenchmarkEntry(
        input_size=input_size,
        algorithm="BFS (Uninformed)",
        nodes_expanded=res_bfs.nodes_expanded,
        nodes_generated=res_bfs.nodes_generated,
        max_frontier_size=res_bfs.max_frontier_size,
        matching_cost=round(res_bfs.total_cost, 4),
        execution_time_ms=round(res_bfs.execution_time_ms, 3),
        peak_memory_kb=round(res_bfs.peak_memory_kb, 2),
        goal_found=res_bfs.goal_found,
        optimality_guaranteed=False,
        heuristic="None"
    ))

    # 2. UCS
    res_ucs = planner.uniform_cost_search(
        candidate_id=test_cand_id,
        target_matches=1,
        max_acceptable_cost=max_acceptable_cost,
        max_expansions=input_size * 2
    )
    results.append(BenchmarkEntry(
        input_size=input_size,
        algorithm="UCS (Uniform-Cost)",
        nodes_expanded=res_ucs.nodes_expanded,
        nodes_generated=res_ucs.nodes_generated,
        max_frontier_size=res_ucs.max_frontier_size,
        matching_cost=round(res_ucs.total_cost, 4),
        execution_time_ms=round(res_ucs.execution_time_ms, 3),
        peak_memory_kb=round(res_ucs.peak_memory_kb, 2),
        goal_found=res_ucs.goal_found,
        optimality_guaranteed=True,
        heuristic="None"
    ))

    # 3. Greedy Best-First Search
    res_gbfs = planner.greedy_best_first_search(
        candidate_id=test_cand_id,
        heuristic_fn=CareerSearchHeuristics.composite_admissible_heuristic,
        heuristic_name="Composite Admissible",
        target_matches=1,
        max_acceptable_cost=max_acceptable_cost,
        max_expansions=input_size * 2
    )
    results.append(BenchmarkEntry(
        input_size=input_size,
        algorithm="Greedy Best-First Search",
        nodes_expanded=res_gbfs.nodes_expanded,
        nodes_generated=res_gbfs.nodes_generated,
        max_frontier_size=res_gbfs.max_frontier_size,
        matching_cost=round(res_gbfs.total_cost, 4),
        execution_time_ms=round(res_gbfs.execution_time_ms, 3),
        peak_memory_kb=round(res_gbfs.peak_memory_kb, 2),
        goal_found=res_gbfs.goal_found,
        optimality_guaranteed=False,
        heuristic="Composite Admissible"
    ))

    # 4. A* Search (Composite Admissible Heuristic)
    res_astar = planner.a_star_search(
        candidate_id=test_cand_id,
        heuristic_fn=CareerSearchHeuristics.composite_admissible_heuristic,
        heuristic_name="Composite Admissible",
        target_matches=1,
        max_acceptable_cost=max_acceptable_cost,
        max_expansions=input_size * 2
    )
    results.append(BenchmarkEntry(
        input_size=input_size,
        algorithm="A* Search",
        nodes_expanded=res_astar.nodes_expanded,
        nodes_generated=res_astar.nodes_generated,
        max_frontier_size=res_astar.max_frontier_size,
        matching_cost=round(res_astar.total_cost, 4),
        execution_time_ms=round(res_astar.execution_time_ms, 3),
        peak_memory_kb=round(res_astar.peak_memory_kb, 2),
        goal_found=res_astar.goal_found,
        optimality_guaranteed=True,
        heuristic="Composite Admissible"
    ))

    return results


def run_full_module1_benchmarks(
    input_sizes: Tuple[int, ...] = (10, 50, 200, 1000)
) -> Dict[str, Any]:
    """
    Executes benchmark across at least 4 input sizes: 10, 50, 200, 1000.
    """
    print("=" * 70)
    print("Coach AI - Module 1: Search Planning & Heuristic Benchmark Suite")
    print(f"Testing input sizes: {input_sizes}")
    print("=" * 70)

    all_entries: List[BenchmarkEntry] = []
    for size in input_sizes:
        print(f"\n[*] Benchmarking Input Size N = {size}...")
        entries = run_single_size_benchmark(size)
        all_entries.extend(entries)
        for e in entries:
            opt_mark = "YES (Optimal)" if e.optimality_guaranteed else "No"
            print(
                f"    {e.algorithm:<26} | Cost: {e.matching_cost:6.2f} | "
                f"Nodes: {e.nodes_expanded:4d} | Time: {e.execution_time_ms:6.2f}ms | "
                f"Mem: {e.peak_memory_kb:6.1f}KB | Optimal: {opt_mark}"
            )

    return {
        "input_sizes": list(input_sizes),
        "results": [asdict(e) for e in all_entries]
    }


if __name__ == "__main__":
    benchmark_report = run_full_module1_benchmarks()

