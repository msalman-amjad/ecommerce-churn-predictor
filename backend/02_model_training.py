"""Fit logistic regression and evaluate on the later retail cohort."""

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

ROOT = Path(__file__).resolve().parent
FEATURES = ["days_since_purchase", "order_count", "total_spend"]
TARGET = "inactive_next_90_days"


def logistic_model():
    return make_pipeline(FunctionTransformer(np.log1p), StandardScaler(), LogisticRegression())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "customer_cohorts.csv")
    parser.add_argument("--model", type=Path, default=ROOT / "churn_model.pkl")
    parser.add_argument("--metrics", type=Path, default=ROOT / "model_metrics.json")
    args = parser.parse_args()
    data = pd.read_csv(args.data)
    train = data.loc[data["split"] == "train"]
    test = data.loc[data["split"] == "test"]
    metrics = {
        "train_customers": len(train),
        "test_customers": len(test),
        "test_inactivity_rate": float(test[TARGET].mean()),
        "median_test_orders": float(test["order_count"].median()),
        "models": {},
    }
    for name, columns, model in [
        ("prior_baseline", FEATURES, DummyClassifier(strategy="prior")),
        ("recency_only", ["days_since_purchase"], logistic_model()),
        ("recency_and_spend", ["days_since_purchase", "total_spend"], logistic_model()),
        ("rfm", FEATURES, logistic_model()),
    ]:
        model.fit(train[columns], train[TARGET])
        scores = model.predict_proba(test[columns])[:, 1]
        metrics["models"][name] = {
            "roc_auc": roc_auc_score(test[TARGET], scores),
            "average_precision": average_precision_score(test[TARGET], scores),
            "accuracy_at_half": accuracy_score(test[TARGET], scores >= 0.5),
            "brier": brier_score_loss(test[TARGET], scores),
        }
        if name == "rfm":
            joblib.dump(model, args.model, compress=3)

    report = json.dumps(metrics, indent=2)
    args.metrics.write_text(report + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
