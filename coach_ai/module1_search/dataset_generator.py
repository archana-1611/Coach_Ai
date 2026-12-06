"""
Module 1: Dataset Generator
Generates realistic, rich synthetic datasets of Resumes and Job Descriptions
across multiple domains (Software Engineering, Data Science / AI, Cloud / DevOps,
Cybersecurity, Product Management) with configurable dataset sizes.
"""

import json
import os
import random
from typing import List, Dict, Any, Tuple
from coach_ai.module1_search.agent_environment import CandidateProfile, JobDescription


# Predefined domain taxonomies
DOMAIN_SKILLS = {
    "Software_Engineering": {
        "core": ["Python", "Java", "C++", "Data Structures", "Algorithms", "System Design", "Git", "REST APIs", "SQL"],
        "frontend": ["React", "TypeScript", "JavaScript", "HTML5", "CSS3", "Next.js", "Redux", "Tailwind CSS"],
        "backend": ["Node.js", "Django", "Spring Boot", "FastAPI", "PostgreSQL", "Redis", "Kafka", "Microservices"],
        "certifications": ["AWS Certified Developer", "Oracle Certified Java Professional", "Meta Full-Stack Engineer"]
    },
    "Data_Science_AI": {
        "core": ["Python", "Machine Learning", "Deep Learning", "Statistics", "PyTorch", "TensorFlow", "Scikit-Learn", "Pandas", "NumPy"],
        "specialized": ["NLP", "Computer Vision", "LLMs", "RAG", "Transformers", "SQL", "Feature Engineering", "MLOps"],
        "data_engineering": ["Spark", "Airflow", "Snowflake", "Databricks", "dbt", "Hadoop"],
        "certifications": ["AWS Machine Learning Specialty", "TensorFlow Developer Certificate", "Google Professional Data Engineer"]
    },
    "Cloud_DevOps": {
        "core": ["Linux", "Bash", "Docker", "Kubernetes", "Terraform", "CI/CD", "GitLab CI", "GitHub Actions"],
        "cloud": ["AWS", "Azure", "GCP", "Ansible", "Helm", "Prometheus", "Grafana", "Networking"],
        "certifications": ["AWS Certified Solutions Architect", "CKA (Certified Kubernetes Administrator)", "HashiCorp Terraform Associate"]
    },
    "Cybersecurity": {
        "core": ["Network Security", "Penetration Testing", "Vulnerability Assessment", "SIEM", "Incident Response", "Linux", "Python"],
        "specialized": ["Wireshark", "Metasploit", "Cryptography", "Identity & Access Management", "SOC", "Zero Trust"],
        "certifications": ["CISSP", "CompTIA Security+", "CEH (Certified Ethical Hacker)", "CISM"]
    },
    "Product_Management": {
        "core": ["Product Roadmap", "Agile/Scrum", "User Research", "Data Analytics", "SQL", "A/B Testing", "KPI Tracking"],
        "specialized": ["Wireframing", "Figma", "Jira", "Go-to-Market Strategy", "Stakeholder Management"],
        "certifications": ["PMP (Project Management Professional)", "Certified Scrum Product Owner (CSPO)", "Pragmatic Institute Certified"]
    }
}

FIRST_NAMES = [
    "Alex", "Jordan", "Priya", "Chen", "Elena", "Marcus", "Amina", "David",
    "Sophia", "Rohan", "Liam", "Mei", "Carlos", "Fatima", "Gabriel", "Ananya",
    "Lucas", "Zoe", "Dmitri", "Sarah", "Kavita", "Mateo", "Leila", "Hiroshi"
]
LAST_NAMES = [
    "Sharma", "Chen", "Patel", "Smith", "Johnson", "Rodriguez", "Kim", "Gupta",
    "Ivanov", "Al-Mansoor", "Watanabe", "Muller", "O'Connor", "Silva", "Williams",
    "Natarajan", "Kowalski", "Santos", "Zhang", "Popov"
]

