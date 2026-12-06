"""
Module 2: Backward Chaining Inference Engine
Implements goal-directed SLD resolution over Horn clauses with variable renaming,
subgoal decomposition, and visual proof tree generation.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Set, Tuple
from coach_ai.module2_reasoning.fol_engine import (
    Predicate, Clause, Term, Variable, Constant, Substitution, unify
)


@dataclass
class ProofNode:
    goal: Predicate
    rule_applied: Optional[str] = None
    children: List['ProofNode'] = field(default_factory=list)
    success: bool = False
    details: str = ""

    def to_tree_lines(self, prefix: str = "", is_tail: bool = True) -> List[str]:
        branch = "└── " if is_tail else "├── "
        status_icon = "✓" if self.success else "✗"
        rule_str = f" [via {self.rule_applied}]" if self.rule_applied else " [Fact]"
        line = f"{prefix}{branch}[{status_icon}] {self.goal}{rule_str}"
        lines = [line]

        child_prefix = prefix + ("    " if is_tail else "│   ")
        for i, child in enumerate(self.children):
            is_last = (i == len(self.children) - 1)
            lines.extend(child.to_tree_lines(child_prefix, is_last))

        return lines

    def render_tree(self) -> str:
        return "\n".join(self.to_tree_lines())


class BackwardChainingEngine:
    """
    Goal-driven backward chaining engine for querying eligibility and career rules.
    """

    def __init__(self, rules: List[Clause], facts: Optional[List[Predicate]] = None):
        self.rules = rules
        self.facts = list(facts) if facts else []
        self._var_counter = 0

    def add_fact(self, fact: Predicate):
        self.facts.append(fact)

    def prove(self, goal: Predicate, max_depth: int = 15) -> Tuple[bool, List[Substitution], ProofNode]:
        """
        Prove a goal predicate.
        Returns:
            (is_proven, list_of_satisfying_substitutions, proof_tree_root)
        """
        self._var_counter = 0
        root_proof = ProofNode(goal=goal)
        answers: List[Substitution] = []

        success = self._prove_goal(goal, Substitution(), root_proof, 0, max_depth, answers)
        root_proof.success = success
        return success, answers, root_proof

    def _prove_goal(
        self,
        goal: Predicate,
        subst: Substitution,
        proof_node: ProofNode,
        depth: int,
        max_depth: int,
        answers_acc: List[Substitution]
    ) -> bool:
        if depth > max_depth:
            proof_node.details = "Max search depth exceeded"
            return False

        instantiated_goal = goal.apply_subst(subst)

        # 1. Direct match against known facts
        for fact in self.facts:
            mgu = unify(instantiated_goal, fact, subst.copy())
            if mgu is not None:
                proof_node.success = True
                proof_node.details = f"Matched ground fact: {fact}"
                answers_acc.append(mgu)
                return True

        # 2. Match against Head of Rules
        for rule in self.rules:
            if rule.is_fact():
                continue

            self._var_counter += 1
            renamed_rule = rule.standardize_apart(self._var_counter)

            mgu = unify(instantiated_goal, renamed_rule.head, subst.copy())
            if mgu is not None:
                rule_child_node = ProofNode(
                    goal=instantiated_goal,
                    rule_applied=rule.name
                )
                proof_node.children.append(rule_child_node)

                # Prove all subgoals in rule body
                all_subgoals_proven = True
                curr_subst = mgu

                for subgoal in renamed_rule.body:
                    subgoal_node = ProofNode(goal=subgoal.apply_subst(curr_subst))
                    rule_child_node.children.append(subgoal_node)

                    subgoal_success = self._prove_goal(
                        subgoal, curr_subst, subgoal_node, depth + 1, max_depth, answers_acc
                    )
                    subgoal_node.success = subgoal_success

                    if not subgoal_success:
                        all_subgoals_proven = False
                        break
                    else:
                        if answers_acc:
                            curr_subst = answers_acc[-1]

                if all_subgoals_proven:
                    proof_node.success = True
                    rule_child_node.success = True
                    return True

        proof_node.success = False
        return False

