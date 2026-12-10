from __future__ import annotations

from .. import constants as C
from ..errors import Rejected
from .base import AbilityDef, RoleDef, RoleHandler, scaled_uses
from .registry import get_def, register

GODFATHER = RoleDef(
    "godfather", "Godfather", C.MAFIA, "LEADER", True, 1, 1, False, "Innocent", "MAFIA",
    abilities=(AbilityDef("order", C.KIND_NIGHT, "single"),),
)

MAFIOSO = RoleDef(
    "mafioso", "Mafioso", C.MAFIA, "MK", True, 1, 0, False, "Guilty", "MAFIA",
    abilities=(AbilityDef("kill", C.KIND_NIGHT, "single"),),
)

CONSIGLIERE = RoleDef(
    "consigliere", "Consigliere", C.MAFIA, "MS", False, 0, 0, False, "Guilty", "MAFIA",
    abilities=(AbilityDef("investigate", C.KIND_NIGHT, "single"),),
)


class _NoMafiaTargets(RoleHandler):
    def valid_targets(self, state, player, ability):
        return [
            t for t in super().valid_targets(state, player, ability)
            if get_def(state.players[t].role_id).alignment != C.MAFIA
        ]


class GodfatherHandler(_NoMafiaTargets):
    role = GODFATHER


class MafiosoHandler(_NoMafiaTargets):
    role = MAFIOSO


class ConsigliereHandler(_NoMafiaTargets):
    role = CONSIGLIERE


# ---------------------------------------------------------------------------------------------- V2, patch 1
CONSORT = RoleDef(
    "consort", "Consort", C.MAFIA, "MS", False, 0, 0, True, "Guilty", "MAFIA",
    abilities=(AbilityDef("roleblock", C.KIND_NIGHT, "single"),),
)

FRAMER = RoleDef(
    "framer", "Framer", C.MAFIA, "MS", False, 0, 0, False, "Guilty", "MAFIA",
    abilities=(AbilityDef("frame", C.KIND_NIGHT, "single"),),
)


class ConsortHandler(_NoMafiaTargets):
    """The Mafia's Escort: distracts one player. Uses the same roleblock step as the Escort."""
    role = CONSORT


class FramerHandler(_NoMafiaTargets):
    """Frames one player for the night: a Sheriff sees them as Guilty and an Investigator sees the Framer bucket."""
    role = FRAMER


# ---------------------------------------------------------------------------------------------- V2, patch 2
JANITOR = RoleDef(
    "janitor", "Janitor", C.MAFIA, "MS", False, 0, 0, False, "Guilty", "MAFIA",
    abilities=(AbilityDef("clean", C.KIND_NIGHT, "single"),),
)


class JanitorHandler(_NoMafiaTargets):
    """Cleans one player. If that player dies the same night, nobody learns their role or will, except the Janitor.
    Cleans are limited (one per 5 players, at least one) and are only spent when the target really dies."""
    role = JANITOR

    def init_state(self, state, player):
        return {"cleans_left": scaled_uses(state)}

    def can_act(self, state, player, ability):
        return self.is_active(player) and player.state.get("cleans_left", 0) > 0

    def uses_left(self, state, player, ability):
        return player.state.get("cleans_left", 0)

    def validate(self, state, player, ability, target, active):
        if state.status == C.RUNNING and self.phase_ok(state, ability) and player.alive \
                and player.state.get("cleans_left", 0) <= 0:
            raise Rejected("janitor.no_cleans")
        super().validate(state, player, ability, target, active)


for _r, _h in ((GODFATHER, GodfatherHandler), (MAFIOSO, MafiosoHandler), (CONSIGLIERE, ConsigliereHandler),
               (CONSORT, ConsortHandler), (FRAMER, FramerHandler), (JANITOR, JanitorHandler)):
    register(_r, _h)
