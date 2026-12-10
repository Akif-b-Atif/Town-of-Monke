from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .. import constants as C
from ..roles import get_def


@dataclass
class Outcome:
    faction: str  # TOWN | MAFIA | a neutral killer's win_faction (SERIAL_KILLER, WEREWOLF, ARSONIST) | DRAW | ABORTED
    winners: list = field(default_factory=list)
    reason: str = ""


def _winners(s, faction: str) -> list:
    return sorted(p.slot for p in s.players.values() if get_def(p.role_id).win_faction == faction)


def check(s) -> Optional[Outcome]:
    """Evaluated after every death event. The Jester's win is separate and never ends the game."""
    alive = [p for p in s.players.values() if p.alive]
    if not alive:
        return Outcome("DRAW", [], "nobody survived")
    town = [p for p in alive if get_def(p.role_id).alignment == C.TOWN]
    mafia = [p for p in alive if get_def(p.role_id).alignment == C.MAFIA]
    nk = [p for p in alive if get_def(p.role_id).group == "NK"]
    if town and not mafia and not nk:
        return Outcome("TOWN", _winners(s, "TOWN"), "all threats eliminated")
    if mafia and not town and not nk:
        return Outcome("MAFIA", _winners(s, "MAFIA"), "the Mafia took the town")
    if nk and not town and not mafia:
        factions = {get_def(p.role_id).win_faction for p in nk}
        if len(factions) == 1:  # killers of the same kind are teammates and win together (V2)
            faction = next(iter(factions))
            name = get_def(nk[0].role_id).name
            reason = f"the {name} is the last killer standing" if len(nk) == 1 else f"the {name}s are the last killers standing"
            return Outcome(faction, _winners(s, faction), reason)
        # different kinds of neutral killer: the game goes on until only one kind is left
    if not town and not mafia and not nk:
        return Outcome("DRAW", [], "only neutral roles remain")
    return None
