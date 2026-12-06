"""
Module 3: Resume Classifier Training & Validation Pipeline
Trains and evaluates multiple Decision Tree model variants using reproducible
splits, reporting Accuracy, Precision, Recall, and F1-score.
"""

import os
import random
import pickle
from typing import List, Dict, Any, Tuple
import numpy as np
from sklearn.model_selection import train_test_split

from coach_ai.module1_search.dataset_generator import DOMAIN_SKILLS, DEGREES, SENIORITY_LEVELS
from coach_ai.module3_ml_speech.nlp_pipeline import ResumeFeaturePipeline
from coach_ai.module3_ml_speech.resume_classifier import (
    StandardDecisionTreeModel, CostComplexityPrunedDecisionTreeModel,
    RandomForestBenchmarkModel, compute_classification_metrics
)


def synthesize_resume_text_corpus(num_samples: int = 600, seed: int = 42) -> Tuple[List[str], List[str], List[Dict[str, Any]]]:
    """
    Synthesize realistic resume texts and structured metadata across 5 domains.
    """
    rng = random.Random(seed)
    texts: List[str] = []
    labels: List[str] = []
    metadata_list: List[Dict[str, Any]] = []

    domains = list(DOMAIN_SKILLS.keys())

    templates = {
        "Software_Engineering": [
            "Experienced software engineer proficient in {skills}. Built scalable microservices, backend APIs with high throughput, and robust frontend user interfaces using modern design patterns. Maintained production databases and CI/CD pipelines.",
            "Fullstack developer with strong foundation in {skills}. Designed RESTful endpoints, optimized SQL queries, and integrated message queues for distributed event-driven systems.",
            "Backend engineer specializing in {skills}. Focused on clean architecture, algorithmic problem solving, concurrency, and high-performance server architectures."
        ],
        "Data_Science_AI": [
            "Machine learning specialist with deep expertise in {skills}. Researched, fine-tuned, and deployed transformer neural networks, NLP pipelines, and computer vision models.",
            "Data scientist focused on {skills}. Conducted statistical modeling, predictive analytics, feature engineering, and automated ETL workflows to deliver business intelligence.",
            "AI researcher and engineer proficient in {skills}. Built generative AI prototypes, RAG systems, and distributed training pipelines using PyTorch and cloud accelerators."
        ],
        "Cloud_DevOps": [
            "DevOps and Cloud infrastructure engineer experienced in {skills}. Automated multi-cloud environments using Infrastructure as Code (Terraform) and orchestrated containerized clusters with Kubernetes.",
            "Site Reliability Engineer (SRE) skilled in {skills}. Designed resilient CI/CD pipelines, automated incident response, and maintained observability platforms using Prometheus and Grafana.",
            "Cloud architect specializing in {skills}. Implemented Zero Trust cloud security, automated Kubernetes rollouts, and optimized cloud spend across AWS and Azure."
        ],
        "Cybersecurity": [
            "Information security analyst specializing in {skills}. Performed penetration testing, vulnerability management, SIEM log analysis, and incident response under NIST standards.",
            "Cybersecurity engineer proficient in {skills}. Hardened enterprise networks, implemented Identity and Access Management (IAM), and executed red-team intrusion simulations.",
            "Security specialist experienced in {skills}. Managed threat detection platforms, cryptographic key infrastructure, and compliance auditing for enterprise environments."
        ],
        "Product_Management": [
            "Technical product manager with expertise in {skills}. Led cross-functional agile development squads, formulated product vision, roadmaps, and executed user experience research.",
            "Product lead focused on {skills}. Managed feature lifecycles, prioritized backlogs with Jira, tracked core KPIs, and ran data-driven A/B experimentation programs.",
            "Growth product manager proficient in {skills}. Aligned business strategy with engineering execution, conducted customer discovery, and launched enterprise SaaS features."
        ]
    }

    for i in range(num_samples):
        domain = domains[i % len(domains)]
        tax = DOMAIN_SKILLS[domain]

        # Sample skills
        chosen_skills = rng.sample(tax["core"], k=min(len(tax["core"]), rng.randint(4, 7)))
        special_key = [k for k in tax.keys() if k not in ["core", "certifications"]][0]
        chosen_skills += rng.sample(tax[special_key], k=min(len(tax[special_key]), rng.randint(2, 4)))

        # Metadata
        deg_name, deg_tier = rng.choice(DEGREES)
        years_exp = round(rng.uniform(0.5, 14.0), 1)
        certs = [rng.choice(tax.get("certifications", []))] if rng.random() > 0.4 else []

        template = rng.choice(templates[domain])
        skills_str = ", ".join(chosen_skills)
        resume_text = template.format(skills=skills_str)
        resume_text += f" Holds a {deg_name} with {years_exp} years of industry experience."
        if certs:
            resume_text += f" Certified in {certs[0]}."

        texts.append(resume_text)
        labels.append(domain)
        metadata_list.append({
            "years_experience": years_exp,
            "degree_tier": deg_tier,
            "certifications": certs,
            "skills": chosen_skills
        })

    return texts, labels, metadata_list


