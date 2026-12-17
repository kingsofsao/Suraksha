"""Baseline ML stage: TF-IDF + Logistic Regression for both the label
(Safe/Suspicious/Phishing/Spam) and urgency (Critical/Urgent/Normal)
dimensions, trained independently so they can disagree (a phishing email can
still look urgent, a safe email can still be urgent). Evaluated with
precision/recall/F1 (macro) and a confusion matrix per dimension -- never
fabricated, always computed from an actual held-out split."""
import argparse
import json
import os

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer

from app.ml.dataset import load_dataset

DIMENSIONS = ["label", "urgency"]


def _train_one(texts: list[str], labels: list[str]) -> tuple[Pipeline, dict]:
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, stratify=labels, random_state=42
    )
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
        ("clf", LogisticRegression(max_iter=1000)),
    ])
    pipeline.fit(x_train, y_train)
    y_pred = pipeline.predict(x_test)
    labels_sorted = sorted(set(labels))
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_test, y_pred, average="macro", zero_division=0
    )
    cm = confusion_matrix(y_test, y_pred, labels=labels_sorted)
    metrics = {
        "precision": float(precision),
        "recall": float(recall),
        "f1": float(f1),
        "confusion_matrix": cm.tolist(),
        "labels": labels_sorted,
        "test_size": len(y_test),
    }
    return pipeline, metrics


def train_and_evaluate(dataset_path: str, output_dir: str) -> dict:
    rows = load_dataset(dataset_path)
    texts = [r["text"] for r in rows]
    os.makedirs(output_dir, exist_ok=True)
    all_metrics = {}
    for dimension in DIMENSIONS:
        y = [r[dimension] for r in rows]
        pipeline, metrics = _train_one(texts, y)
        joblib.dump(pipeline, os.path.join(output_dir, f"{dimension}_model.joblib"))
        all_metrics[dimension] = metrics
    with open(os.path.join(output_dir, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(all_metrics, f, indent=2)
    return all_metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default=os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_training_data.csv"))
    parser.add_argument("--output-dir", default=os.path.join(os.path.dirname(__file__), "..", "..", "models"))
    args = parser.parse_args()
    result = train_and_evaluate(args.dataset, args.output_dir)
    for dim, m in result.items():
        print(f"[{dim}] precision={m['precision']:.3f} recall={m['recall']:.3f} f1={m['f1']:.3f} (n_test={m['test_size']})")
