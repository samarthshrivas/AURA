"""Tests for the evaluation dataset and runner."""

from app.services.evaluation import EvalCase, load_dataset, run_case, run_evaluation


def test_dataset_loads_versioned_cases() -> None:
    cases = load_dataset()
    assert len(cases) >= 3
    assert all(case.objective for case in cases)


def test_run_case_is_reproducible_and_citation_valid() -> None:
    case = EvalCase(id="test-1", objective="Compare open-source LLMs")
    first = run_case(case)
    second = run_case(case)

    assert first.completed is True
    assert first.citation_validity == 1.0
    assert first.unsupported_claims == 0
    assert first.source_count >= 1
    assert first.case_id == second.case_id
    assert first.citation_validity == second.citation_validity


def test_run_evaluation_reports_aggregate_metrics() -> None:
    metrics = run_evaluation([EvalCase(id="t1", objective="Valid objective")])

    assert metrics["case_count"] == 1
    assert metrics["task_completion"] == 1.0
    assert metrics["citation_validity"] == 1.0
    assert metrics["unsupported_claims"] == 0
    assert metrics["median_duration_ms"] >= 0
