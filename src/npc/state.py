"""Dynamic per-NPC state (mood, history) and JSON save/load.

Imports mood only. Static persona data is referenced by `persona_id`, never embedded.
"""
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, TypeAdapter

from .mood import MOOD_MAX, MOOD_MIN, MoodBand


class Message(BaseModel):
    """One conversation turn, in Ollama chat-message shape."""
    role: Literal["user", "assistant"]
    content: str

class MemoryEntry(BaseModel):
    session: int
    summary: str


class NPCState(BaseModel):
    npc_id: str
    persona_id: str
    mood_val: float = Field(default=0, ge=MOOD_MIN, le=MOOD_MAX)
    mood_band: MoodBand = Field(default=MoodBand.neutral)
    history: list[Message] = Field(default_factory=list)                                                                                                                          
    system_prompt: str | None = None


def save_state(state: NPCState, path: str | Path) -> None:
    """Write one NPC's state to `path` as JSON."""
    # TODO: implement (state.model_dump_json)
    raise NotImplementedError

def load_memory(path: Path) -> list[MemoryEntry]:
    if not path.exists():
        return []
    return TypeAdapter(list[MemoryEntry]).validate_json(path.read_text(encoding="utf-8"))

def save_summary(path: Path, summary: str, memory: list[MemoryEntry]) -> None:
    entries = memory
    entries.append(MemoryEntry(session=len(entries) + 1, summary=summary))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(TypeAdapter(list[MemoryEntry]).dump_json(entries, indent=2).decode(), encoding="utf-8")


def load_state(path: Path) -> NPCState:
    """Read one NPC's state from a JSON file written by save_state."""
    # TODO: implement (NPCState.model_validate_json)
    raise NotImplementedError
