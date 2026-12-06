"""
Unit tests for Module 2: Knowledge Representation, FOL Inference, and CSP Matching
"""

import unittest
from coach_ai.module2_reasoning.fol_engine import (
    Predicate, Clause, Variable, Constant, Substitution, unify
)
from coach_ai.module2_reasoning.forward_chaining import ForwardChainingEngine
from coach_ai.module2_reasoning.backward_chaining import BackwardChainingEngine
from coach_ai.module2_reasoning.knowledge_base import get_career_domain_facts, get_career_logical_rules
from coach_ai.module2_reasoning.csp_matcher import CSPCareerMatcher, SkillMatchingConstraints
from coach_ai.module2_reasoning.test_cases import get_inference_test_cases


class TestModule2Reasoning(unittest.TestCase):

    def setUp(self):
        self.rules = get_career_logical_rules()
        self.facts = get_career_domain_facts()
        self.test_cases = get_inference_test_cases()

    def test_domain_facts_and_rules_counts(self):
        # Requirements: At least 20 career domain facts and at least 10 logical rules
        self.assertGreaterEqual(len(self.facts), 20)
        self.assertGreaterEqual(len(self.rules), 10)

    def test_unification_algorithm(self):
        x = Variable("x")
        y = Variable("y")
        c = Constant("python")
        
        p1 = Predicate("HasSkill", [x, c])
        p2 = Predicate("HasSkill", ["alice", y])
        
        subst = unify(p1, p2)
        self.assertIsNotNone(subst)
        self.assertEqual(subst.apply_term(x).name, "alice")
        self.assertEqual(subst.apply_term(y).name, "python")

    def test_forward_chaining_ideal_candidate(self):
        tc1 = self.test_cases[0]  # Alice - Ideal Senior AI Engineer
        engine = ForwardChainingEngine(self.rules, self.facts + tc1.facts)
        derived = engine.infer_all()
        derived_strs = {str(f) for f in derived}
        self.assertIn("QualifiedAIEngineer(Alice)", derived_strs)
        self.assertIn("EligibleForSeniorRole(Alice)", derived_strs)
        self.assertIn("RecommendSeniorAIInterview(Alice)", derived_strs)

    def test_backward_chaining_proof(self):
        tc1 = self.test_cases[0]
        engine = BackwardChainingEngine(self.rules, self.facts + tc1.facts)
        success, _, proof_tree = engine.prove(tc1.backward_query)
        self.assertTrue(success)
        self.assertIn("RecommendSeniorAIInterview", str(proof_tree.goal))

    def test_csp_all_test_cases(self):
        # Verify ground truth across all 12 test cases
        for tc in self.test_cases:
            matcher = CSPCareerMatcher([tc.csp_candidate], [tc.target_csp_job])
            unary_passed, _ = matcher.evaluate_unary_constraints(
                tc.csp_candidate.id, tc.target_csp_job.id
            )
            self.assertEqual(
                unary_passed,
                tc.expected_csp_match,
                f"Failed for test case {tc.test_id}: {tc.scenario_title}"
            )

    def test_csp_ac3_and_backtracking(self):
        # Test CSP multi-role assignment with AC-3 and Backtracking
        cands = [tc.csp_candidate for tc in self.test_cases[:3]]
        jobs = [tc.target_csp_job for tc in self.test_cases[:3]]
        matcher = CSPCareerMatcher(cands, jobs)
        ac3_valid = matcher.run_ac3()
        # AC-3 should execute without unhandled exceptions
        self.assertIsInstance(ac3_valid, bool)


if __name__ == "__main__":
    unittest.main()

