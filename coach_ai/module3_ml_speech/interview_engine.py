"""
Module 3: Personalized Interview Preparation Engine
Generates customized interview questions tailored to candidate resume gaps,
manages mock interview sessions, and provides personalized coaching feedback.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
from coach_ai.module1_search.agent_environment import CandidateProfile, JobDescription
from coach_ai.module3_ml_speech.speech_evaluator import SpeechCommunicationEvaluator


@dataclass
class InterviewQuestion:
    id: str
    category: str        # "Technical_DeepDive", "Skill_Gap_Mitigation", "Behavioral_STAR", "System_Design"
    target_skill_or_gap: str
    question_text: str
    model_answer: str
    expected_keywords: List[str]
    rationale: str


QUESTION_BANK = {
    "python": {
        "question": "Can you explain how Python manages memory, specifically focusing on reference counting and cyclic garbage collection, and how you avoid memory leaks in long-running services?",
        "model_answer": "In Python, memory management combines reference counting with a generational cyclic garbage collector. Every object tracks its reference count; when it reaches zero, memory is deallocated immediately. For circular references, Python's GC runs in three generations, inspecting object references using a doubly-linked list. In long-running microservices, we prevent memory leaks by avoiding global mutable collections, using weak references with weakref, properly closing database connections, and profiling memory with objgraph or tracemalloc.",
        "keywords": ["reference counting", "garbage collection", "cyclic", "generations", "memory leaks", "weakref", "tracemalloc"]
    },
    "pytorch": {
        "question": "How do you optimize distributed training of deep neural networks using PyTorch, and what strategies do you apply when encountering gradient explosion or CUDA out-of-memory errors?",
        "model_answer": "When training distributed deep learning models in PyTorch, we utilize DistributedDataParallel (DDP) with NCCL backend for multi-GPU scaling. To mitigate CUDA OOM errors, we apply mixed-precision training (torch.cuda.amp.autocast), gradient accumulation, gradient checkpointing, and AdamW optimizer offloading with ZeRO (FSDP). For gradient explosion, we enforce gradient clipping using torch.nn.utils.clip_grad_norm_ and implement learning rate warmup with cosine decay.",
        "keywords": ["distributeddataparallel", "ddp", "gradient clipping", "mixed precision", "cuda oom", "gradient checkpointing", "fsdp"]
    },
    "machine learning": {
        "question": "Explain how you handle extreme class imbalance in tabular or text classification tasks, and how you evaluate model performance beyond raw accuracy.",
        "model_answer": "In class-imbalanced datasets, raw accuracy is deceptive. I address imbalance through algorithmic adjustments such as focal loss or class-weighted loss matrices, and resampling strategies like SMOTE or stratified downsampling. For evaluation, I rely on Precision-Recall AUC (PR-AUC), stratified F1-score, and cost-sensitive confusion matrix analysis rather than ROC-AUC or accuracy.",
        "keywords": ["class imbalance", "focal loss", "smote", "precision-recall", "f1-score", "resampling", "confusion matrix"]
    },
    "system design": {
        "question": "Describe how you would design a high-throughput, low-latency notification and messaging service that handles millions of events per second with at-least-once delivery.",
        "model_answer": "I would design an event-driven microservices architecture utilizing Apache Kafka as the distributed message broker with partitioned topics for horizontal scalability. Producers publish idempotently with unique event UUIDs. Downstream consumers in consumer groups process events asynchronously, persisting state to PostgreSQL with Redis caching for user notification preferences. Dead letter queues (DLQs) handle transient failures with exponential backoff retries, ensuring at-least-once delivery and end-to-end observability via Prometheus.",
        "keywords": ["kafka", "microservices", "partitioned", "idempotent", "redis", "dead letter queue", "at-least-once", "throughput"]
    },
    "docker": {
        "question": "How do you design multi-stage Docker builds to minimize production container attack surface and image size, and how do you enforce container security?",
        "model_answer": "I implement multi-stage Dockerfiles where dependencies and binaries are compiled in a heavy build stage, and only the stripped artifact is copied into a minimal distroless or Alpine runtime image. Container security is enforced by running as a non-root user, specifying read-only root filesystems, dropping unnecessary Linux capabilities, scanning image CVEs with Trivy, and signing artifacts with Sigstore Cosign.",
        "keywords": ["multi-stage", "distroless", "non-root", "attack surface", "trivy", "cve", "minimal", "security"]
    },
    "kubernetes": {
        "question": "Explain how Kubernetes Horizontal Pod Autoscaler (HPA) works, how you configure readiness and liveness probes, and your strategy for zero-downtime rolling updates.",
        "model_answer": "Kubernetes HPA scales pod replicas based on observed CPU, memory, or custom metrics from the Metrics Server. Readiness probes determine when a pod can accept traffic, while liveness probes restart failing containers. For zero-downtime rollouts, we configure maxSurge and maxUnavailable in the Deployment spec, coupled with graceful termination (preStop hooks and SIGTERM handling) so pods finish in-flight requests before traffic shifting.",
        "keywords": ["horizontal pod autoscaler", "hpa", "readiness probe", "liveness probe", "rolling update", "maxsurge", "graceful termination"]
    },
    "network security": {
        "question": "Walk me through how you conduct an incident response investigation when a potential unauthorized data exfiltration alert is flagged by your SIEM.",
        "model_answer": "Following the NIST incident response lifecycle: First, Preparation and Identification: correlate SIEM alerts with firewall, DNS, and NetFlow telemetry to confirm indicator of compromise (IoC) and isolate affected host endpoints from the network. Second, Containment: revoke compromised IAM credentials and block outbound C2 IPs. Third, Eradication and Recovery: extract memory dump for forensic analysis, patch vulnerabilities, and restore clean backups. Finally, Post-Incident: compile timeline, root-cause analysis, and refine detection rules.",
        "keywords": ["siem", "incident response", "ioc", "containment", "telemetry", "isolation", "forensic", "nist"]
    },
    "product roadmap": {
        "question": "How do you prioritize competing engineering and stakeholder feature requests when resources are constrained, and how do you measure product success?",
        "model_answer": "I apply the RICE scoring model (Reach, Impact, Confidence, Effort) alongside Kano analysis to objectively prioritize feature candidates. I align quarterly roadmap themes directly to high-level company OKRs. Success is measured using leading indicators like user engagement and activation rates, alongside lagging metrics such as Net Promoter Score (NPS), retention cohorts, and revenue conversion.",
        "keywords": ["rice scoring", "kano", "roadmap", "okrs", "prioritize", "retention", "stakeholders", "kpi"]
    }
}


class PersonalizedInterviewEngine:
    """
    Synthesizes custom interview questions and scores responses.
    """

    def __init__(self):
        self.speech_evaluator = SpeechCommunicationEvaluator()

    def generate_personalized_questions(
        self,
        candidate: CandidateProfile,
        target_job: JobDescription,
        max_questions: int = 4
    ) -> List[InterviewQuestion]:
        """
        Diagnoses candidate strengths and skill gaps against the target job
        and synthesizes tailored interview questions.
        """
        cand_skills = set(s.lower() for s in candidate.skills)
        job_req_skills = [s.lower() for s in target_job.required_skills]
        job_opt_skills = [s.lower() for s in target_job.optional_skills]

        missing_reqs = [s for s in job_req_skills if s not in cand_skills]
        matched_skills = [s for s in job_req_skills if s in cand_skills]

        questions: List[InterviewQuestion] = []
        q_counter = 1

        # 1. Skill Gap Question (if candidate is missing or borderline on a requirement)
        if missing_reqs:
            gap_skill = missing_reqs[0]
            if gap_skill in QUESTION_BANK:
                qb = QUESTION_BANK[gap_skill]
                questions.append(InterviewQuestion(
                    id=f"Q_{q_counter:02d}",
                    category="Skill_Gap_Mitigation",
                    target_skill_or_gap=gap_skill.title(),
                    question_text=qb["question"],
                    model_answer=qb["model_answer"],
                    expected_keywords=qb["keywords"],
                    rationale=f"Diagnosed resume gap: Job '{target_job.title}' mandates {gap_skill.title()}."
                ))
                q_counter += 1

        # 2. Core Technical Strength Question
        for skill in matched_skills:
            if skill in QUESTION_BANK and len(questions) < max_questions:
                qb = QUESTION_BANK[skill]
                questions.append(InterviewQuestion(
                    id=f"Q_{q_counter:02d}",
                    category="Technical_DeepDive",
                    target_skill_or_gap=skill.title(),
                    question_text=qb["question"],
                    model_answer=qb["model_answer"],
                    expected_keywords=qb["keywords"],
                    rationale=f"Candidate lists strong skill '{skill.title()}'; testing depth."
                ))
                q_counter += 1

        # 3. Behavioral STAR Question tailored to seniority
        if candidate.seniority_level in ["Senior", "Lead"]:
            questions.append(InterviewQuestion(
                id=f"Q_{q_counter:02d}",
                category="Behavioral_STAR",
                target_skill_or_gap="Leadership & Conflict Resolution",
                question_text="Tell me about a time when you disagreed with an architectural decision or product roadmap direction. How did you advocate your perspective and achieve alignment?",
                model_answer="In my previous role, our team faced a dilemma between building a monolithic micro-framework vs event-driven Kafka services. I was tasked with evaluating trade-offs. I organized an objective spike benchmark, gathered latency metrics, and presented a comparative trade-off matrix to leadership. We aligned on an event-driven architecture that lowered latency by 40% while preserving engineering velocity.",
                expected_keywords=["situation", "task", "action", "result", "trade-offs", "alignment", "stakeholders"],
                rationale="Probes senior engineering leadership, communication diplomacy, and technical influence."
            ))
            q_counter += 1
        else:
            questions.append(InterviewQuestion(
                id=f"Q_{q_counter:02d}",
                category="Behavioral_STAR",
                target_skill_or_gap="Problem Solving & Adaptability",
                question_text="Describe a complex technical bug or production issue you investigated. What steps did you take to diagnose the root cause and ensure long-term resilience?",
                model_answer="During a release, we experienced intermittent socket timeout exceptions in production. I took ownership of the incident, inspected APM distributed traces, and isolated the root cause to thread pool starvation in the connection manager. I applied thread pooling configurations and added automated circuit breakers, resolving the timeouts completely.",
                expected_keywords=["incident", "diagnosed", "root cause", "investigated", "implemented", "resolved"],
                rationale="Assesses analytical debugging discipline and proactive engineering resilience."
            ))
            q_counter += 1

        # 4. System Design / High-Level Architecture Question
        if len(questions) < max_questions:
            qb = QUESTION_BANK.get("system design")
            if qb:
                questions.append(InterviewQuestion(
                    id=f"Q_{q_counter:02d}",
                    category="System_Design",
                    target_skill_or_gap="System Architecture",
                    question_text=qb["question"],
                    model_answer=qb["model_answer"],
                    expected_keywords=qb["keywords"],
                    rationale="Evaluates end-to-end architectural mastery and scalability mindset."
                ))

        return questions[:max_questions]

    def evaluate_candidate_answer(
        self,
        question: InterviewQuestion,
        candidate_response: str,
        wav_audio_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Evaluates the candidate's answer for a specific question.
        """
        eval_result = self.speech_evaluator.evaluate_interview_performance(
            candidate_response=candidate_response,
            question=question.question_text,
            model_benchmark_answer=question.model_answer,
            expected_keywords=question.expected_keywords,
            wav_audio_path=wav_audio_path
        )
        eval_result["question_id"] = question.id
        eval_result["question_category"] = question.category
        eval_result["target_skill"] = question.target_skill_or_gap
        return eval_result

