"""
Module 1: Search Planning & Heuristic Matcher
Implements Uninformed (BFS, UCS) and Heuristic Search (Greedy Best-First, A*)
with mathematically admissible heuristics and detailed performance instrumentation.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple, Set, Callable
import heapq
import time
import tracemalloc
from collections import deque

from coach_ai.module1_search.agent_environment import (
    CandidateProfile, JobDescription, SearchState, SearchAction, CareerMatchingEnvironment
)


@dataclass(order=True)
class SearchNode:
    priority: float
    path_cost: float = field(compare=False)
    heuristic_cost: float = field(compare=False)
    depth: int = field(compare=False)
    state: SearchState = field(compare=False)
    action: Optional[SearchAction] = field(default=None, compare=False)
    parent: Optional['SearchNode'] = field(default=None, compare=False)
    tie_breaker: int = field(default=0)


@dataclass
class SearchResult:
    algorithm_name: str
    goal_found: bool
    solution_path: List[SearchAction]
    matched_job_ids: List[str]
    total_cost: float
    nodes_expanded: int
    nodes_generated: int
    max_frontier_size: int
    execution_time_ms: float
    peak_memory_kb: float
    optimality_guaranteed: bool
    heuristic_used: Optional[str] = None


class CareerSearchHeuristics:
    """
    Mathematical Heuristics for A* and Greedy Best-First Search.
    
    Proof of Admissibility for h_admissible(n):
      Let h*(n) be the true minimum cost to reach an acceptable goal job.
      The minimal possible step cost in our environment is bounded below by
      the minimum skill deficit achievable across remaining unvisited jobs.
      Since h(n) computes the optimistic lower-bound on missing skills and experience
      discounted by the best candidate job in the catalog, h(n) <= h*(n).
      Hence, h is admissible, ensuring A* returns an optimal matching pathway.
    """

    @staticmethod
    def zero_heuristic(node_state: SearchState, env: CareerMatchingEnvironment) -> float:
        """Trivial h(n) = 0, reducing A* to Uniform-Cost Search."""
        return 0.0

    @staticmethod
    def skill_gap_heuristic(node_state: SearchState, env: CareerMatchingEnvironment) -> float:
        """
        Admissible Heuristic: Minimum skill gap among all unexamined jobs in candidate's domain.
        h(n) <= true remaining matching cost.
        """
        candidate = env.get_candidate(node_state.candidate_id)
        if not candidate:
            return 0.0

        cand_skills = set(s.lower() for s in candidate.skills)
        matched_jobs = set(node_state.matched_jobs)

        relevant_jobs = env.jobs_by_domain.get(candidate.domain, list(env.jobs.values()))
        available_jobs = [j for j in relevant_jobs if j.id not in matched_jobs]
        if not available_jobs:
            return 0.0

        min_gap = float('inf')
        for job in available_jobs:
            req_skills = set(s.lower() for s in job.required_skills)
            missing = len(req_skills - cand_skills)
            gap_cost = 4.0 * (missing / max(1, len(req_skills)))
            if gap_cost < min_gap:
                min_gap = gap_cost
                if min_gap == 0.0:
                    break

        return min_gap if min_gap != float('inf') else 0.0

    @staticmethod
    def composite_admissible_heuristic(node_state: SearchState, env: CareerMatchingEnvironment) -> float:
        """
        Composite Admissible Heuristic:
        Considers minimum combined lower bound of (Skill Deficit + Experience Deficit + Degree Gap).
        Strictly monotonic and admissible.
        """
        candidate = env.get_candidate(node_state.candidate_id)
        if not candidate:
            return 0.0

        cand_skills = set(s.lower() for s in candidate.skills)
        matched_jobs = set(node_state.matched_jobs)

        relevant_jobs = env.jobs_by_domain.get(candidate.domain, list(env.jobs.values()))
        available_jobs = [j for j in relevant_jobs if j.id not in matched_jobs]
        if not available_jobs:
            return 0.0

        min_lower_bound = float('inf')
        for job in available_jobs:
            # Optimistic skill deficit
            req_skills = set(s.lower() for s in job.required_skills)
            missing = len(req_skills - cand_skills)
            h_skill = 4.0 * (missing / max(1, len(req_skills)))

            # Optimistic experience deficit
            exp_gap = max(0.0, job.min_experience - candidate.years_experience)
            h_exp = 2.5 * min(1.0, exp_gap / 5.0)

            # Optimistic degree gap
            deg_gap = max(0, job.min_degree_tier - candidate.degree_tier)
            h_deg = 1.5 * min(1.0, deg_gap / 3.0)

            total_h = h_skill + h_exp + h_deg
            if total_h < min_lower_bound:
                min_lower_bound = total_h
                if min_lower_bound == 0.0:
                    break

        return min_lower_bound if min_lower_bound != float('inf') else 0.0


class CareerSearchPlanner:
    """
    Search Planning Engine providing BFS, UCS, Greedy Best-First, and A* Search.
    """

    def __init__(self, env: CareerMatchingEnvironment):
        self.env = env

    def _reconstruct_path(self, node: SearchNode) -> Tuple[List[SearchAction], List[str]]:
        path: List[SearchAction] = []
        jobs: List[str] = []
        curr = node
        while curr and curr.action:
            path.append(curr.action)
            if curr.action.target_job_id:
                jobs.append(curr.action.target_job_id)
            curr = curr.parent
        path.reverse()
        jobs.reverse()
        return path, jobs

    def breadth_first_search(
        self,
        candidate_id: str,
        target_matches: int = 1,
        max_acceptable_cost: float = 3.0,
        max_expansions: int = 5000
    ) -> SearchResult:
        """Uninformed Search: Breadth-First Search (BFS)."""
        tracemalloc.start()
        start_time = time.perf_counter()

        initial_state = SearchState(
            candidate_id=candidate_id,
            current_job_id=None,
            matched_jobs=(),
            accumulated_cost=0.0,
            remaining_budget_steps=10
        )
        initial_node = SearchNode(
            priority=0,
            path_cost=0.0,
            heuristic_cost=0.0,
            depth=0,
            state=initial_state
        )

        queue = deque([initial_node])
        explored: Set[SearchState] = set()
        nodes_expanded = 0
        nodes_generated = 1
        max_frontier = 1

        goal_node: Optional[SearchNode] = None

        while queue and nodes_expanded < max_expansions:
            max_frontier = max(max_frontier, len(queue))
            node = queue.popleft()
            nodes_expanded += 1

            if self.env.is_goal_state(node.state, target_matches, max_acceptable_cost):
                goal_node = node
                break

            explored.add(node.state)

            actions = self.env.get_applicable_actions(node.state)
            for action in actions:
                next_state = self.env.transition(node.state, action)
                if next_state not in explored:
                    child = SearchNode(
                        priority=node.depth + 1,
                        path_cost=node.path_cost + action.cost,
                        heuristic_cost=0.0,
                        depth=node.depth + 1,
                        state=next_state,
                        action=action,
                        parent=node
                    )
                    nodes_generated += 1
                    queue.append(child)

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        _, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        if goal_node:
            sol_path, matched = self._reconstruct_path(goal_node)
            return SearchResult(
                algorithm_name="Breadth-First Search (BFS)",
                goal_found=True,
                solution_path=sol_path,
                matched_job_ids=matched,
                total_cost=goal_node.path_cost,
                nodes_expanded=nodes_expanded,
                nodes_generated=nodes_generated,
                max_frontier_size=max_frontier,
                execution_time_ms=elapsed_ms,
                peak_memory_kb=peak_mem / 1024.0,
                optimality_guaranteed=False,
                heuristic_used=None
            )

        return SearchResult(
            algorithm_name="Breadth-First Search (BFS)",
            goal_found=False,
            solution_path=[],
            matched_job_ids=[],
            total_cost=float('inf'),
            nodes_expanded=nodes_expanded,
            nodes_generated=nodes_generated,
            max_frontier_size=max_frontier,
            execution_time_ms=elapsed_ms,
            peak_memory_kb=peak_mem / 1024.0,
            optimality_guaranteed=False
        )

    def uniform_cost_search(
        self,
        candidate_id: str,
        target_matches: int = 1,
        max_acceptable_cost: float = 3.0,
        max_expansions: int = 5000
    ) -> SearchResult:
        """Uninformed Search: Uniform-Cost Search (UCS / Dijkstra)."""
        tracemalloc.start()
        start_time = time.perf_counter()

        initial_state = SearchState(
            candidate_id=candidate_id,
            current_job_id=None,
            matched_jobs=(),
            accumulated_cost=0.0,
            remaining_budget_steps=10
        )
        tie = 0
        initial_node = SearchNode(
            priority=0.0,
            path_cost=0.0,
            heuristic_cost=0.0,
            depth=0,
            state=initial_state,
            tie_breaker=tie
        )

        frontier = [initial_node]
        heapq.heapify(frontier)
        cost_so_far: Dict[SearchState, float] = {initial_state: 0.0}
        nodes_expanded = 0
        nodes_generated = 1
        max_frontier = 1
        goal_node: Optional[SearchNode] = None

        while frontier and nodes_expanded < max_expansions:
            max_frontier = max(max_frontier, len(frontier))
            node = heapq.heappop(frontier)
            nodes_expanded += 1

            if self.env.is_goal_state(node.state, target_matches, max_acceptable_cost):
                goal_node = node
                break

            for action in self.env.get_applicable_actions(node.state):
                next_state = self.env.transition(node.state, action)
                new_cost = node.path_cost + action.cost
                if next_state not in cost_so_far or new_cost < cost_so_far[next_state]:
                    cost_so_far[next_state] = new_cost
                    tie += 1
                    child = SearchNode(
                        priority=new_cost,
                        path_cost=new_cost,
                        heuristic_cost=0.0,
                        depth=node.depth + 1,
                        state=next_state,
                        action=action,
                        parent=node,
                        tie_breaker=tie
                    )
                    nodes_generated += 1
                    heapq.heappush(frontier, child)

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        _, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        if goal_node:
            sol_path, matched = self._reconstruct_path(goal_node)
            return SearchResult(
                algorithm_name="Uniform-Cost Search (UCS)",
                goal_found=True,
                solution_path=sol_path,
                matched_job_ids=matched,
                total_cost=goal_node.path_cost,
                nodes_expanded=nodes_expanded,
                nodes_generated=nodes_generated,
                max_frontier_size=max_frontier,
                execution_time_ms=elapsed_ms,
                peak_memory_kb=peak_mem / 1024.0,
                optimality_guaranteed=True,
                heuristic_used=None
            )

        return SearchResult(
            algorithm_name="Uniform-Cost Search (UCS)",
            goal_found=False,
            solution_path=[],
            matched_job_ids=[],
            total_cost=float('inf'),
            nodes_expanded=nodes_expanded,
            nodes_generated=nodes_generated,
            max_frontier_size=max_frontier,
            execution_time_ms=elapsed_ms,
            peak_memory_kb=peak_mem / 1024.0,
            optimality_guaranteed=True
        )

    def greedy_best_first_search(
        self,
        candidate_id: str,
        heuristic_fn: Optional[Callable[[SearchState, CareerMatchingEnvironment], float]] = None,
        heuristic_name: str = "Composite Admissible",
        target_matches: int = 1,
        max_acceptable_cost: float = 3.0,
        max_expansions: int = 5000
    ) -> SearchResult:
        """Heuristic Search: Greedy Best-First Search (GBFS, f(n) = h(n))."""
        if heuristic_fn is None:
            heuristic_fn = CareerSearchHeuristics.composite_admissible_heuristic

        tracemalloc.start()
        start_time = time.perf_counter()

        initial_state = SearchState(
            candidate_id=candidate_id,
            current_job_id=None,
            matched_jobs=(),
            accumulated_cost=0.0,
            remaining_budget_steps=10
        )
        h0 = heuristic_fn(initial_state, self.env)
        tie = 0
        initial_node = SearchNode(
            priority=h0,
            path_cost=0.0,
            heuristic_cost=h0,
            depth=0,
            state=initial_state,
            tie_breaker=tie
        )

        frontier = [initial_node]
        heapq.heapify(frontier)
        visited: Set[SearchState] = set()
        nodes_expanded = 0
        nodes_generated = 1
        max_frontier = 1
        goal_node: Optional[SearchNode] = None

        while frontier and nodes_expanded < max_expansions:
            max_frontier = max(max_frontier, len(frontier))
            node = heapq.heappop(frontier)
            nodes_expanded += 1

            if self.env.is_goal_state(node.state, target_matches, max_acceptable_cost):
                goal_node = node
                break

            visited.add(node.state)

            for action in self.env.get_applicable_actions(node.state):
                next_state = self.env.transition(node.state, action)
                if next_state not in visited:
                    h_val = heuristic_fn(next_state, self.env)
                    tie += 1
                    child = SearchNode(
                        priority=h_val,
                        path_cost=node.path_cost + action.cost,
                        heuristic_cost=h_val,
                        depth=node.depth + 1,
                        state=next_state,
                        action=action,
                        parent=node,
                        tie_breaker=tie
                    )
                    nodes_generated += 1
                    heapq.heappush(frontier, child)

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        _, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        if goal_node:
            sol_path, matched = self._reconstruct_path(goal_node)
            return SearchResult(
                algorithm_name="Greedy Best-First Search",
                goal_found=True,
                solution_path=sol_path,
                matched_job_ids=matched,
                total_cost=goal_node.path_cost,
                nodes_expanded=nodes_expanded,
                nodes_generated=nodes_generated,
                max_frontier_size=max_frontier,
                execution_time_ms=elapsed_ms,
                peak_memory_kb=peak_mem / 1024.0,
                optimality_guaranteed=False,
                heuristic_used=heuristic_name
            )

        return SearchResult(
            algorithm_name="Greedy Best-First Search",
            goal_found=False,
            solution_path=[],
            matched_job_ids=[],
            total_cost=float('inf'),
            nodes_expanded=nodes_expanded,
            nodes_generated=nodes_generated,
            max_frontier_size=max_frontier,
            execution_time_ms=elapsed_ms,
            peak_memory_kb=peak_mem / 1024.0,
            optimality_guaranteed=False,
            heuristic_used=heuristic_name
        )

    def a_star_search(
        self,
        candidate_id: str,
        heuristic_fn: Optional[Callable[[SearchState, CareerMatchingEnvironment], float]] = None,
        heuristic_name: str = "Composite Admissible",
        target_matches: int = 1,
        max_acceptable_cost: float = 3.0,
        max_expansions: int = 5000
    ) -> SearchResult:
        """
        Heuristic Search: A* Search (f(n) = g(n) + h(n)).
        Guaranteed to find optimal path when h(n) is admissible and consistent.
        """
        if heuristic_fn is None:
            heuristic_fn = CareerSearchHeuristics.composite_admissible_heuristic

        tracemalloc.start()
        start_time = time.perf_counter()

        initial_state = SearchState(
            candidate_id=candidate_id,
            current_job_id=None,
            matched_jobs=(),
            accumulated_cost=0.0,
            remaining_budget_steps=10
        )
        h0 = heuristic_fn(initial_state, self.env)
        tie = 0
        initial_node = SearchNode(
            priority=0.0 + h0,
            path_cost=0.0,
            heuristic_cost=h0,
            depth=0,
            state=initial_state,
            tie_breaker=tie
        )

        frontier = [initial_node]
        heapq.heapify(frontier)
        cost_so_far: Dict[SearchState, float] = {initial_state: 0.0}
        nodes_expanded = 0
        nodes_generated = 1
        max_frontier = 1
        goal_node: Optional[SearchNode] = None

        while frontier and nodes_expanded < max_expansions:
            max_frontier = max(max_frontier, len(frontier))
            node = heapq.heappop(frontier)
            nodes_expanded += 1

            if self.env.is_goal_state(node.state, target_matches, max_acceptable_cost):
                goal_node = node
                break

            for action in self.env.get_applicable_actions(node.state):
                next_state = self.env.transition(node.state, action)
                new_g = node.path_cost + action.cost

                if next_state not in cost_so_far or new_g < cost_so_far[next_state]:
                    cost_so_far[next_state] = new_g
                    h_val = heuristic_fn(next_state, self.env)
                    f_val = new_g + h_val
                    tie += 1
                    child = SearchNode(
                        priority=f_val,
                        path_cost=new_g,
                        heuristic_cost=h_val,
                        depth=node.depth + 1,
                        state=next_state,
                        action=action,
                        parent=node,
                        tie_breaker=tie
                    )
                    nodes_generated += 1
                    heapq.heappush(frontier, child)

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        _, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        if goal_node:
            sol_path, matched = self._reconstruct_path(goal_node)
            return SearchResult(
                algorithm_name="A* Search",
                goal_found=True,
                solution_path=sol_path,
                matched_job_ids=matched,
                total_cost=goal_node.path_cost,
                nodes_expanded=nodes_expanded,
                nodes_generated=nodes_generated,
                max_frontier_size=max_frontier,
                execution_time_ms=elapsed_ms,
                peak_memory_kb=peak_mem / 1024.0,
                optimality_guaranteed=True,
                heuristic_used=heuristic_name
            )

        return SearchResult(
            algorithm_name="A* Search",
            goal_found=False,
            solution_path=[],
            matched_job_ids=[],
            total_cost=float('inf'),
            nodes_expanded=nodes_expanded,
            nodes_generated=nodes_generated,
            max_frontier_size=max_frontier,
            execution_time_ms=elapsed_ms,
            peak_memory_kb=peak_mem / 1024.0,
            optimality_guaranteed=True,
            heuristic_used=heuristic_name
        )

