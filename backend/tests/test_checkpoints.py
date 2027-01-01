"""Tests for checkpoint persistence and run resume."""

from app.agents.nodes import AgentDependencies
from app.agents.runner import LangGraphAgentRunner
from app.agents.state import ResearchState
from app.core.database import connect
from app.core.security import Actor
from app.domain.enums import RunStatus
from app.providers.mock_llm import MockLLMProvider
from app.providers.mock_search import MockSearchProvider
from app.repositories import checkpoints as checkpoint_repo
from app.repositories import runs as run_repo
from app.repositories.migrations import apply_migrations
from app.schemas.runs import CreateRunRequest
from app.services.resume import next_resume_node, resume_run


def _deps() -> AgentDependencies:
    return AgentDependencies(MockLLMProvider(), MockSearchProvider())


def test_next_resume_node() -> None:
    assert next_resume_node("validate") == "planner"
    assert next_resume_node("planner") == "researcher"
    assert next_resume_node("verifier") == "verifier"
    assert next_resume_node("unknown") == "validate"


def test_checkpointed_run_resumes_after_interruption(tmp_path) -> None:
    actor = Actor(user_id="u1", workspace_id="w1")
    runner = LangGraphAgentRunner(_deps())
    initial: ResearchState = {
        "run_id": "run-1",
        "objective": "Compare open-source LLMs",
        "constraints": CreateRunRequest(objective="Compare open-source LLMs").constraints,
        "status": RunStatus.QUEUED,
        "step_count": 0,
    }

    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        run_repo.ensure_actor(connection, actor)
        run = run_repo.insert_run(
            connection, "run-1", actor, CreateRunRequest(objective="Compare open-source LLMs")
        )
        # Simulate interruption after the planner node.
        partial = runner.run_from(initial, "validate")
        checkpoint_repo.save_checkpoint(connection, run.id, "planner", partial)

        resumed = resume_run(connection, run.id, actor, runner)
        latest = checkpoint_repo.load_latest_checkpoint(connection, run.id, actor)

    assert resumed is not None
    assert resumed["status"] == RunStatus.COMPLETED
    assert resumed["report"] is not None
    assert latest is not None
    assert latest[0] == "researcher"


def test_checkpoint_listing_is_actor_scoped(tmp_path) -> None:
    actor = Actor(user_id="u1", workspace_id="w1")
    other = Actor(user_id="u2", workspace_id="w2")
    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        run_repo.ensure_actor(connection, actor)
        run = run_repo.insert_run(
            connection, "run-1", actor, CreateRunRequest(objective="Valid objective")
        )
        checkpoint_repo.save_checkpoint(connection, run.id, "planner", {"run_id": run.id})
        assert checkpoint_repo.load_latest_checkpoint(connection, run.id, actor) is not None
        assert checkpoint_repo.load_latest_checkpoint(connection, run.id, other) is None


def test_run_with_checkpoints_persists_each_node(tmp_path) -> None:
    actor = Actor(user_id="u1", workspace_id="w1")
    saved: list[str] = []
    initial: ResearchState = {
        "run_id": "run-1",
        "objective": "Compare open-source LLMs",
        "constraints": CreateRunRequest(objective="Compare open-source LLMs").constraints,
        "status": RunStatus.QUEUED,
        "step_count": 0,
    }
    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        run_repo.ensure_actor(connection, actor)
        run = run_repo.insert_run(
            connection, "run-1", actor, CreateRunRequest(objective="Compare open-source LLMs")
        )
        result = LangGraphAgentRunner(_deps()).run_with_checkpoints(
            initial, lambda node, state: saved.append(node)
        )
        checkpoint_repo.save_checkpoint(connection, run.id, saved[-1], result)
        latest = checkpoint_repo.load_latest_checkpoint(connection, run.id, actor)

    assert saved == list(LangGraphAgentRunner.NODE_ORDER)
    assert latest is not None
    assert latest[1]["status"] == RunStatus.COMPLETED
