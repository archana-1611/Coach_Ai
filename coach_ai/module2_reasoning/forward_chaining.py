"""
Module 2: Forward Chaining Inference Engine
Implements generalized Modus Ponens forward deduction over Horn clauses,
generating explainable derivation trees and step-by-step reasoning logs.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Set, Tuple
from coach_ai.module2_reasoning.fol_engine import (
    Predicate, Clause, Term, Variable, Constant, Substitution, unify
)


@dataclass
class DerivationStep:
    derived_fact: Predicate
    rule_name: str
    premises_used: List[Predicate]
    substitution_applied: Dict[str, str]
    explanation: str


class ForwardChainingEngine:
    """
    Data-driven forward chaining inference engine for resume analysis.
    Iteratively fires rules whose body premises unify with known facts,
    deriving new facts until a fixed point is reached.
    """

    def __init__(self, rules: List[Clause], initial_facts: Optional[List[Predicate]] = None):
        self.rules = rules
        self.known_facts: Set[Predicate] = set(initial_facts) if initial_facts else set()
        self.derivation_history: List[DerivationStep] = []

    def add_fact(self, fact: Predicate):
        self.known_facts.add(fact)

    def add_facts(self, facts: List[Predicate]):
        for f in facts:
            self.known_facts.add(f)

    def infer_all(self, max_iterations: int = 50) -> Set[Predicate]:
        """
        Run forward chaining deduction until no new facts can be derived.
        """
        iteration = 0
        rule_counter = 0

        while iteration < max_iterations:
            iteration += 1
            new_facts_this_round = set()

            for rule in self.rules:
                if rule.is_fact():
                    if rule.head not in self.known_facts:
                        self.known_facts.add(rule.head)
                        new_facts_this_round.add(rule.head)
                    continue

                # Standardize rule variables apart
                rule_counter += 1
                renamed_rule = rule.standardize_apart(rule_counter)

                # Match rule body premises against known facts
                all_substs = self._match_body(renamed_rule.body, 0, Substitution(), [])

                for subst, matched_premises in all_substs:
                    derived = renamed_rule.head.apply_subst(subst)
                    if derived.is_ground() and derived not in self.known_facts and derived not in new_facts_this_round:
                        new_facts_this_round.add(derived)
                        
                        subst_readable = {repr(k): repr(v) for k, v in subst.mapping.items()}
                        premises_repr = [str(p) for p in matched_premises]
                        explanation = (
                            f"Derived {derived} via Rule '{rule.name}' "
                            f"using premises: {', '.join(premises_repr)}"
                        )

                        self.derivation_history.append(DerivationStep(
                            derived_fact=derived,
                            rule_name=rule.name,
                            premises_used=matched_premises,
                            substitution_applied=subst_readable,
                            explanation=explanation
                        ))

            if not new_facts_this_round:
                break

            self.known_facts.update(new_facts_this_round)

        return self.known_facts

    def _match_body(
        self,
        premises: List[Predicate],
        index: int,
        current_subst: Substitution,
        matched_acc: List[Predicate]
    ) -> List[Tuple[Substitution, List[Predicate]]]:
        """
        Recursively find all substitutions that satisfy the list of body premises.
        """
        if index == len(premises):
            return [(current_subst, list(matched_acc))]

        results = []
        premise = premises[index]
        instantiated_premise = premise.apply_subst(current_subst)

        for fact in self.known_facts:
            mgu = unify(instantiated_premise, fact, current_subst.copy())
            if mgu is not None:
                matched_acc.append(fact)
                sub_results = self._match_body(premises, index + 1, mgu, matched_acc)
                results.extend(sub_results)
                matched_acc.pop()

        return results

    def query_fact(self, target_predicate_name: str, candidate_id: Optional[str] = None) -> List[Predicate]:
        """
        Filter known/derived facts matching a predicate name and optional candidate ID.
        """
        matches = []
        for f in self.known_facts:
            if f.name == target_predicate_name:
                if candidate_id is None or (len(f.args) > 0 and f.args[0].name == candidate_id):
                    matches.append(f)
        return matches

    def get_explanation_trace(self) -> List[str]:
        return [step.explanation for step in self.derivation_history]

