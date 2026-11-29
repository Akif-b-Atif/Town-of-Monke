"""Who may see and talk where, in EVERY situation. The expected values below are written from the rules
(not copied from the planner), so a planner bug cannot hide behind its own logic.

  Town, alive   : Town Centre read+write, Graveyard none, Mafia Lair none
  Town, dead    : Town Centre read only,  Graveyard read+write, Mafia Lair none
  Mafia, alive  : Town Centre read+write, Graveyard none, Mafia Lair always read, write only at Night
  Mafia, dead   : Town Centre read only,  Graveyard read+write, Mafia Lair read only

"read+write" in Town Centre follows the phase: read only at Night and Verdict; during Defense only the
defendant writes. Paused: everything read only. A jailed Mafia member cannot write in the Lair."""
import itertools

import pytest

from monke import constants as C
from monke.adapter.planner import GRAVEYARD, JAIL, MAFIA, NONE, SEND, TOWN, VIEW, plan
from tests.helpers import make_state

MAFIA_SLOTS = {6, 7, 8}
ALL_SLOTS = range(1, 11)
JAILOR_SLOT = 1
PHASES = [C.DAY_1, C.DAY, C.NOON, C.TRIAL_DEFENSE, C.TRIAL_VERDICT, C.AFTERNOON, C.NIGHT]


def expected_town(alive, phase, paused, is_defendant):
    if not alive or paused or phase in (C.TRIAL_VERDICT, C.NIGHT):
        return VIEW
    if phase == C.TRIAL_DEFENSE:
        return SEND if is_defendant else VIEW
    return SEND


def expected_graveyard(alive, paused):
    if alive:
        return NONE
    return VIEW if paused else SEND


def expected_mafia(is_mafia, alive, phase, paused, jailed):
    if not is_mafia:
        return NONE
    return SEND if (alive and phase == C.NIGHT and not paused and not jailed) else VIEW


def expected_jail(slot, alive, phase, paused, prisoner):
    if phase == C.NIGHT and alive and slot == prisoner:
        return VIEW if paused else SEND
    return NONE


def situations():
    """Every combination: phase x paused x prisoner x defendant x which players are dead."""
    dead_sets = [set(), {3}, {7}, {3, 7}, {2, 6, 8}, set(ALL_SLOTS) - {JAILOR_SLOT}]
    for phase, paused, prisoner, defendant, dead in itertools.product(
            PHASES, (False, True), (None, 3, 7), (None, 4, 7), dead_sets):
        if defendant is not None and phase != C.TRIAL_DEFENSE:
            continue
        if phase == C.TRIAL_DEFENSE and defendant is None:
            continue
        if prisoner is not None and prisoner in dead:
            continue
        yield phase, paused, prisoner, defendant, dead


def build(phase, paused, prisoner, defendant, dead):
    s = make_state(phase=phase)
    s.status = C.PAUSED if paused else C.RUNNING
    s.prisoner_slot = prisoner
    s.trial = {"defendant": defendant, "verdicts": {}} if defendant is not None else None
    for slot in dead:
        s.players[slot].alive = False
    return s


def test_every_situation_matches_the_rules():
    checked = 0
    for phase, paused, prisoner, defendant, dead in situations():
        p = plan(build(phase, paused, prisoner, defendant, dead))
        for slot in ALL_SLOTS:
            alive = slot not in dead
            where = f"phase={phase} paused={paused} prisoner={prisoner} defendant={defendant} dead={sorted(dead)} slot={slot}"
            assert p[TOWN].get(slot, NONE) == expected_town(alive, phase, paused, slot == defendant), "Town Centre " + where
            assert p[GRAVEYARD].get(slot, NONE) == expected_graveyard(alive, paused), "Graveyard " + where
            assert p[MAFIA].get(slot, NONE) == expected_mafia(
                slot in MAFIA_SLOTS, alive, phase, paused, slot == prisoner), "Mafia Lair " + where
            assert p[JAIL].get(slot, NONE) == expected_jail(slot, alive, phase, paused, prisoner), "Jail " + where
            checked += 1
    assert checked > 1500  # a guard that the loop really ran (192 situations x 10 players)


def test_the_four_rules_in_plain_form():
    s = make_state(phase=C.DAY)
    s.players[3].alive = False        # a dead Town player
    s.players[7].alive = False        # a dead Mafia player
    p = plan(s)
    assert p[TOWN][2] == SEND and GRAVEYARD_FOR(p, 2) == NONE and p[MAFIA].get(2, NONE) == NONE   # alive Town
    assert p[TOWN][3] == VIEW and p[GRAVEYARD][3] == SEND and p[MAFIA].get(3, NONE) == NONE        # dead Town
    assert p[TOWN][6] == SEND and GRAVEYARD_FOR(p, 6) == NONE and p[MAFIA][6] == VIEW              # alive Mafia, day
    assert p[TOWN][7] == VIEW and p[GRAVEYARD][7] == SEND and p[MAFIA][7] == VIEW                  # dead Mafia
    night = plan(_night(dead={7}))
    assert night[MAFIA][6] == SEND and night[MAFIA][7] == VIEW                                     # only the living write at night


def GRAVEYARD_FOR(p, slot):
    return p[GRAVEYARD].get(slot, NONE)


def _night(dead=()):
    s = make_state(phase=C.NIGHT)
    for slot in dead:
        s.players[slot].alive = False
    return s


@pytest.mark.parametrize("phase", PHASES)
def test_nobody_but_the_living_prisoner_ever_reaches_jail(phase):
    for prisoner in (None, 3, 7):
        p = plan(build(phase, False, prisoner, 4 if phase == C.TRIAL_DEFENSE else None, set()))
        assert set(p[JAIL]) <= ({prisoner} if phase == C.NIGHT and prisoner else set())
        assert JAILOR_SLOT not in p[JAIL]


def test_the_living_never_see_the_graveyard_and_town_never_sees_the_lair():
    for phase, paused, prisoner, defendant, dead in situations():
        p = plan(build(phase, paused, prisoner, defendant, dead))
        assert not (set(p[GRAVEYARD]) - dead), "a living player can see the Graveyard"
        assert set(p[MAFIA]) <= MAFIA_SLOTS, "a non-Mafia player can see the Mafia Lair"


def test_before_and_after_the_game_and_while_archiving():
    assert plan(None) == {TOWN: {}, MAFIA: {}, JAIL: {}, GRAVEYARD: {}}
    s = make_state(phase=C.NIGHT)
    assert plan(s, archiving=True) == {TOWN: {}, MAFIA: {}, JAIL: {}, GRAVEYARD: {}}
    s.status = C.ENDED
    p = plan(s)
    assert all(v == SEND for v in p[TOWN].values()) and p[MAFIA] == p[JAIL] == p[GRAVEYARD] == {}
