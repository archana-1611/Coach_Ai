"""
Module 2: Domain Knowledge Base
Formalizes career, recruiting, and resume analysis knowledge using
Propositional Logic and First-Order Logic (FOL).
Contains >= 25 Domain Facts and >= 12 Logical Rules.
"""

from typing import List, Dict, Any, Tuple
from coach_ai.module2_reasoning.fol_engine import (
    Predicate, Clause, Variable, Constant
)


def get_career_domain_facts() -> List[Predicate]:
    """
    Returns >= 25 ground First-Order Logic domain facts.
    """
    facts = [
        # Skill Prerequisites (12 facts)
        Predicate("Prerequisite", ["PyTorch", "Python"]),
        Predicate("Prerequisite", ["TensorFlow", "Python"]),
        Predicate("Prerequisite", ["FastAPI", "Python"]),
        Predicate("Prerequisite", ["Django", "Python"]),
        Predicate("Prerequisite", ["Kubernetes", "Docker"]),
        Predicate("Prerequisite", ["Docker", "Linux"]),
        Predicate("Prerequisite", ["React", "JavaScript"]),
        Predicate("Prerequisite", ["TypeScript", "JavaScript"]),
        Predicate("Prerequisite", ["NextJS", "React"]),
        Predicate("Prerequisite", ["Terraform", "CloudArchitecture"]),
        Predicate("Prerequisite", ["Microservices", "REST_APIs"]),
        Predicate("Prerequisite", ["DeepLearning", "MachineLearning"]),

        # Skill Equivalences (3 facts)
        Predicate("EquivalentSkill", ["PostgreSQL", "MySQL"]),
        Predicate("EquivalentSkill", ["AWS", "GCP"]),
        Predicate("EquivalentSkill", ["Azure", "AWS"]),

        # Degree Tier Taxonomy (4 facts)
        Predicate("DegreeTierRank", ["PhD", "4"]),
        Predicate("DegreeTierRank", ["Masters", "3"]),
        Predicate("DegreeTierRank", ["Bachelors", "2"]),
        Predicate("DegreeTierRank", ["Bootcamp", "1"]),

        # Recognized Industry Certifications (5 facts)
        Predicate("RecognizedCert", ["CISSP", "Cybersecurity"]),
        Predicate("RecognizedCert", ["CKA", "Cloud_DevOps"]),
        Predicate("RecognizedCert", ["AWS_Solutions_Architect", "Cloud_DevOps"]),
        Predicate("RecognizedCert", ["PMP", "Product_Management"]),
        Predicate("RecognizedCert", ["TensorFlow_Developer", "Data_Science_AI"]),

        # Seniority Years Thresholds (4 facts)
        Predicate("SeniorityThreshold", ["Junior", "1"]),
        Predicate("SeniorityThreshold", ["Mid", "3"]),
        Predicate("SeniorityThreshold", ["Senior", "5"]),
        Predicate("SeniorityThreshold", ["Lead", "8"]),
    ]
    return facts


