"""
Module 2: Reasoning Evaluation & Metrics Suite
Measures Rule Coverage, Logical Consistency, and Matching Accuracy
across Forward Chaining, Backward Chaining, and CSP Matching test scenarios.
"""

from typing import List, Dict, Any, Tuple
from coach_ai.module2_reasoning.knowledge_base import get_career_domain_facts, get_career_logical_rules
from coach_ai.module2_reasoning.forward_chaining import ForwardChainingEngine
from coach_ai.module2_reasoning.backward_chaining import BackwardChainingEngine
from coach_ai.module2_reasoning.csp_matcher import CSPCareerMatcher
from coach_ai.module2_reasoning.test_cases import get_inference_test_cases, InferenceTestCase


class ReasoningEvaluationSuite:
    """
    Evaluator reporting Rule Coverage, Logical Consistency, and Ground-Truth Accuracy.
    """

    def __init__(self):
        self.rules = get_career_logical_rules()
        self.domain_facts = get_career_domain_facts()
        self.test_cases = get_inference_test_cases()

    def run_full_evaluation(self) -> Dict[str, Any]:
        fired_rules = set()
        total_rules = len(self.rules)
        forward_correct = 0
        backward_correct = 0
        csp_correct = 0
        contradiction_count = 0
        test_reports: List[Dict[str, Any]] = []

        print("=" * 70)
        print("Coach AI - Module 2: Logical Reasoning & Knowledge Base Evaluation")
        print("=" * 70)

        for tc in self.test_cases:
            # 1. Forward Chaining Test
            fc_engine = ForwardChainingEngine(self.rules, self.domain_facts + tc.facts)
            derived_facts = fc_engine.infer_all()
            derived_strings = {str(f) for f in derived_facts}

            for step in fc_engine.derivation_history:
                fired_rules.add(step.rule_name)

            fc_passed = all(exp in derived_strings for exp in tc.expected_forward_conclusions)
            if fc_passed:
                forward_correct += 1

            # Logical Consistency Check: look for conflicting predicates
            # e.g., Qualified(X) and Disqualified(X)
            cand_id = tc.csp_candidate.id
            if f"QualifiedAIEngineer({cand_id})" in derived_strings and f"NeedsPrerequisiteTraining({cand_id}, Python)" in derived_strings:
                # If someone has lack of python but is qualified AI, that's an inconsistency!
                contradiction_count += 1

            # 2. Backward Chaining Test
            bc_engine = BackwardChainingEngine(self.rules, self.domain_facts + tc.facts)
            bc_success, _, proof_tree = bc_engine.prove(tc.backward_query)
            bc_passed = (bc_success == tc.expected_backward_success)
            if bc_passed:
                backward_correct += 1

            # 3. CSP Matching Test
            csp_matcher = CSPCareerMatcher([tc.csp_candidate], [tc.target_csp_job])
            unary_passed, constraint_checks = csp_matcher.evaluate_unary_constraints(
                tc.csp_candidate.id, tc.target_csp_job.id
            )
            csp_passed = (unary_passed == tc.expected_csp_match)
            if csp_passed:
                csp_correct += 1

            test_reports.append({
                "test_id": tc.test_id,
                "title": tc.scenario_title,
                "forward_passed": fc_passed,
                "backward_passed": bc_passed,
                "csp_passed": csp_passed,
                "expected_match": tc.expected_csp_match,
                "actual_csp_match": unary_passed,
                "proof_summary": proof_tree.render_tree() if bc_success else "Goal Not Proven"
            })

            status = "PASS" if (fc_passed and bc_passed and csp_passed) else "FAIL"
            print(f"[{status}] {tc.test_id}: {tc.scenario_title:<36} | FC: {fc_passed} | BC: {bc_passed} | CSP: {csp_passed}")

        rule_coverage_pct = (len(fired_rules) / total_rules) * 100.0
        matching_accuracy_pct = (csp_correct / len(self.test_cases)) * 100.0
        consistency_pct = (1.0 - (contradiction_count / len(self.test_cases))) * 100.0

        summary = {
            "total_test_cases": len(self.test_cases),
            "total_rules": total_rules,
            "rules_fired_count": len(fired_rules),
            "fired_rule_names": sorted(list(fired_rules)),
            "rule_coverage_pct": round(rule_coverage_pct, 2),
            "forward_accuracy_pct": round((forward_correct / len(self.test_cases)) * 100.0, 2),
            "backward_accuracy_pct": round((backward_correct / len(self.test_cases)) * 100.0, 2),
            "csp_matching_accuracy_pct": round(matching_accuracy_pct, 2),
            "logical_consistency_pct": round(consistency_pct, 2),
            "contradiction_count": contradiction_count,
            "test_reports": test_reports
        }

        print("\n" + "-" * 70)
        print("Module 2 Reasoning Evaluation Summary:")
        print(f"  • Rule Coverage:            {summary['rule_coverage_pct']}% ({len(fired_rules)}/{total_rules} rules)")
        print(f"  • Logical Consistency:       {summary['logical_consistency_pct']}%")
        print(f"  • Ground-Truth Accuracy:     {summary['csp_matching_accuracy_pct']}%")
        print(f"  • Forward Chaining Accuracy: {summary['forward_accuracy_pct']}%")
        print(f"  • Backward Chaining Accuracy:{summary['backward_accuracy_pct']}%")
        print("-" * 70)

        return summary


if __name__ == "__main__":
    evaluator = ReasoningEvaluationSuite()
    evaluator.run_full_evaluation()