DEGREES = [
    ("B.S. Computer Science", 2),
    ("B.E. Information Technology", 2),
    ("B.S. Data Science", 2),
    ("B.S. Electrical Engineering", 2),
    ("M.S. Computer Science", 3),
    ("M.S. Artificial Intelligence", 3),
    ("M.S. Data Science", 3),
    ("M.S. Software Engineering", 3),
    ("Ph.D. Computer Science", 4),
    ("Ph.D. Machine Learning", 4),
    ("Associate Degree & Bootcamp", 1)
]

LOCATIONS = ["San Francisco, CA", "New York, NY", "Austin, TX", "Seattle, WA", "Boston, MA", "Remote, US"]
REMOTE_PREFS = ["remote_only", "hybrid", "onsite"]
SENIORITY_LEVELS = ["Junior", "Mid", "Senior", "Lead"]


def generate_candidate(candidate_id: str, seed: int = 42) -> CandidateProfile:
    rng = random.Random(seed)
    name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
    domain = rng.choice(list(DOMAIN_SKILLS.keys()))
    tax = DOMAIN_SKILLS[domain]

    # Degree & Experience alignment
    deg_name, deg_tier = rng.choice(DEGREES)

    # Determine seniority from experience
    exp_factor = rng.random()
    if exp_factor < 0.25:
        years_exp = round(rng.uniform(0.5, 2.5), 1)
        seniority = "Junior"
    elif exp_factor < 0.65:
        years_exp = round(rng.uniform(2.5, 5.5), 1)
        seniority = "Mid"
    elif exp_factor < 0.90:
        years_exp = round(rng.uniform(5.5, 9.0), 1)
        seniority = "Senior"
    else:
        years_exp = round(rng.uniform(9.0, 15.0), 1)
        seniority = "Lead"

    # Skills selection
    core_skills = rng.sample(tax["core"], k=min(len(tax["core"]), rng.randint(4, 7)))
    special_key = [k for k in tax.keys() if k not in ["core", "certifications"]][0]
    special_skills = rng.sample(tax[special_key], k=min(len(tax[special_key]), rng.randint(2, 5)))
    skills = tuple(sorted(list(set(core_skills + special_skills))))

    # Certifications
    certs = []
    if rng.random() > 0.4 and "certifications" in tax:
        certs.append(rng.choice(tax["certifications"]))
        if rng.random() > 0.7:
            second_cert = rng.choice(tax["certifications"])
            if second_cert not in certs:
                certs.append(second_cert)

    # Salary expectation based on seniority
    salary_bases = {"Junior": 85000, "Mid": 120000, "Senior": 165000, "Lead": 210000}
    base = salary_bases[seniority]
    expected_salary = int(base * rng.uniform(0.9, 1.25) // 5000 * 5000)

    location = rng.choice(LOCATIONS)
    remote = rng.choice(REMOTE_PREFS)

    return CandidateProfile(
        id=candidate_id,
        name=name,
        domain=domain,
        degree=deg_name,
        degree_tier=deg_tier,
        years_experience=years_exp,
        skills=skills,
        certifications=tuple(certs),
        expected_salary=expected_salary,
        preferred_location=location,
        remote_preference=remote,
        seniority_level=seniority
    )


def generate_job(job_id: str, seed: int = 100) -> JobDescription:
    rng = random.Random(seed)
    domain = rng.choice(list(DOMAIN_SKILLS.keys()))
    tax = DOMAIN_SKILLS[domain]

    seniority = rng.choice(SENIORITY_LEVELS)
    seniority_exp_map = {
        "Junior": (1, 1.0, (80000, 110000)),
        "Mid": (2, 3.0, (115000, 150000)),
        "Senior": (2, 5.0, (155000, 195000)),
        "Lead": (3, 8.0, (195000, 260000))
    }
    min_deg, min_exp, sal_range = seniority_exp_map[seniority]

    title_prefixes = {"Junior": "Junior ", "Mid": "", "Senior": "Senior ", "Lead": "Lead / Principal "}
    domain_titles = {
        "Software_Engineering": "Software Engineer",
        "Data_Science_AI": "AI / Machine Learning Engineer",
        "Cloud_DevOps": "DevOps & Cloud Engineer",
        "Cybersecurity": "Cybersecurity Specialist",
        "Product_Management": "Technical Product Manager"
    }
    title = f"{title_prefixes[seniority]}{domain_titles[domain]}"

    # Required skills (subset of core)
    num_req = rng.randint(3, 5)
    req_skills = tuple(sorted(rng.sample(tax["core"], k=min(len(tax["core"]), num_req))))

    # Optional skills
    special_key = [k for k in tax.keys() if k not in ["core", "certifications"]][0]
    num_opt = rng.randint(2, 4)
    opt_skills = tuple(sorted(rng.sample(tax[special_key], k=min(len(tax[special_key]), num_opt))))

    location = rng.choice(LOCATIONS)
    remote_allowed = rng.random() > 0.35

    return JobDescription(
        id=job_id,
        title=title,
        domain=domain,
        min_degree_tier=min_deg,
        min_experience=min_exp,
        required_skills=req_skills,
        optional_skills=opt_skills,
        salary_range=sal_range,
        location=location,
        remote_allowed=remote_allowed,
        seniority_level=seniority
    )


def generate_dataset(num_candidates: int, num_jobs: int, base_seed: int = 42) -> Tuple[List[CandidateProfile], List[JobDescription]]:
    candidates = [
        generate_candidate(f"CAND_{i:04d}", seed=base_seed + i * 3)
        for i in range(1, num_candidates + 1)
    ]
    jobs = [
        generate_job(f"JOB_{j:04d}", seed=base_seed + 10000 + j * 7)
        for j in range(1, num_jobs + 1)
    ]
    return candidates, jobs


def save_dataset_to_json(candidates: List[CandidateProfile], jobs: List[JobDescription], output_dir: str):
    os.makedirs(output_dir, exist_ok=True)
    cands_data = [c.__dict__ for c in candidates]
    jobs_data = [j.__dict__ for j in jobs]

    with open(os.path.join(output_dir, "resumes.json"), "w", encoding="utf-8") as f:
        json.dump(cands_data, f, indent=2)

    with open(os.path.join(output_dir, "job_descriptions.json"), "w", encoding="utf-8") as f:
        json.dump(jobs_data, f, indent=2)


def load_dataset_from_json(data_dir: str) -> Tuple[List[CandidateProfile], List[JobDescription]]:
    cand_file = os.path.join(data_dir, "resumes.json")
    job_file = os.path.join(data_dir, "job_descriptions.json")

    with open(cand_file, "r", encoding="utf-8") as f:
        cands_raw = json.load(f)
    with open(job_file, "r", encoding="utf-8") as f:
        jobs_raw = json.load(f)

    candidates = [
        CandidateProfile(
            id=c["id"],
            name=c["name"],
            domain=c["domain"],
            degree=c["degree"],
            degree_tier=c["degree_tier"],
            years_experience=c["years_experience"],
            skills=tuple(c["skills"]),
            certifications=tuple(c["certifications"]),
            expected_salary=c["expected_salary"],
            preferred_location=c["preferred_location"],
            remote_preference=c["remote_preference"],
            seniority_level=c["seniority_level"]
        )
        for c in cands_raw
    ]

    jobs = [
        JobDescription(
            id=j["id"],
            title=j["title"],
            domain=j["domain"],
            min_degree_tier=j["min_degree_tier"],
            min_experience=j["min_experience"],
            required_skills=tuple(j["required_skills"]),
            optional_skills=tuple(j["optional_skills"]),
            salary_range=tuple(j["salary_range"]),
            location=j["location"],
            remote_allowed=j["remote_allowed"],
            seniority_level=j["seniority_level"]
        )
        for j in jobs_raw
    ]

    return candidates, jobs