def get_career_logical_rules() -> List[Clause]:
    """
    Returns >= 12 First-Order Logic definite Horn rules.
    """
    c = Variable("c")
    rules = [
        # Rule 1: Senior Role Eligibility Rule
        Clause(
            head=Predicate("EligibleForSeniorRole", [c]),
            body=[
                Predicate("HasSkill", [c, "SystemDesign"]),
                Predicate("HasSkill", [c, "Python"]),
                Predicate("HasSeniorExperience", [c])
            ],
            name="Senior_Role_Eligibility_Rule"
        ),

        # Rule 2: AI Engineer Qualification Rule
        Clause(
            head=Predicate("QualifiedAIEngineer", [c]),
            body=[
                Predicate("HasSkill", [c, "MachineLearning"]),
                Predicate("HasSkill", [c, "Python"]),
                Predicate("HasSkill", [c, "PyTorch"])
            ],
            name="AI_Engineer_Qualification_Rule"
        ),

        # Rule 3: Cloud & DevOps Qualification Rule
        Clause(
            head=Predicate("QualifiedDevOpsEngineer", [c]),
            body=[
                Predicate("HasSkill", [c, "Docker"]),
                Predicate("HasSkill", [c, "Kubernetes"]),
                Predicate("HasSkill", [c, "CICD"])
            ],
            name="DevOps_Qualification_Rule"
        ),

        # Rule 4: Cybersecurity Lead Rule
        Clause(
            head=Predicate("SecurityLeadEligible", [c]),
            body=[
                Predicate("HasSkill", [c, "NetworkSecurity"]),
                Predicate("HasCert", [c, "CISSP"]),
                Predicate("HasSeniorExperience", [c])
            ],
            name="Cybersecurity_Lead_Rule"
        ),

        # Rule 5: Degree Experience Substitution Rule (Masters/PhD adds effective experience)
        Clause(
            head=Predicate("HasSeniorExperience", [c]),
            body=[
                Predicate("HasAdvancedDegree", [c]),
                Predicate("HasMidExperience", [c])
            ],
            name="Degree_Experience_Equivalence_Rule"
        ),

        # Rule 6: Tech Lead Eligibility Rule
        Clause(
            head=Predicate("EligibleForTechLead", [c]),
            body=[
                Predicate("EligibleForSeniorRole", [c]),
                Predicate("HasSkill", [c, "AgileScrum"]),
                Predicate("HasSkill", [c, "Mentoring"])
            ],
            name="Tech_Lead_Promotion_Rule"
        ),

        # Rule 7: Senior AI Interview Recommendation Rule
        Clause(
            head=Predicate("RecommendSeniorAIInterview", [c]),
            body=[
                Predicate("QualifiedAIEngineer", [c]),
                Predicate("EligibleForSeniorRole", [c])
            ],
            name="Senior_AI_Interview_Recommendation_Rule"
        ),

        # Rule 8: Fullstack Engineer Qualification Rule
        Clause(
            head=Predicate("QualifiedFullStackEngineer", [c]),
            body=[
                Predicate("HasSkill", [c, "React"]),
                Predicate("HasSkill", [c, "NodeJS"]),
                Predicate("HasSkill", [c, "SQL"])
            ],
            name="FullStack_Qualification_Rule"
        ),

        # Rule 9: Cloud Architect Fast-Track Rule
        Clause(
            head=Predicate("EligibleForCloudArchitect", [c]),
            body=[
                Predicate("HasCert", [c, "AWS_Solutions_Architect"]),
                Predicate("HasSkill", [c, "Terraform"]),
                Predicate("HasSeniorExperience", [c])
            ],
            name="Cloud_Architect_FastTrack_Rule"
        ),

        # Rule 10: Data Engineer Qualification Rule
        Clause(
            head=Predicate("QualifiedDataEngineer", [c]),
            body=[
                Predicate("HasSkill", [c, "SQL"]),
                Predicate("HasSkill", [c, "Spark"]),
                Predicate("HasSkill", [c, "Airflow"])
            ],
            name="Data_Engineer_Qualification_Rule"
        ),

        # Rule 11: General Interview Fast-Track Screening Rule
        Clause(
            head=Predicate("PassesScreeningFastTrack", [c]),
            body=[
                Predicate("HasAccreditedDegree", [c]),
                Predicate("HasPrimarySkills", [c])
            ],
            name="Screening_FastTrack_Rule"
        ),

        # Rule 12: Junior Upskilling Requirement Rule
        Clause(
            head=Predicate("NeedsPrerequisiteTraining", [c, "Python"]),
            body=[
                Predicate("HasSkill", [c, "PyTorch"]),
                Predicate("LacksPrerequisite", [c, "Python"])
            ],
            name="Prerequisite_Upskilling_Rule"
        )
    ]
    return rules

