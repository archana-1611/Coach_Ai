"""
Module 2: Knowledge Representation and Logical Reasoning
"""

from coach_ai.module2_reasoning.fol_engine import (
    Term, Variable, Constant, Predicate, Clause, Substitution, unify
)
from coach_ai.module2_reasoning.forward_chaining import ForwardChainingEngine, DerivationStep
from coach_ai.module2_reasoning.backward_chaining import BackwardChainingEngine, ProofNode
from coach_ai.module2_reasoning.knowledge_base import get_career_domain_facts, get_career_logical_rules
from coach_ai.module2_reasoning.csp_matcher import (
    CSPCandidate, CSPJob, SkillMatchingConstraints, CSPCareerMatcher, ConstraintCheckResult
)
from coach_ai.module2_reasoning.test_cases import get_inference_test_cases, InferenceTestCase
from coach_ai.module2_reasoning.evaluate_reasoning import ReasoningEvaluationSuite

