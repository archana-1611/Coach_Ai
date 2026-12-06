"""
Module 1: Intelligent Career Agent Architecture
Defines the PEAS model, State Space, Action Space, Transition Model,
Goal Test, and Path Cost formulation for Coach AI.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Set, Tuple
import math


@dataclass(frozen=True)
class CandidateProfile:
    id: str
    name: str
    domain: str
    degree: str                  # e.g., "B.S. Computer Science", "M.S. Data Science", "Ph.D. AI"
    degree_tier: int             # 1: Associate/Bootcamp, 2: Bachelor's, 3: Master's, 4: Ph.D.
    years_experience: float
    skills: Tuple[str, ...]
    certifications: Tuple[str, ...]
    expected_salary: int
    preferred_location: str
    remote_preference: str       # "remote_only", "hybrid", "onsite"
    seniority_level: str         # "Junior", "Mid", "Senior", "Lead"


@dataclass(frozen=True)
class JobDescription:
    id: str
    title: str
    domain: str
    min_degree_tier: int
    min_experience: float
    required_skills: Tuple[str, ...]
    optional_skills: Tuple[str, ...]
    salary_range: Tuple[int, int]  # (min_salary, max_salary)
    location: str
    remote_allowed: bool
    seniority_level: str


@dataclass
class SearchState:
    candidate_id: str
    current_job_id: Optional[str]
    matched_jobs: Tuple[str, ...]
    accumulated_cost: float
    remaining_budget_steps: int
    depth: int = 0

    def __hash__(self):
        return hash((self.candidate_id, self.current_job_id, self.matched_jobs, self.depth))

    def __eq__(self, other):
        if not isinstance(other, SearchState):
            return False
        return (
            self.candidate_id == other.candidate_id
            and self.current_job_id == other.current_job_id
            and self.matched_jobs == other.matched_jobs
            and self.depth == other.depth
        )


@dataclass
class SearchAction:
    action_type: str  # "MATCH_JOB", "UPSKILL", "FILTER_ROLE", "SKIP"
    target_job_id: Optional[str] = None
    target_skill: Optional[str] = None
    cost: float = 0.0

    def __str__(self):
        if self.target_job_id:
            return f"{self.action_type}(Job={self.target_job_id}, Cost={self.cost:.2f})"
        return f"{self.action_type}(Skill={self.target_skill}, Cost={self.cost:.2f})"


class PEASFramework:
    """
    PEAS (Performance measure, Environment, Actuators, Sensors) Model for Coach AI.
    """

    DESCRIPTION = {
        "Performance Measure": (
            "Maximizes role-skill compatibility (>= 80%), minimizes qualification & experience deficits, "
            "optimizes compensation satisfaction, and minimizes search planning cost and candidate upskilling gap."
        ),
        "Environment": (
            "Job marketplace comprising diverse open requisitions across engineering, data science, and cyber domains; "
            "partially observable (candidate nuances), discrete state space, deterministic matching transitions, "
            "sequential decision-making, and static during single-candidate planning sessions."
        ),
        "Actuators": (
            "RecommendJobRole, IdentifyPrerequisiteGaps, FormulateUpskillingRoadmap, "
            "TriggerInterviewPreparation, DispatchScreeningAlert."
        ),
        "Sensors": (
            "ResumeParser (skills, experience, degree, certifications), UserGoalReader (target salary, location), "
            "JobMarketplaceObserver (active postings, requirements, compensation bands)."
        ),
    }

    @staticmethod
    def get_peas_specification() -> Dict[str, str]:
        return PEASFramework.DESCRIPTION


class CareerMatchingEnvironment:
    """
    Environment holding the job marketplace and candidate database.
    Evaluates transitions, goal tests, and path costs.
    """

    def __init__(self, candidates: List[CandidateProfile], jobs: List[JobDescription]):
        self.candidates = {c.id: c for c in candidates}
        self.jobs = {j.id: j for j in jobs}
        self.jobs_by_domain: Dict[str, List[JobDescription]] = {}
        for j in jobs:
            self.jobs_by_domain.setdefault(j.domain, []).append(j)

    def get_candidate(self, candidate_id: str) -> Optional[CandidateProfile]:
        return self.candidates.get(candidate_id)

    def get_job(self, job_id: str) -> Optional[JobDescription]:
        return self.jobs.get(job_id)

    def calculate_matching_cost(self, candidate: CandidateProfile, job: JobDescription) -> float:
        """
        Step cost function c(s, a, s'): Lower cost means a closer, more optimal match.
        Formulation:
          c = w_skill * skill_deficit + w_exp * exp_deficit + w_deg * deg_deficit + w_sal * sal_deficit
        """
        cand_skills = set(s.lower() for s in candidate.skills)
        req_skills = set(s.lower() for s in job.required_skills)

        # 1. Skill Deficit: proportion of required skills missing
        missing_skills = req_skills - cand_skills
        skill_deficit = len(missing_skills) / max(1, len(req_skills))

        # 2. Experience Deficit: normalized deficit
        exp_gap = max(0.0, job.min_experience - candidate.years_experience)
        exp_deficit = min(1.0, exp_gap / 5.0)

        # 3. Degree Tier Deficit
        deg_gap = max(0, job.min_degree_tier - candidate.degree_tier)
        deg_deficit = min(1.0, deg_gap / 3.0)

        # 4. Salary Incompatibility (if candidate expects more than job max)
        sal_deficit = 0.0
        if candidate.expected_salary > job.salary_range[1]:
            sal_overage = candidate.expected_salary - job.salary_range[1]
            sal_deficit = min(1.0, sal_overage / max(1, job.salary_range[1]))

        # 5. Domain alignment penalty
        domain_penalty = 0.0 if candidate.domain.lower() == job.domain.lower() else 0.3

        # Weighted composite cost (in [0.0, 10.0])
        total_cost = (
            4.0 * skill_deficit +
            2.5 * exp_deficit +
            1.5 * deg_deficit +
            1.0 * sal_deficit +
            1.0 * domain_penalty
        )
        return total_cost

    def get_applicable_actions(self, state: SearchState) -> List[SearchAction]:
        """
        Generate possible actions from the current search state.
        Considers available jobs in the candidate's domain and adjacent domains.
        """
        candidate = self.candidates.get(state.candidate_id)
        if not candidate:
            return []

        actions: List[SearchAction] = []
        already_matched = set(state.matched_jobs)

        # Candidates look for jobs matching domain or high skill overlap
        candidate_domain_jobs = self.jobs_by_domain.get(candidate.domain, [])
        all_candidate_jobs = candidate_domain_jobs if candidate_domain_jobs else list(self.jobs.values())

        for job in all_candidate_jobs:
            if job.id in already_matched:
                continue
            cost = self.calculate_matching_cost(candidate, job)
            actions.append(SearchAction(
                action_type="MATCH_JOB",
                target_job_id=job.id,
                cost=cost
            ))

        return actions

    def transition(self, state: SearchState, action: SearchAction) -> SearchState:
        """
        State transition model T(s, a) -> s'.
        """
        if action.action_type == "MATCH_JOB" and action.target_job_id:
            new_matched = state.matched_jobs + (action.target_job_id,)
            return SearchState(
                candidate_id=state.candidate_id,
                current_job_id=action.target_job_id,
                matched_jobs=new_matched,
                accumulated_cost=state.accumulated_cost + action.cost,
                remaining_budget_steps=state.remaining_budget_steps - 1,
                depth=state.depth + 1
            )
        return state

    def is_goal_state(self, state: SearchState, target_matches: int = 1, max_acceptable_cost: float = 3.0) -> bool:
        """
        Goal Test: Candidate has matched target number of jobs with acceptable matching cost.
        """
        if len(state.matched_jobs) < target_matches:
            return False
        if not state.current_job_id:
            return False
        candidate = self.candidates.get(state.candidate_id)
        current_job = self.jobs.get(state.current_job_id)
        if not candidate or not current_job:
            return False

        cost = self.calculate_matching_cost(candidate, current_job)
        return cost <= max_acceptable_cost

