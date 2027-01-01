"""Resume interrupted runs from their latest persisted checkpoint."""

import sqlite3

from app.agents.runner import LangGraphAgentRunner
from app.agents.state import ResearchState
from app.core.security import Actor
from app.repositories import checkpoints as checkpoint_repo


def next_resume_node(last_node: str) -> str:
    """Return the node following last_node, or 'verifier' if already at the end."""
    order = LangGraphAgentRunner.NODE_ORDER
    if last_node not in order:
        return "validate"
    index = order.index(last_node)
    return order[min(index + 1, len(order) - 1)]


def resume_run(
    connection: sqlite3.Connection,
    run_id: str,
    actor: Actor,
    runner: LangGraphAgentRunner,
) -> ResearchState | None:
    """Load the latest checkpoint and resume from the next node."""
    checkpoint = checkpoint_repo.load_latest_checkpoint(connection, run_id, actor)
    if checkpoint is None:
        return None
    last_node, state = checkpoint
    start_node = next_resume_node(last_node)
    result = runner.run_from(state, start_node)
    checkpoint_repo.save_checkpoint(connection, run_id, start_node, result)
    return result