def train_and_evaluate_resume_models(
    num_samples: int = 600,
    save_dir: str = "coach_ai/data"
) -> Dict[str, Any]:
    print("=" * 70)
    print("Coach AI - Module 3: Decision Tree Resume Classification Training")
    print(f"Generating reproducible corpus of {num_samples} resumes across 5 domains...")
    print("=" * 70)

    texts, labels, metadata = synthesize_resume_text_corpus(num_samples=num_samples, seed=42)
    class_names = sorted(list(set(labels)))

    # Reproducible Split: 70% Train, 15% Validation, 15% Test
    X_train_txt, X_temp_txt, y_train, y_temp, m_train, m_temp = train_test_split(
        texts, labels, metadata, test_size=0.30, random_state=42, stratify=labels
    )
    X_val_txt, X_test_txt, y_val, y_test, m_val, m_test = train_test_split(
        X_temp_txt, y_temp, m_temp, test_size=0.50, random_state=42, stratify=y_temp
    )

    print(f"Dataset split: Train={len(X_train_txt)}, Validation={len(X_val_txt)}, Test={len(X_test_txt)}")

    # Fit NLP Feature Pipeline
    pipeline = ResumeFeaturePipeline(max_tfidf_features=250)
    X_train = pipeline.fit_transform(X_train_txt, m_train)
    X_val = pipeline.transform(X_val_txt, m_val)
    X_test = pipeline.transform(X_test_txt, m_test)

    results: Dict[str, Any] = {}

    # 1. Model Variant 1: Standard Decision Tree
    print("\n[*] Training Model Variant 1: Standard Decision Tree...")
    dt_std = StandardDecisionTreeModel(criterion="gini", max_depth=10, random_state=42)
    dt_std.fit(X_train, np.array(y_train))
    preds_std = dt_std.predict(X_test)
    metrics_std = compute_classification_metrics(np.array(y_test), preds_std, class_names)
    results["Decision_Tree_Standard"] = {
        "variant": dt_std.variant_name,
        "metrics": metrics_std
    }
    print(f"    Accuracy: {metrics_std['accuracy']:.4f} | F1 (Macro): {metrics_std['f1_macro']:.4f} | F1 (Weighted): {metrics_std['f1_weighted']:.4f}")

    # 2. Model Variant 2: Cost-Complexity Pruned Decision Tree
    print("\n[*] Training Model Variant 2: Cost-Complexity Pruned Decision Tree...")
    dt_pruned = CostComplexityPrunedDecisionTreeModel(random_state=42)
    dt_pruned.fit_with_pruning(X_train, np.array(y_train), X_val, np.array(y_val))
    preds_pruned = dt_pruned.predict(X_test)
    metrics_pruned = compute_classification_metrics(np.array(y_test), preds_pruned, class_names)
    results["Decision_Tree_Pruned"] = {
        "variant": dt_pruned.variant_name,
        "best_ccp_alpha": dt_pruned.best_alpha,
        "metrics": metrics_pruned
    }
    print(f"    Optimal ccp_alpha: {dt_pruned.best_alpha:.6f}")
    print(f"    Accuracy: {metrics_pruned['accuracy']:.4f} | F1 (Macro): {metrics_pruned['f1_macro']:.4f} | F1 (Weighted): {metrics_pruned['f1_weighted']:.4f}")

    # 3. Model Variant 3: Random Forest Ensemble Benchmark
    print("\n[*] Training Model Variant 3: Random Forest Ensemble Benchmark...")
    rf_bench = RandomForestBenchmarkModel(n_estimators=100, max_depth=12, random_state=42)
    rf_bench.fit(X_train, np.array(y_train))
    preds_rf = rf_bench.predict(X_test)
    metrics_rf = compute_classification_metrics(np.array(y_test), preds_rf, class_names)
    results["Random_Forest_Benchmark"] = {
        "variant": rf_bench.variant_name,
        "metrics": metrics_rf
    }
    print(f"    Accuracy: {metrics_rf['accuracy']:.4f} | F1 (Macro): {metrics_rf['f1_macro']:.4f} | F1 (Weighted): {metrics_rf['f1_weighted']:.4f}")

    # Extract Top Features from Best Decision Tree
    feature_names = list(pipeline.vectorizer.get_feature_names_out()) + [
        "years_experience", "degree_tier", "num_certs", "skill_count", "word_count_norm",
        "density_se", "density_ai", "density_devops", "density_sec", "density_pm"
    ]
    importances = dt_pruned.feature_importances_
    top_indices = np.argsort(importances)[::-1][:15]
    top_features = [{"feature": feature_names[idx], "importance": round(float(importances[idx]), 4)} for idx in top_indices if importances[idx] > 0]
    results["top_features"] = top_features

    # Save artifacts for UI and CLI
    os.makedirs(save_dir, exist_ok=True)
    artifacts = {
        "pipeline": pipeline,
        "dt_standard": dt_std,
        "dt_pruned": dt_pruned,
        "rf_benchmark": rf_bench,
        "class_names": class_names,
        "feature_names": feature_names,
        "benchmark_results": results
    }
    model_path = os.path.join(save_dir, "classifier_models.pkl")
    with open(model_path, "wb") as f:
        pickle.dump(artifacts, f)
    print(f"\n[+] Trained models and pipeline saved to {model_path}")

    return results


if __name__ == "__main__":
    train_and_evaluate_resume_models()

