"""Request context and ownership primitives.

Authentication is deferred; the dev actor is a documented placeholder until auth
is introduced. All repository queries remain scoped to an explicit actor.
"""

import os
from dataclasses import dataclass

DEFAULT_DEV_USER_ID = "00000000-0000-4000-8000-000000000001"
DEFAULT_DEV_WORKSPACE_ID = "00000000-0000-4000-8000-000000000002"


@dataclass(frozen=True)
class Actor:
    user_id: str
    workspace_id: str


def get_current_actor() -> Actor:
    """Return the current actor (dev placeholder until auth is implemented)."""
    return Actor(
        user_id=os.environ.get("AURA_DEV_USER_ID", DEFAULT_DEV_USER_ID),
        workspace_id=os.environ.get("AURA_DEV_WORKSPACE_ID", DEFAULT_DEV_WORKSPACE_ID),
    )
