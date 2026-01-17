"""Model evaluation utilities."""

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional


@dataclass
class EvalCase:
    """Single evaluation case."""

    id: str
    image_paths: list[str]
    prompt: str
    expected: Optional[str] = None
    category: str = "general"
    metadata: Optional[dict] = None


@dataclass
class EvalResult:
    """Result of evaluating a single case."""

    case_id: str
    predicted: str
    expected: Optional[str]
    latency_ms: float
    rouge_l: Optional[float] = None
    manual_score: Optional[int] = None  # 1-5 scale
    notes: Optional[str] = None


def load_eval_cases(path: Path) -> list[EvalCase]:
    """Load evaluation cases from JSON file."""
    with open(path) as f:
        data = json.load(f)

    cases = []
    for item in data:
        cases.append(EvalCase(**item))
    return cases


def save_results(results: list[EvalResult], path: Path) -> None:
    """Save evaluation results to JSON."""
    with open(path, "w") as f:
        json.dump([asdict(r) for r in results], f, indent=2)


def compute_rouge_l(predicted: str, reference: str) -> float:
    """Compute ROUGE-L score between predicted and reference text."""
    try:
        from rouge_score import rouge_scorer

        scorer = rouge_scorer.RougeScorer(["rougeL"], use_stemmer=True)
        scores = scorer.score(reference, predicted)
        return scores["rougeL"].fmeasure
    except ImportError:
        print("Warning: rouge_score not installed")
        return 0.0


def compute_metrics(results: list[EvalResult]) -> dict:
    """Compute aggregate metrics from evaluation results."""
    metrics = {
        "total_cases": len(results),
        "avg_latency_ms": 0.0,
        "avg_rouge_l": 0.0,
        "avg_manual_score": 0.0,
    }

    if not results:
        return metrics

    latencies = [r.latency_ms for r in results]
    metrics["avg_latency_ms"] = sum(latencies) / len(latencies)

    rouge_scores = [r.rouge_l for r in results if r.rouge_l is not None]
    if rouge_scores:
        metrics["avg_rouge_l"] = sum(rouge_scores) / len(rouge_scores)

    manual_scores = [r.manual_score for r in results if r.manual_score is not None]
    if manual_scores:
        metrics["avg_manual_score"] = sum(manual_scores) / len(manual_scores)

    return metrics
