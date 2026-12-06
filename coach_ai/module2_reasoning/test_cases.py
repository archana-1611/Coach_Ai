"""
Module 2: Inference Test Cases & Recruitment Scenarios
Provides >= 10 formal test cases for evaluating FOL Forward Chaining,
Backward Chaining, and CSP Matching across diverse candidate scenarios.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Tuple
from coach_ai.module2_reasoning.fol_engine import Predicate
from coach_ai.module2_reasoning.csp_matcher import CSPCandidate, CSPJob


@dataclass
class InferenceTestCase:
    test_id: str
    scenario_title: str
    description: str
    facts: List[Predicate]
    expected_forward_conclusions: List[str]
    backward_query: Predicate
    expected_backward_success: bool
    csp_candidate: CSPCandidate
    target_csp_job: CSPJob
    expected_csp_match: bool


def get_inference_test_cases() -> List[InferenceTestCase]:
    cases: List[InferenceTestCase] = []

    # Target Job Requisitions
    job_senior_ai = CSPJob(
        id="JOB_SR_AI",
        title="Senior AI Engineer",
        required_skills=("Python", "MachineLearning", "PyTorch", "SystemDesign"),
        optional_skills=("NLP", "Transformers", "MLOps"),
        min_experience=5.0,
        min_degree_tier=2,
        max_budget=185000,
        location="Remote, US",
        remote_allowed=True,
        min_seniority_tier=3
    )

    job_devops = CSPJob(
        id="JOB_DEVOPS",
        title="DevOps & Cloud Specialist",
        required_skills=("Docker", "Kubernetes", "CICD", "Linux"),
        optional_skills=("Terraform", "Prometheus", "Helm"),
        min_experience=3.0,
        min_degree_tier=2,
        max_budget=150000,
        location="San Francisco, CA",
        remote_allowed=True,
        required_cert="CKA",
        min_seniority_tier=2
    )

    job_security_lead = CSPJob(
        id="JOB_SEC_LEAD",
        title="Cybersecurity Lead",
        required_skills=("NetworkSecurity", "Incident Response", "Linux"),
        optional_skills=("SIEM", "Cryptography"),
        min_experience=5.0,
        min_degree_tier=2,
        max_budget=200000,
        location="New York, NY",
        remote_allowed=False,
        required_cert="CISSP",
        min_seniority_tier=3
    )

    # -------------------------------------------------------------
    # Case 1: Ideal Senior AI Engineer (Alice)
    # -------------------------------------------------------------
    c1 = CSPCandidate(
        id="Alice",
        name="Alice Walker",
        skills=("Python", "MachineLearning", "PyTorch", "SystemDesign", "NLP", "Transformers"),
        years_experience=6.5,
        degree_tier=3,
        expected_salary=175000,
        location="Remote, US",
        prefers_remote=True,
        certifications=("TensorFlow_Developer",),
        seniority="Senior",
        notice_period_days=30
    )
    facts1 = [
        Predicate("HasSkill", ["Alice", "Python"]),
        Predicate("HasSkill", ["Alice", "MachineLearning"]),
        Predicate("HasSkill", ["Alice", "PyTorch"]),
        Predicate("HasSkill", ["Alice", "SystemDesign"]),
        Predicate("HasSeniorExperience", ["Alice"]),
        Predicate("HasAccreditedDegree", ["Alice"]),
        Predicate("HasPrimarySkills", ["Alice"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_01",
        scenario_title="Ideal Senior AI Engineer",
        description="Candidate possesses all required technical skills, experience, and degree.",
        facts=facts1,
        expected_forward_conclusions=["QualifiedAIEngineer(Alice)", "EligibleForSeniorRole(Alice)", "RecommendSeniorAIInterview(Alice)"],
        backward_query=Predicate("RecommendSeniorAIInterview", ["Alice"]),
        expected_backward_success=True,
        csp_candidate=c1,
        target_csp_job=job_senior_ai,
        expected_csp_match=True
    ))

    # -------------------------------------------------------------
    # Case 2: Junior Developer applying for Senior Role (Bob)
    # -------------------------------------------------------------
    c2 = CSPCandidate(
        id="Bob",
        name="Bob Miller",
        skills=("Python", "MachineLearning", "PyTorch"),
        years_experience=1.5,
        degree_tier=2,
        expected_salary=95000,
        location="Remote, US",
        prefers_remote=True,
        certifications=(),
        seniority="Junior",
        notice_period_days=15
    )
    facts2 = [
        Predicate("HasSkill", ["Bob", "Python"]),
        Predicate("HasSkill", ["Bob", "MachineLearning"]),
        Predicate("HasSkill", ["Bob", "PyTorch"]),
        Predicate("HasJuniorExperience", ["Bob"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_02",
        scenario_title="Junior Applying for Senior Role",
        description="Candidate has skills but lacks senior experience and system design.",
        facts=facts2,
        expected_forward_conclusions=["QualifiedAIEngineer(Bob)"],
        backward_query=Predicate("EligibleForSeniorRole", ["Bob"]),
        expected_backward_success=False,
        csp_candidate=c2,
        target_csp_job=job_senior_ai,
        expected_csp_match=False
    ))

    # -------------------------------------------------------------
    # Case 3: Degree Substitution Rule (Carol)
    # -------------------------------------------------------------
    c3 = CSPCandidate(
        id="Carol",
        name="Carol Danvers",
        skills=("Python", "MachineLearning", "PyTorch", "SystemDesign", "NLP"),
        years_experience=3.5,
        degree_tier=3,  # M.S. degree provides senior equivalence
        expected_salary=160000,
        location="Remote, US",
        prefers_remote=True,
        certifications=(),
        seniority="Senior",
        notice_period_days=30
    )
    facts3 = [
        Predicate("HasSkill", ["Carol", "Python"]),
        Predicate("HasSkill", ["Carol", "MachineLearning"]),
        Predicate("HasSkill", ["Carol", "PyTorch"]),
        Predicate("HasSkill", ["Carol", "SystemDesign"]),
        Predicate("HasAdvancedDegree", ["Carol"]),
        Predicate("HasMidExperience", ["Carol"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_03",
        scenario_title="Degree Experience Substitution",
        description="Advanced M.S. degree substitutes for years of experience to meet senior threshold.",
        facts=facts3,
        expected_forward_conclusions=["HasSeniorExperience(Carol)", "EligibleForSeniorRole(Carol)"],
        backward_query=Predicate("EligibleForSeniorRole", ["Carol"]),
        expected_backward_success=True,
        csp_candidate=c3,
        target_csp_job=job_senior_ai,
        expected_csp_match=False  # Exp is strictly 3.5 vs 5.0 in unary CSP, testing logic substitution vs strict CSP
    ))

    # -------------------------------------------------------------
    # Case 4: Cybersecurity Lead (David)
    # -------------------------------------------------------------
    c4 = CSPCandidate(
        id="David",
        name="David Ross",
        skills=("NetworkSecurity", "Incident Response", "Linux", "SIEM"),
        years_experience=7.0,
        degree_tier=2,
        expected_salary=190000,
        location="New York, NY",
        prefers_remote=False,
        certifications=("CISSP",),
        seniority="Lead",
        notice_period_days=30
    )
    facts4 = [
        Predicate("HasSkill", ["David", "NetworkSecurity"]),
        Predicate("HasSkill", ["David", "Incident Response"]),
        Predicate("HasCert", ["David", "CISSP"]),
        Predicate("HasSeniorExperience", ["David"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_04",
        scenario_title="Cybersecurity Lead with CISSP",
        description="Experienced security engineer with CISSP passes specialized lead rule.",
        facts=facts4,
        expected_forward_conclusions=["SecurityLeadEligible(David)"],
        backward_query=Predicate("SecurityLeadEligible", ["David"]),
        expected_backward_success=True,
        csp_candidate=c4,
        target_csp_job=job_security_lead,
        expected_csp_match=True
    ))

    # -------------------------------------------------------------
    # Case 5: Cloud DevOps Specialist (Eva)
    # -------------------------------------------------------------
    c5 = CSPCandidate(
        id="Eva",
        name="Eva Mendes",
        skills=("Docker", "Kubernetes", "CICD", "Linux", "Terraform", "Helm"),
        years_experience=4.0,
        degree_tier=2,
        expected_salary=140000,
        location="San Francisco, CA",
        prefers_remote=True,
        certifications=("CKA",),
        seniority="Mid",
        notice_period_days=30
    )
    facts5 = [
        Predicate("HasSkill", ["Eva", "Docker"]),
        Predicate("HasSkill", ["Eva", "Kubernetes"]),
        Predicate("HasSkill", ["Eva", "CICD"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_05",
        scenario_title="Cloud DevOps Qualification",
        description="Candidate possesses core cloud stack and CKA certification.",
        facts=facts5,
        expected_forward_conclusions=["QualifiedDevOpsEngineer(Eva)"],
        backward_query=Predicate("QualifiedDevOpsEngineer", ["Eva"]),
        expected_backward_success=True,
        csp_candidate=c5,
        target_csp_job=job_devops,
        expected_csp_match=True
    ))

    # -------------------------------------------------------------
    # Case 6: Prerequisite Gap (Frank)
    # -------------------------------------------------------------
    c6 = CSPCandidate(
        id="Frank",
        name="Frank Castle",
        skills=("PyTorch",),
        years_experience=1.0,
        degree_tier=1,
        expected_salary=75000,
        location="Austin, TX",
        prefers_remote=True,
        certifications=(),
        seniority="Junior",
        notice_period_days=15
    )
    facts6 = [
        Predicate("HasSkill", ["Frank", "PyTorch"]),
        Predicate("LacksPrerequisite", ["Frank", "Python"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_06",
        scenario_title="Prerequisite Upskilling Gap",
        description="Candidate has high-level tool but lacks core prerequisite foundation.",
        facts=facts6,
        expected_forward_conclusions=["NeedsPrerequisiteTraining(Frank, Python)"],
        backward_query=Predicate("NeedsPrerequisiteTraining", ["Frank", "Python"]),
        expected_backward_success=True,
        csp_candidate=c6,
        target_csp_job=job_senior_ai,
        expected_csp_match=False
    ))

    # -------------------------------------------------------------
    # Case 7: Salary Budget Mismatch (Grace)
    # -------------------------------------------------------------
    c7 = CSPCandidate(
        id="Grace",
        name="Grace Hopper",
        skills=("Docker", "Kubernetes", "CICD", "Linux", "Terraform"),
        years_experience=5.0,
        degree_tier=3,
        expected_salary=220000,  # Exceeds DevOps max budget of 150000
        location="San Francisco, CA",
        prefers_remote=True,
        certifications=("CKA",),
        seniority="Senior",
        notice_period_days=30
    )
    facts7 = [
        Predicate("HasSkill", ["Grace", "Docker"]),
        Predicate("HasSkill", ["Grace", "Kubernetes"]),
        Predicate("HasSkill", ["Grace", "CICD"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_07",
        scenario_title="Salary Ceiling Exceeded",
        description="Qualified candidate whose compensation requirements exceed job band.",
        facts=facts7,
        expected_forward_conclusions=["QualifiedDevOpsEngineer(Grace)"],
        backward_query=Predicate("QualifiedDevOpsEngineer", ["Grace"]),
        expected_backward_success=True,
        csp_candidate=c7,
        target_csp_job=job_devops,
        expected_csp_match=False
    ))

    # -------------------------------------------------------------
    # Case 8: Tech Lead Promotion Eligibility (Hannah)
    # -------------------------------------------------------------
    c8 = CSPCandidate(
        id="Hannah",
        name="Hannah Abbott",
        skills=("Python", "SystemDesign", "AgileScrum", "Mentoring"),
        years_experience=8.5,
        degree_tier=2,
        expected_salary=180000,
        location="Remote, US",
        prefers_remote=True,
        certifications=(),
        seniority="Lead",
        notice_period_days=30
    )
    facts8 = [
        Predicate("HasSkill", ["Hannah", "SystemDesign"]),
        Predicate("HasSkill", ["Hannah", "Python"]),
        Predicate("HasSeniorExperience", ["Hannah"]),
        Predicate("HasSkill", ["Hannah", "AgileScrum"]),
        Predicate("HasSkill", ["Hannah", "Mentoring"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_08",
        scenario_title="Tech Lead Promotion Eligibility",
        description="Senior engineer demonstrating leadership, mentoring, and agile governance.",
        facts=facts8,
        expected_forward_conclusions=["EligibleForSeniorRole(Hannah)", "EligibleForTechLead(Hannah)"],
        backward_query=Predicate("EligibleForTechLead", ["Hannah"]),
        expected_backward_success=True,
        csp_candidate=c8,
        target_csp_job=job_senior_ai,
        expected_csp_match=False  # Missing ML/PyTorch
    ))

    # -------------------------------------------------------------
    # Case 9: Location & Onsite Incompatibility (Ian)
    # -------------------------------------------------------------
    c9 = CSPCandidate(
        id="Ian",
        name="Ian Malcolm",
        skills=("NetworkSecurity", "Incident Response", "Linux"),
        years_experience=6.0,
        degree_tier=2,
        expected_salary=180000,
        location="Seattle, WA",  # Job is in New York, NY (remote not allowed)
        prefers_remote=True,
        certifications=("CISSP",),
        seniority="Senior",
        notice_period_days=30
    )
    facts9 = [
        Predicate("HasSkill", ["Ian", "NetworkSecurity"]),
        Predicate("HasCert", ["Ian", "CISSP"]),
        Predicate("HasSeniorExperience", ["Ian"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_09",
        scenario_title="Location Policy Constraint Violation",
        description="Candidate resides out-of-state for an onsite-mandatory role.",
        facts=facts9,
        expected_forward_conclusions=["SecurityLeadEligible(Ian)"],
        backward_query=Predicate("SecurityLeadEligible", ["Ian"]),
        expected_backward_success=True,
        csp_candidate=c9,
        target_csp_job=job_security_lead,
        expected_csp_match=False
    ))

    # -------------------------------------------------------------
    # Case 10: Career Switcher to Data Engineering (Jack)
    # -------------------------------------------------------------
    c10 = CSPCandidate(
        id="Jack",
        name="Jack Ryan",
        skills=("SQL", "Spark", "Airflow", "Python"),
        years_experience=3.0,
        degree_tier=2,
        expected_salary=125000,
        location="Remote, US",
        prefers_remote=True,
        certifications=(),
        seniority="Mid",
        notice_period_days=30
    )
    facts10 = [
        Predicate("HasSkill", ["Jack", "SQL"]),
        Predicate("HasSkill", ["Jack", "Spark"]),
        Predicate("HasSkill", ["Jack", "Airflow"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_10",
        scenario_title="Data Engineering Qualification",
        description="Candidate satisfies data engineering pipeline stack requirements.",
        facts=facts10,
        expected_forward_conclusions=["QualifiedDataEngineer(Jack)"],
        backward_query=Predicate("QualifiedDataEngineer", ["Jack"]),
        expected_backward_success=True,
        csp_candidate=c10,
        target_csp_job=job_devops,
        expected_csp_match=False
    ))

    # -------------------------------------------------------------
    # Case 11: FullStack Web Developer (Kelly)
    # -------------------------------------------------------------
    c11 = CSPCandidate(
        id="Kelly",
        name="Kelly Kapoor",
        skills=("React", "NodeJS", "SQL", "JavaScript", "HTML5"),
        years_experience=4.0,
        degree_tier=2,
        expected_salary=130000,
        location="Remote, US",
        prefers_remote=True,
        certifications=(),
        seniority="Mid",
        notice_period_days=15
    )
    facts11 = [
        Predicate("HasSkill", ["Kelly", "React"]),
        Predicate("HasSkill", ["Kelly", "NodeJS"]),
        Predicate("HasSkill", ["Kelly", "SQL"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_11",
        scenario_title="FullStack Qualification Verification",
        description="Candidate demonstrates end-to-end fullstack stack competence.",
        facts=facts11,
        expected_forward_conclusions=["QualifiedFullStackEngineer(Kelly)"],
        backward_query=Predicate("QualifiedFullStackEngineer", ["Kelly"]),
        expected_backward_success=True,
        csp_candidate=c11,
        target_csp_job=job_senior_ai,
        expected_csp_match=False
    ))

    # -------------------------------------------------------------
    # Case 12: Cloud Solutions Architect Fast-Track (Leo)
    # -------------------------------------------------------------
    c12 = CSPCandidate(
        id="Leo",
        name="Leo Fitz",
        skills=("Terraform", "AWS", "Docker", "Kubernetes"),
        years_experience=6.0,
        degree_tier=2,
        expected_salary=170000,
        location="Remote, US",
        prefers_remote=True,
        certifications=("AWS_Solutions_Architect",),
        seniority="Senior",
        notice_period_days=30
    )
    facts12 = [
        Predicate("HasCert", ["Leo", "AWS_Solutions_Architect"]),
        Predicate("HasSkill", ["Leo", "Terraform"]),
        Predicate("HasSeniorExperience", ["Leo"])
    ]
    cases.append(InferenceTestCase(
        test_id="TC_12",
        scenario_title="Cloud Architect Fast-Track",
        description="Senior practitioner with AWS Solutions Architect cert qualifies for Architect tier.",
        facts=facts12,
        expected_forward_conclusions=["EligibleForCloudArchitect(Leo)"],
        backward_query=Predicate("EligibleForCloudArchitect", ["Leo"]),
        expected_backward_success=True,
        csp_candidate=c12,
        target_csp_job=job_devops,
        expected_csp_match=False
    ))

    return cases
