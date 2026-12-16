"""agentic_npc: data-driven agentic NPC brains + dev tools (validate, simulate, inspect, diff).

Stable API (other tools such as world_build import these)::

    from agentic_npc import (SCHEMA_PATH, SCHEMA_VERSION, load_schema, load_definition, load_definitions,
                             validate_definition, instantiate_archetype, list_archetypes, World, simulate)
"""
__version__ = "1.0.0"

from .definition import (SCHEMA_PATH, SCHEMA_VERSION, definition_hash, instantiate_archetype,  # noqa: E402
                         list_archetypes, load_archetype, parse_archetype_ref, follow_player_issues, load_definition, load_definitions, load_schema,
                         validate_definition)
from .errors import DefinitionError, GuardrailViolation, Issue, NpcError  # noqa: E402
from .world import DEFAULT_WORLD_PATH, WORLD_SCHEMA_PATH, World  # noqa: E402
from .brain import NpcBrain  # noqa: E402
from .dialogue import CommandLLMBackend, DialogueBackend, LLMBackend, TemplateBackend  # noqa: E402
from .sim import simulate  # noqa: E402
from .planner import validate_plan  # noqa: E402

__all__ = ["SCHEMA_PATH", "SCHEMA_VERSION", "WORLD_SCHEMA_PATH", "DEFAULT_WORLD_PATH", "load_schema", "load_definition",
           "load_definitions", "validate_definition", "instantiate_archetype", "list_archetypes", "load_archetype", "parse_archetype_ref", "follow_player_issues", "validate_plan",
           "definition_hash", "World", "NpcBrain", "simulate", "DialogueBackend", "TemplateBackend", "LLMBackend",
           "CommandLLMBackend", "DefinitionError", "GuardrailViolation", "Issue", "NpcError", "__version__"]
