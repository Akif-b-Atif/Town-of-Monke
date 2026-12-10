from __future__ import annotations

from .. import constants as C
from ..errors import Rejected
from .base import AbilityDef, RoleDef, RoleHandler, scaled_uses
from .registry import register

# D1: Town of Salem gives the Veteran Basic defense while on alert. The spec table says "None" and
# asks for verification, so this is a single switch. Set to 0 to make alerting Veterans fragile.
VETERAN_ALERT_DEFENSE = 1

JAILOR = RoleDef(
    "jailor", "Jailor", C.TOWN, "LEADER", True, 3, 0, True, "Innocent", "TOWN",
    abilities=(
        AbilityDef("jail", C.KIND_DAY, "single"),
        AbilityDef("execute", C.KIND_NIGHT, "toggle"),
    ),
)


class JailorHandler(RoleHandler):
    role = JAILOR

    def init_state(self, state, player):
        return {"jailor_exec_disabled": False}

    def toggle_block_reason(self, state, player, ability):
        if player.state.get("jailor_exec_disabled"):
            return "jailor.exec_disabled"
        if state.prisoner_slot is None:
            return "error.no_prisoner"
        return None


VETERAN = RoleDef(
    "veteran", "Veteran", C.TOWN, "TK", True, 2, 0, True, "Innocent", "TOWN",
    abilities=(AbilityDef("alert", C.KIND_NIGHT, "toggle"),),
    alert_defense=VETERAN_ALERT_DEFENSE,
)


class VeteranHandler(RoleHandler):
    role = VETERAN

    def init_state(self, state, player):
        return {"alerts_left": max(1, len(state.players) // 5)}

    def toggle_block_reason(self, state, player, ability):
        if player.state.get("alerts_left", 0) <= 0:
            return "vet.no_alerts"
        return None

    def uses_left(self, state, player, ability):
        return player.state.get("alerts_left", 0)


SHERIFF = RoleDef(
    "sheriff", "Sheriff", C.TOWN, "TI", False, 0, 0, False, "Innocent", "TOWN",
    abilities=(AbilityDef("investigate", C.KIND_NIGHT, "single"),),
)

DOCTOR = RoleDef(
    "doctor", "Doctor", C.TOWN, "TP", False, 0, 0, False, "Innocent", "TOWN",
    abilities=(AbilityDef("heal", C.KIND_NIGHT, "single", self_allowed=True),),
)


class DoctorHandler(RoleHandler):
    role = DOCTOR

    def init_state(self, state, player):
        return {"self_heals_left": scaled_uses(state)}

    def validate(self, state, player, ability, target, active):
        if target == player.slot and player.state.get("self_heals_left", 0) <= 0:
            raise Rejected("doctor.no_self_heal")
        super().validate(state, player, ability, target, active)

    def valid_targets(self, state, player, ability):
        targets = super().valid_targets(state, player, ability)
        if player.state.get("self_heals_left", 0) <= 0:
            targets = [t for t in targets if t != player.slot]
        return targets


ESCORT = RoleDef(
    "escort", "Escort", C.TOWN, "TS", False, 0, 0, True, "Innocent", "TOWN",
    abilities=(AbilityDef("roleblock", C.KIND_NIGHT, "single"),),
)


class SheriffHandler(RoleHandler):
    role = SHERIFF


class EscortHandler(RoleHandler):
    role = ESCORT


# ---------------------------------------------------------------------------------------------- V2, patch 1
VIGILANTE_BULLETS = 3  # the number of shots a Vigilante has for the whole game

VIGILANTE = RoleDef(
    "vigilante", "Vigilante", C.TOWN, "TK", False, 1, 0, False, "Innocent", "TOWN",
    abilities=(AbilityDef("shoot", C.KIND_NIGHT, "single"),),
)


class VigilanteHandler(RoleHandler):
    """Three bullets, no shooting on the first night. Killing a Town player means death by guilt the next night
    (resolved in engine/night.py)."""
    role = VIGILANTE

    def init_state(self, state, player):
        return {"bullets_left": VIGILANTE_BULLETS, "guilt_night": None}

    def can_act(self, state, player, ability):
        return self.is_active(player) and player.state.get("bullets_left", 0) > 0 and state.night_number > 1

    def uses_left(self, state, player, ability):
        return player.state.get("bullets_left", 0)

    def validate(self, state, player, ability, target, active):
        if state.status == C.RUNNING and self.phase_ok(state, ability) and player.alive:
            if player.state.get("bullets_left", 0) <= 0:
                raise Rejected("vigilante.no_bullets")
            if state.night_number <= 1:
                raise Rejected("vigilante.first_night")
        super().validate(state, player, ability, target, active)


BODYGUARD = RoleDef(
    "bodyguard", "Bodyguard", C.TOWN, "TP", False, 2, 0, False, "Innocent", "TOWN",
    abilities=(AbilityDef("guard", C.KIND_NIGHT, "single", self_allowed=True),),
)


class BodyguardHandler(RoleHandler):
    """Guards one player. If that player is attacked, the Bodyguard and the attacker fight: the attacker takes a
    Powerful hit and the Bodyguard takes the blow instead. Unstoppable attacks ignore guards. A Bodyguard may guard
    themselves a limited number of times (scaled with the player count, like the Veteran's alerts): they still take
    the blow, but they take their attacker with them."""
    role = BODYGUARD

    def init_state(self, state, player):
        return {"self_guards_left": scaled_uses(state)}

    def validate(self, state, player, ability, target, active):
        if target == player.slot and player.state.get("self_guards_left", 0) <= 0:
            raise Rejected("bodyguard.no_self_guard")
        super().validate(state, player, ability, target, active)

    def valid_targets(self, state, player, ability):
        targets = super().valid_targets(state, player, ability)
        if player.state.get("self_guards_left", 0) <= 0:
            targets = [t for t in targets if t != player.slot]
        return targets


LOOKOUT = RoleDef(
    "lookout", "Lookout", C.TOWN, "TI", False, 0, 0, False, "Innocent", "TOWN",
    abilities=(AbilityDef("watch", C.KIND_NIGHT, "single", self_allowed=True),),
)


class LookoutHandler(RoleHandler):
    """Watches one house (their own included) and learns who visited it (not who did what)."""
    role = LOOKOUT


INVESTIGATOR = RoleDef(
    "investigator", "Investigator", C.TOWN, "TI", False, 0, 0, False, "Innocent", "TOWN",
    abilities=(AbilityDef("investigate", C.KIND_NIGHT, "single"),),
)


class InvestigatorHandler(RoleHandler):
    """Learns which fixed bucket of 3 or 4 roles the target belongs to (see engine/appearance.py)."""
    role = INVESTIGATOR


for _r, _h in ((JAILOR, JailorHandler), (VETERAN, VeteranHandler), (SHERIFF, SheriffHandler),
               (DOCTOR, DoctorHandler), (ESCORT, EscortHandler), (VIGILANTE, VigilanteHandler),
               (BODYGUARD, BodyguardHandler), (LOOKOUT, LookoutHandler), (INVESTIGATOR, InvestigatorHandler)):
    register(_r, _h)
