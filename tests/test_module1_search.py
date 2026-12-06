"""
Unit tests for Module 1: Search Planning & A* Matching
"""

import unittest
from coach_ai.module1_search.agent_environment import (
    CareerMatchingEnvironment, CandidateProfile, JobDescription, SearchState
)
from coach_ai.module1_search.dataset_generator import generate_dataset
from coach_ai.module1_search.search_algorithms import (
    CareerSearchPlanner, CareerSearchHeuristics
)


class TestModule1Search(unittest.TestCase):

    def setUp(self):
        self.candidates, self.jobs = generate_dataset(num_candidates=15, num_jobs=30, base_seed=123)
        self.env = CareerMatchingEnvironment(self.candidates, self.jobs)
        self.planner = CareerSearchPlanner(self.env)
        self.test_cand_id = self.candidates[0].id

    def test_dataset_generation(self):
        self.assertEqual(len(self.candidates), 15)
        self.assertEqual(len(self.jobs), 30)
        c0 = self.candidates[0]
        self.assertTrue(len(c0.skills) > 0)
        self.assertIn(c0.domain, ["Software_Engineering", "Data_Science_AI", "Cloud_DevOps", "Cybersecurity", "Product_Management"])

    def test_matching_cost_non_negative(self):
        cand = self.candidates[0]
        job = self.jobs[0]
        cost = self.env.calculate_matching_cost(cand, job)
        self.assertGreaterEqual(cost, 0.0)
        self.assertLessEqual(cost, 10.0)

    def test_heuristic_admissibility(self):
        state = SearchState(
            candidate_id=self.test_cand_id,
            current_job_id=None,
            matched_jobs=(),
            accumulated_cost=0.0,
            remaining_budget_steps=5
        )
        h_val = CareerSearchHeuristics.composite_admissible_heuristic(state, self.env)
        self.assertGreaterEqual(h_val, 0.0)

    def test_bfs_search(self):
        res = self.planner.breadth_first_search(self.test_cand_id, max_acceptable_cost=3.5)
        self.assertTrue(res.goal_found)
        self.assertGreater(res.nodes_expanded, 0)
        self.assertLessEqual(res.total_cost, 3.5)

    def test_ucs_search(self):
        res = self.planner.uniform_cost_search(self.test_cand_id, max_acceptable_cost=3.5)
        self.assertTrue(res.goal_found)
        self.assertTrue(res.optimality_guaranteed)

    def test_astar_search(self):
        res = self.planner.a_star_search(self.test_cand_id, max_acceptable_cost=3.5)
        self.assertTrue(res.goal_found)
        self.assertTrue(res.optimality_guaranteed)
        self.assertLessEqual(res.total_cost, 3.5)

    def test_gbfs_search(self):
        res = self.planner.greedy_best_first_search(self.test_cand_id, max_acceptable_cost=3.5)
        self.assertTrue(res.goal_found)


if __name__ == "__main__":
    unittest.main()

