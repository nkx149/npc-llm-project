"""Terminal frontend. Talks to npc.engine only.

Run from src/: `python -m simulation`
"""
from npc.engine import NPCEngine
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR =  PROJECT_ROOT / "data"

def main() -> None:
    engine = NPCEngine()
    npc_id = "eric_blacksmith"
    persona_id = "eric_blacksmith"

    engine.add_npc(npc_id=npc_id, persona_id=persona_id)
    while True:
        player_input = input("Player: ").strip()

        if player_input.lower() == "quit":
            break
        if not player_input:
            continue
        npc_response = engine.take_turn(npc_id=npc_id, player_text=player_input)

        print(f"\n{npc_id}: {npc_response.reply}\n[Current Mood: {npc_response.mood_band}\n]")


        

    




if __name__ == "__main__":
    main()
