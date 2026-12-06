"""
Module 3: Decision Tree Resume Classifiers
Implements:
1. Standard Decision Tree (Entropy / Gini, tuned max_depth)
2. Cost-Complexity Pruned Decision Tree (optimal alpha post-pruning)
3. Random Forest Ensemble Benchmark
"""

from typing import List, Dict, Any, Tuple, Optional
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix, classification_report


class StandardDecisionTreeModel:
    """
    Model Variant 1: Standard Gini / Entropy Decision Tree.
    """

    def __init__(self, criterion: str = "gini", max_depth: Optional[int] = 12, min_samples_split: int = 5, random_state: int = 42):
        self.model = DecisionTreeClassifier(
            criterion=criterion,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            random_state=random_state
        )
        self.variant_name = f"Decision Tree (Standard, criterion={criterion}, max_depth={max_depth})"

    def fit(self, X: np.ndarray, y: np.ndarray):
        self.model.fit(X, y)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict_proba(X)

    @property
    def feature_importances_(self) -> np.ndarray:
        return self.model.feature_importances_


class CostComplexityPrunedDecisionTreeModel:
    """
    Model Variant 2: Cost-Complexity Pruned Decision Tree.
    Computes pruning path (ccp_alphas) on training set, evaluates validation error
    for each alpha, and selects the optimal pruned subtree with maximal generalization.
    """

    def __init__(self, random_state: int = 42):
        self.random_state = random_state
        self.model: Optional[DecisionTreeClassifier] = None
        self.best_alpha: float = 0.0
        self.variant_name = "Decision Tree (Cost-Complexity Pruned with Optimal Alpha)"

    def fit_with_pruning(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray
    ):
        """Find optimal ccp_alpha using validation set and train final model."""
        base_tree = DecisionTreeClassifier(random_state=self.random_state)
        path = base_tree.cost_complexity_pruning_path(X_train, y_train)
        ccp_alphas = path.ccp_alphas

        # Evaluate subtree for each alpha on validation set
        best_f1 = -1.0
        best_alpha = 0.0

        # Subsample alphas if path is very dense
        if len(ccp_alphas) > 40:
            step = len(ccp_alphas) // 40
            candidate_alphas = ccp_alphas[::step]
        else:
            candidate_alphas = ccp_alphas

        for alpha in candidate_alphas:
            if alpha < 0:
                continue
            clf = DecisionTreeClassifier(random_state=self.random_state, ccp_alpha=alpha)
            clf.fit(X_train, y_train)
            val_preds = clf.predict(X_val)
            _, _, val_f1, _ = precision_recall_fscore_support(y_val, val_preds, average="macro", zero_division=0)
            if val_f1 > best_f1:
                best_f1 = val_f1
                best_alpha = alpha

        self.best_alpha = float(best_alpha)
        # Train final pruned tree
        self.model = DecisionTreeClassifier(random_state=self.random_state, ccp_alpha=self.best_alpha)
        self.model.fit(X_train, y_train)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.model is None:
            raise RuntimeError("Model is not fitted yet.")
        return self.model.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.model is None:
            raise RuntimeError("Model is not fitted yet.")
        return self.model.predict_proba(X)

    @property
    def feature_importances_(self) -> np.ndarray:
        return self.model.feature_importances_ if self.model else np.array([])


class RandomForestBenchmarkModel:
    """
    Model Variant 3: Ensemble Benchmark (Random Forest).
    """

    def __init__(self, n_estimators: int = 100, max_depth: int = 12, random_state: int = 42):
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state
        )
        self.variant_name = f"Random Forest Ensemble (n_estimators={n_estimators})"

    def fit(self, X: np.ndarray, y: np.ndarray):
        self.model.fit(X, y)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict_proba(X)

    @property
    def feature_importances_(self) -> np.ndarray:
        return self.model.feature_importances_


def compute_classification_metrics(y_true: np.ndarray, y_pred: np.ndarray, class_names: List[str]) -> Dict[str, Any]:
    acc = accuracy_score(y_true, y_pred)
    prec_macro, rec_macro, f1_macro, _ = precision_recall_fscore_support(y_true, y_pred, average="macro", zero_division=0)
    prec_wt, rec_wt, f1_wt, _ = precision_recall_fscore_support(y_true, y_pred, average="weighted", zero_division=0)
    cm = confusion_matrix(y_true, y_pred, labels=class_names)
    report_dict = classification_report(y_true, y_pred, labels=class_names, output_dict=True, zero_division=0)

    return {
        "accuracy": round(float(acc), 4),
        "precision_macro": round(float(prec_macro), 4),
        "recall_macro": round(float(rec_macro), 4),
        "f1_macro": round(float(f1_macro), 4),
        "precision_weighted": round(float(prec_wt), 4),
        "recall_weighted": round(float(rec_wt), 4),
        "f1_weighted": round(float(f1_wt), 4),
        "confusion_matrix": cm.tolist(),
        "classification_report": report_dict
    }

