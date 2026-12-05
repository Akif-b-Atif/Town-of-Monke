from __future__ import annotations

from .. import constants as C
from .base import AbilityDef, RoleDef, RoleHandler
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


for _r, _h in ((GODFATHER, GodfatherHandler), (MAFIOSO, MafiosoHandler), (CONSIGLIERE, ConsigliereHandler),
               (CONSORT, ConsortHandler), (FRAMER, FramerHandler)):
    register(_r, _h)
