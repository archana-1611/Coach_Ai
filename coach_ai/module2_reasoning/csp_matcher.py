"""
Module 2: Constraint Satisfaction Problem (CSP) Matcher
Implements Backtracking Search, Forward Checking, MRV heuristic,
and AC-3 Arc Consistency for matching candidates to job requisitions
subject to >= 10 formal skill and qualification constraints.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Set, Tuple, Callable
from collections import deque
import copy


@dataclass(frozen=True)
class CSPCandidate:
    id: str
    name: str
    skills: Tuple[str, ...]
    years_experience: float
    degree_tier: int            # 1: Bootcamp, 2: Bachelor's, 3: Master's, 4: Ph.D.
    expected_salary: int
    location: str
    prefers_remote: bool
    certifications: Tuple[str, ...]
    seniority: str              # "Junior", "Mid", "Senior", "Lead"
    notice_period_days: int     # e.g., 0, 15, 30, 60


@dataclass(frozen=True)
class CSPJob:
    id: str
    title: str
    required_skills: Tuple[str, ...]
    optional_skills: Tuple[str, ...]
    min_experience: float
    min_degree_tier: int
    max_budget: int
    location: str
    remote_allowed: bool
    required_cert: Optional[str] = None
    min_seniority_tier: int = 2  # 1: Junior, 2: Mid, 3: Senior, 4: Lead
    max_notice_days: int = 45


@dataclass
class ConstraintCheckResult:
    is_satisfied: bool
    constraint_name: str
    details: str


class SkillMatchingConstraints:
    """
    Catalog of 10 formal skill, qualification, and career constraints.
    """

    @staticmethod
    def c1_core_skill_overlap(cand: CSPCandidate, job: CSPJob) -> ConstraintCheckResult:
        cand_skills = set(s.lower() for s in cand.skills)
        missing = [s for s in job.required_skills if s.lower() not in cand_skills]
        satisfied = (len(missing) == 0)
        return ConstraintCheckResult(
            is_satisfied=satisfied,
            constraint_name="C1: Core Skill Containment",
            details="All required core skills present" if satisfied else f"Missing required skills: {missing}"
        )

    @staticmethod
    def c2_minimum_experience(cand: CSPCandidate, job: CSPJob) -> ConstraintCheckResult:
        satisfied = (cand.years_experience >= job.min_experience)
        return ConstraintCheckResult(
            is_satisfied=satisfied,
            constraint_name="C2: Minimum Experience",
            details=f"Experience {cand.years_experience} yrs >= required {job.min_experience} yrs" if satisfied
            else f"Experience {cand.years_experience} yrs < required {job.min_experience} yrs"
        )

    @staticmethod
    def c3_degree_tier(cand: CSPCandidate, job: CSPJob) -> ConstraintCheckResult:
        satisfied = (cand.degree_tier >= job.min_degree_tier)
        return ConstraintCheckResult(
            is_satisfied=satisfied,
            constraint_name="C3: Degree Tier Qualification",
            details=f"Degree Tier {cand.degree_tier} >= required {job.min_degree_tier}" if satisfied
            else f"Degree Tier {cand.degree_tier} < required {job.min_degree_tier}"
        )

    @staticmethod
    def c4_salary_budget_cap(cand: CSPCandidate, job: CSPJob) -> ConstraintCheckResult:
        satisfied = (cand.expected_salary <= job.max_budget)
        return ConstraintCheckResult(
            is_satisfied=satisfied,
            constraint_name="C4: Salary Budget Cap",
            details=f"Expected ${cand.expected_salary:,} <= max budget ${job.max_budget:,}" if satisfied
            else f"Expected ${cand.expected_salary:,} exceeds max budget ${job.max_budget:,}"
        )

    @staticmethod
    def c5_work_mode_location(cand: CSPCandidate, job: CSPJob) -> ConstraintCheckResult:
        satisfied = job.remote_allowed or (cand.location.lower() == job.location.lower())
        return ConstraintCheckResult(
            is_satisfied=satisfied,
            constraint_name="C5: Work Mode & Location Compatibility",
            details="Location aligned or remote allowed" if satisfied
            else f"Location mismatch: Candidate in {cand.location}, Job requires {job.location}"
        )

    @staticmethod
    def c6_mandatory_certification(cand: CSPCandidate, job: CSPJob) -> ConstraintCheckResult:
        if not job.required_cert:
            return ConstraintCheckResult(True, "C6: Mandatory Certification", "No certification required")
        cand_certs = set(c.lower() for c in cand.certifications)
        satisfied = job.required_cert.lower() in cand_certs
        return ConstraintCheckResult(
            is_satisfied=satisfied,
            constraint_name="C6: Mandatory Certification",
            details=f"Candidate holds required certification '{job.required_cert}'" if satisfied
            else f"Candidate lacks mandatory certification '{job.required_cert}'"
        )

    @staticmethod
    def c7_secondary_skill_threshold(cand: CSPCandidate, job: CSPJob) -> ConstraintCheckResult:
        if not job.optional_skills:
            return ConstraintCheckResult(True, "C7: Secondary Skill Threshold", "No optional skills specified")
        cand_skills = set(s.lower() for s in cand.skills)
        matched = [s for s in job.optional_skills if s.lower() in cand_skills]
        pct = len(matched) / len(job.optional_skills)
        satisfied = (pct >= 0.40)  # at least 40% optional skills match
        return ConstraintCheckResult(
            is_satisfied=satisfied,
            constraint_name="C7: Secondary Skill Threshold",
            details=f"Matched {len(matched)}/{len(job.optional_skills)} ({pct:.0%}) optional skills" if satisfied
            else f"Only {len(matched)}/{len(job.optional_skills)} ({pct:.0%}) optional skills matched (< 40%)"
        )

    @staticmethod
    def c8_seniority_level_fit(cand: CSPCandidate, job: CSPJob) -> ConstraintCheckResult:
        tier_map = {"Junior": 1, "Mid": 2, "Senior": 3, "Lead": 4}
        cand_tier = tier_map.get(cand.seniority, 1)
        satisfied = (cand_tier >= job.min_seniority_tier)
        return ConstraintCheckResult(
            is_satisfied=satisfied,
            constraint_name="C8: Seniority Level Fit",
            details=f"Candidate seniority {cand.seniority} (Tier {cand_tier}) >= required Tier {job.min_seniority_tier}" if satisfied
            else f"Candidate seniority {cand.seniority} (Tier {cand_tier}) < required Tier {job.min_seniority_tier}"
        )

    @staticmethod
    def c9_notice_period_availability(cand: CSPCandidate, job: CSPJob) -> ConstraintCheckResult:
        satisfied = (cand.notice_period_days <= job.max_notice_days)
        return ConstraintCheckResult(
            is_satisfied=satisfied,
            constraint_name="C9: Notice Period Availability",
            details=f"Notice period {cand.notice_period_days} days <= max allowed {job.max_notice_days} days" if satisfied
            else f"Notice period {cand.notice_period_days} days > max allowed {job.max_notice_days} days"
        )

    @staticmethod
    def c10_all_different_assignment(assignment: Dict[str, str]) -> ConstraintCheckResult:
        """Binary/Global Constraint: Each candidate can be assigned to at most one job slot."""
        assigned_cands = list(assignment.values())
        satisfied = (len(assigned_cands) == len(set(assigned_cands)))
        return ConstraintCheckResult(
            is_satisfied=satisfied,
            constraint_name="C10: Candidate Assignment Uniqueness (AllDifferent)",
            details="All assigned candidates are distinct" if satisfied
            else "Duplicate candidate assignment detected"
        )


class CSPCareerMatcher:
    """
    CSP Solver for matching candidates to job requisitions.
    Employs AC-3, Backtracking Search with MRV and Forward Checking.
    """

    def __init__(self, candidates: List[CSPCandidate], jobs: List[CSPJob]):
        self.candidates = {c.id: c for c in candidates}
        self.jobs = {j.id: j for j in jobs}
        self.variables = [j.id for j in jobs]
        # Initial domain for each job variable is all candidate IDs
        self.domains: Dict[str, List[str]] = {
            j.id: [c.id for c in candidates]
            for j in jobs
        }
        self.constraint_functions = [
            SkillMatchingConstraints.c1_core_skill_overlap,
            SkillMatchingConstraints.c2_minimum_experience,
            SkillMatchingConstraints.c3_degree_tier,
            SkillMatchingConstraints.c4_salary_budget_cap,
            SkillMatchingConstraints.c5_work_mode_location,
            SkillMatchingConstraints.c6_mandatory_certification,
            SkillMatchingConstraints.c7_secondary_skill_threshold,
            SkillMatchingConstraints.c8_seniority_level_fit,
            SkillMatchingConstraints.c9_notice_period_availability
        ]

    def evaluate_unary_constraints(self, candidate_id: str, job_id: str) -> Tuple[bool, List[ConstraintCheckResult]]:
        cand = self.candidates[candidate_id]
        job = self.jobs[job_id]
        results = []
        all_passed = True
        for fn in self.constraint_functions:
            res = fn(cand, job)
            results.append(res)
            if not res.is_satisfied:
                all_passed = False
        return all_passed, results

    def run_node_consistency(self) -> Dict[str, List[str]]:
        """
        Prune candidate domains by enforcing unary constraints (C1 - C9).
        """
        pruned_domains: Dict[str, List[str]] = {}
        for job_id, cand_ids in self.domains.items():
            valid_cands = []
            for c_id in cand_ids:
                is_valid, _ = self.evaluate_unary_constraints(c_id, job_id)
                if is_valid:
                    valid_cands.append(c_id)
            pruned_domains[job_id] = valid_cands
        self.domains = pruned_domains
        return self.domains

    def run_ac3(self) -> bool:
        """
        AC-3 (Arc Consistency 3) Algorithm for binary mutual exclusivity.
        Ensures that for every candidate in Job A's domain, there exists an
        unconflicting candidate choice in Job B's domain.
        """
        self.run_node_consistency()
        queue = deque()
        for j1 in self.variables:
            for j2 in self.variables:
                if j1 != j2:
                    queue.append((j1, j2))

        while queue:
            xi, xj = queue.popleft()
            if self._revise(xi, xj):
                if len(self.domains[xi]) == 0:
                    return False  # Inconsistency detected
                for xk in self.variables:
                    if xk != xi and xk != xj:
                        queue.append((xk, xi))
        return True

    def _revise(self, xi: str, xj: str) -> bool:
        revised = False
        for x_val in list(self.domains[xi]):
            # If domain of xj only contains x_val, then xi cannot take x_val (AllDifferent)
            has_support = any(y_val != x_val for y_val in self.domains[xj])
            if not has_support:
                self.domains[xi].remove(x_val)
                revised = True
        return revised

    def solve_backtracking(self) -> Optional[Dict[str, str]]:
        """
        Backtracking Search with MRV (Minimum Remaining Values) heuristic
        and Forward Checking.
        Returns mapping {job_id: candidate_id} or None.
        """
        self.run_node_consistency()
        return self._backtrack({}, copy.deepcopy(self.domains))

    def _select_unassigned_variable_mrv(self, assignment: Dict[str, str], domains: Dict[str, List[str]]) -> str:
        """MRV heuristic: choose the variable with fewest remaining legal values."""
        unassigned = [v for v in self.variables if v not in assignment]
        return min(unassigned, key=lambda var: len(domains[var]))

    def _backtrack(self, assignment: Dict[str, str], domains: Dict[str, List[str]]) -> Optional[Dict[str, str]]:
        if len(assignment) == len(self.variables):
            return assignment

        var = self._select_unassigned_variable_mrv(assignment, domains)

        for value in list(domains[var]):
            if value not in assignment.values():  # AllDifferent check
                assignment[var] = value
                
                # Forward checking: prune value from other unassigned variables
                new_domains = copy.deepcopy(domains)
                consistent = True
                for other_var in self.variables:
                    if other_var not in assignment and value in new_domains[other_var]:
                        new_domains[other_var].remove(value)
                        if len(new_domains[other_var]) == 0:
                            consistent = False
                            break

                if consistent:
                    result = self._backtrack(assignment, new_domains)
                    if result is not None:
                        return result

                del assignment[var]

        return None

