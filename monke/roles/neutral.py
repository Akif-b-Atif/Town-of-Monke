from __future__ import annotations

from .. import constants as C
from ..errors import Rejected
from .base import AbilityDef, RoleDef, RoleHandler
from .registry import register

SERIAL_KILLER = RoleDef(
    "serial_killer", "Serial Killer", C.NEUTRAL, "NK", False, 1, 1, False, "Guilty", "SERIAL_KILLER",
    abilities=(AbilityDef("kill", C.KIND_NIGHT, "single"),),
)

JESTER = RoleDef(
    "jester", "Jester", C.NEUTRAL, "NE", False, 3, 0, False, "Innocent", "JESTER",
    abilities=(AbilityDef("haunt", C.KIND_NIGHT, "single"),),
)


class SerialKillerHandler(RoleHandler):
    role = SERIAL_KILLER


class JesterHandler(RoleHandler):
    role = JESTER

    def init_state(self, state, player):
        return {"haunt_available": False, "haunt_targets": []}

    def valid_targets(self, state, player, ability):
        return [t for t in player.state.get("haunt_targets", []) if state.players[t].alive]

    def can_act(self, state, player, ability):
        return (
            not player.alive
            and not player.state.get("inactive")
            and bool(player.state.get("haunt_available"))
            and bool(self.valid_targets(state, player, ability))
        )


# ---------------------------------------------------------------------------------------------- V2, patch 2
WEREWOLF = RoleDef(
    "werewolf", "Werewolf", C.NEUTRAL, "NK", False, 2, 1, False, "Innocent", "WEREWOLF",
    abilities=(AbilityDef("rampage", C.KIND_NIGHT, "single", self_allowed=True),),
)

ARSONIST = RoleDef(
    "arsonist", "Arsonist", C.NEUTRAL, "NK", False, 3, 1, False, "Guilty", "ARSONIST",
    abilities=(AbilityDef("douse", C.KIND_NIGHT, "single"), AbilityDef("ignite", C.KIND_NIGHT, "toggle")),
)


class WerewolfHandler(RoleHandler):
    """Acts on even nights only. A rampage attacks the owner of the chosen house (even if they are not home) and
    everyone who visits it, with a Powerful attack. Choosing your own house means staying home."""
    role = WEREWOLF

    def can_act(self, state, player, ability):
        return self.is_active(player) and state.night_number % 2 == 0


class ArsonistHandler(RoleHandler):
    """Douses a player each night (silently); anyone who visits the Arsonist is doused too. Igniting kills every doused
    player and everyone who visits a doused player that night, with an Unstoppable attack."""
    role = ARSONIST

    def init_state(self, state, player):
        return {"doused": []}

    def toggle_block_reason(self, state, player, ability):
        if not [d for d in player.state.get("doused", []) if state.players[d].alive]:
            return "arsonist.nothing_to_ignite"
        return None


register(SERIAL_KILLER, SerialKillerHandler)
register(JESTER, JesterHandler)
register(WEREWOLF, WerewolfHandler)
register(ARSONIST, ArsonistHandler)
