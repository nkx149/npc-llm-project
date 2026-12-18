
from pathlib import Path

from pydantic import BaseModel

from . import llm, mood, prompts
from .mood import MoodBand
from .paths import PERSONAS_DIR, SAVES_DIR
from .persona import Persona, load_persona
from .state import NPCState, load_state, load_memory, Message

#TODO
# Add warmup LLM Function

class TurnResponse(BaseModel):
    """What the game receives after one turn."""
    npc_id: str
    reply: str
    mood_band: MoodBand


class NPCEngine:
    def __init__(self, personas_dir: Path = PERSONAS_DIR, saves_dir: Path = SAVES_DIR):
        self._personas_dir = personas_dir
        self._saves_dir = saves_dir
        self._personas: dict[str, Persona] = {}  # persona_id -> static persona
        self._npcs: dict[str, NPCState] = {}     # npc_id -> dynamic state

    def add_npc(self, npc_id: str, persona_id: str) -> None:
        """Load the persona (once) and register a fresh NPCState for npc_id."""

        if npc_id in self._npcs:
            return

        if persona_id not in self._personas:
            self._personas[persona_id] = load_persona(self._personas_dir / f"{persona_id}.yaml")

        persona = self._personas[persona_id]
        memory = load_memory(self._saves_dir/"memory"/f"{npc_id}.json")
        self._npcs[npc_id] = NPCState(npc_id=npc_id, persona_id=persona_id)

        self._npcs[npc_id].system_prompt = prompts.build_system_prompt(persona=persona, memory=memory)


        

    def take_turn(self, npc_id: str, player_text: str) -> TurnResponse:
        """One turn: build messages -> llm.chat -> mood.mood_change -> append history -> TurnResponse."""

        current_npc = self._npcs[npc_id]
        messages = prompts.build_messages(current_npc, player_text=player_text)
        chat = llm.chat(messages=messages, schema=llm.NPCTurnOutput)
        mood_val_after = mood.mood_change(mood_val=current_npc.mood_val, tone=chat.player_tone)
        mood_band_after = mood.return_mood_band(mood=mood_val_after, currentBand=current_npc.mood_band)
        

        current_npc.mood_val, current_npc.mood_band = mood_val_after, mood_band_after

        current_npc.history.extend(
            [Message(role="user", content=player_text),
            Message(role="assistant", content=chat.say),]
        )

        return TurnResponse(npc_id=npc_id, reply=chat.say, mood_band=mood_band_after)



    def end_session(self, npc_id: str) -> None:
        """ End Session: Summarise history using LLM, saves that and NPC State to file"""

        raise NotImplementedError


    def load_session(self) -> None:
        """Restore NPC states saved by save()."""
        # TODO: implement (load_state per file)
        raise NotImplementedError
