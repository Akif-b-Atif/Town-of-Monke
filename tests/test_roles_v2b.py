"""V2 patch 2: Janitor, Werewolf, Arsonist, and the win rules for neutral killers."""
import pytest

from monke import constants as C
from monke.compose import Composer
from monke.engine import commands as K
from monke.engine import wincheck
from monke.engine.appearance import sheriff_result
from monke.errors import Rejected
from monke.text.bank import default_bank
from tests.helpers import dead, keys, make_state, private, run_night

CAST = {1: "jailor", 2: "sheriff", 3: "doctor", 4: "bodyguard", 5: "vigilante", 6: "lookout", 7: "escort",
        8: "godfather", 9: "mafioso", 10: "janitor", 11: "consort", 12: "serial_killer", 13: "veteran", 14: "werewolf",
        15: "arsonist", 16: "jester", 17: "arsonist", 18: "janitor", 19: "sheriff", 20: "werewolf"}


def night(n):
    def m(s):
        s.night_number = n
    return m


def run(actions, **kw):
    return run_night(actions, cast=CAST, **kw)


# ------------------------------------------------------------------------------------------ Janitor
def test_a_cleaned_body_hides_role_and_will_but_the_janitor_learns_both():
    def will(s):
        s.players[2].will = "I am the Sheriff!"
    s, ev = run([(9, "kill", 2), (10, "clean", 2)], mutate=will)
    assert dead(s) == [2] and s.players[2].death["cleaned"] is True
    died = [e for e in ev if e.type == "PlayerDied"][0]
    assert died.payload["cleaned"] is True
    notes = dict(private(ev, 10))
    assert notes["janitor.result"] == {"target": 2, "role_id": "sheriff"}
    assert notes["janitor.will"] == {"target": 2, "will": "I am the Sheriff!"}
    assert s.players[10].state["cleans_left"] == 3  # 20 players: 4 cleans, one spent


def test_the_public_death_lines_do_not_reveal_a_cleaned_player():
    def will(s):
        s.players[2].will = "I am the Sheriff!"
    s, _ = run([(9, "kill", 2), (10, "clean", 2)], mutate=will)
    comp = Composer(default_bank(), fixed=True)
    text = "\n".join(comp.death_lines(s, 2)).lower()
    assert "sheriff" not in text and "i am the sheriff" not in text
    s2, _ = run([(9, "kill", 2)], mutate=will)  # not cleaned: role and will are shown
    text2 = "\n".join(comp.death_lines(s2, 2)).lower()
    assert "sheriff" in text2 and "i am the sheriff" in text2


def test_a_clean_is_not_spent_if_the_target_survives():
    s, ev = run([(10, "clean", 3)])
    assert s.players[10].state["cleans_left"] == 4 and "janitor.result" not in keys(ev, 10)


def test_a_clean_hides_a_lynch_free_death_only_on_that_night():
    s, _ = run([(9, "kill", 2), (10, "clean", 3)])  # cleaning someone else does nothing for the victim
    assert not s.players[2].death.get("cleaned")


def test_a_janitor_with_no_cleans_is_rejected_and_cannot_target_mafia():
    def none_left(s):
        s.players[10].state["cleans_left"] = 0
    with pytest.raises(Rejected) as e:
        run([(10, "clean", 2)], mutate=none_left)
    assert e.value.reason == "janitor.no_cleans"
    with pytest.raises(Rejected):
        run([(10, "clean", 9)])  # no Mafia ability targets Mafia


@pytest.mark.parametrize("n,cleans", [(5, 1), (9, 1), (10, 2), (20, 4)])
def test_clean_count_scales_with_the_player_count(n, cleans):
    cast = {1: "jailor", 2: "janitor", 3: "godfather"}
    cast.update({i: "sheriff" for i in range(4, n + 1)})
    assert make_state(cast).players[2].state["cleans_left"] == cleans


# ------------------------------------------------------------------------------------------ Werewolf
def test_the_werewolf_does_nothing_on_odd_nights():
    with pytest.raises(Rejected):
        run([(14, "rampage", 2)], mutate=night(1))
    with pytest.raises(Rejected):
        run([(14, "rampage", 2)], mutate=night(3))


def test_a_rampage_hits_the_owner_even_if_they_are_not_home_and_every_visitor():
    # The Werewolf rampages at the Escort's house (7). The Escort is away at the Doctor's; the Sheriff and the Lookout visit.
    s, ev = run([(14, "rampage", 7), (2, "investigate", 7), (6, "watch", 7), (7, "roleblock", 3)], mutate=night(2))
    assert dead(s) == [2, 6, 7]  # the owner (not home) and both visitors
    assert all(s.players[x].death["causes"] == [C.WEREWOLF] for x in (2, 6, 7))
    assert s.players[3].alive and s.players[14].alive


def test_staying_home_only_maims_those_who_visit():
    s, _ = run([(14, "rampage", 14), (3, "heal", 14)], mutate=night(2))
    assert dead(s) == [3] and s.players[14].alive
    s, _ = run([(14, "rampage", 14)], mutate=night(2))
    assert dead(s) == []


def test_the_werewolf_has_basic_defense_and_powerful_attack():
    s, _ = run([(5, "shoot", 14)], mutate=night(2))  # a Basic shot cannot kill a Basic defense
    assert s.players[14].alive
    s, _ = run([(14, "rampage", 13)], mutate=night(2))  # Powerful beats the Veteran's lack of alert
    assert dead(s) == [13]


def test_a_roleblocked_werewolf_does_not_rampage():
    s, ev = run([(7, "roleblock", 14), (14, "rampage", 3)], mutate=night(2))
    assert dead(s) == [] and "block.you_were_blocked" in keys(ev, 14)


def test_a_bodyguard_can_fight_a_rampage():
    s, _ = run([(14, "rampage", 2), (4, "guard", 2)], mutate=night(2))
    assert s.players[2].alive and not s.players[14].alive  # the Werewolf fell to the Bodyguard (Powerful vs Basic)


def test_the_sheriff_sees_a_werewolf_by_the_night_number():
    s = make_state(CAST)
    s.night_number = 1
    assert sheriff_result(s, s.players[14]) == "Innocent"
    s.night_number = 2
    assert sheriff_result(s, s.players[14]) == "Guilty"
    s.night_number = 3
    assert sheriff_result(s, s.players[14]) == "Innocent"
    s2, ev = run([(2, "investigate", 14)], mutate=night(2))
    assert "sheriff.result.guilty" in keys(ev, 2)


# ------------------------------------------------------------------------------------------ Arsonist
def test_dousing_is_silent_and_the_arsonist_gets_a_list_every_night():
    s, ev = run([(15, "douse", 2)])
    assert s.players[15].state["doused"] == [2] and s.players[2].alive
    assert keys(ev, 2) == [] or all(not k.startswith("arsonist") for k in keys(ev, 2))  # the victim hears nothing
    assert dict(private(ev, 15))["arsonist.list"]["players"] == [2]
    s, ev = run([(7, "roleblock", 3)])
    assert "arsonist.nobody" in keys(ev, 15)  # an empty list is still reported


def test_visitors_to_the_arsonist_are_doused():
    s, _ = run([(3, "heal", 15), (6, "watch", 15)])
    assert s.players[15].state["doused"] == [3, 6]


def test_ignite_burns_everyone_doused_and_cannot_be_stopped():
    def doused(s):
        s.players[15].state["doused"] = [2, 3, 4]
    s, ev = run([(15, "ignite", None), (3, "heal", 2), (4, "guard", 2)], mutate=doused)
    assert dead(s) == [2, 3, 4]
    assert all(s.players[x].death["causes"] == [C.ARSON] for x in (2, 3, 4))
    assert s.players[15].state["doused"] == []


def test_ignite_also_burns_anyone_who_visits_a_doused_player_that_night():
    def doused(s):
        s.players[15].state["doused"] = [2]
    s, _ = run([(15, "ignite", None), (6, "watch", 2)], mutate=doused)
    assert dead(s) == [2, 6]


def test_igniting_with_nobody_doused_is_rejected_and_a_roleblocked_arsonist_cannot_ignite():
    with pytest.raises(Rejected):
        run([(15, "ignite", None)])

    def doused(s):
        s.players[15].state["doused"] = [2]
    s, _ = run([(7, "roleblock", 15), (15, "ignite", None)], mutate=doused)
    assert dead(s) == []
    assert s.players[15].state["doused"] == [2, 7]  # the Escort who visited the Arsonist's house is doused too


def test_a_doused_player_who_dies_leaves_the_list():
    s, ev = run([(15, "douse", 2), (9, "kill", 2)])
    assert dead(s) == [2] and s.players[15].state["doused"] == []


def test_the_arsonist_has_basic_defense():
    s, _ = run([(5, "shoot", 15)], mutate=night(2))
    assert s.players[15].alive


# ------------------------------------------------------------------------------------------ winning
def win(roles_alive, dead_roles=()):
    cast = {i + 1: r for i, r in enumerate(list(roles_alive) + list(dead_roles))}
    s = make_state(cast)
    for slot in range(len(roles_alive) + 1, len(cast) + 1):
        s.players[slot].alive = False
    return wincheck.check(s)


def test_two_serial_killers_win_together():
    o = win(["serial_killer", "serial_killer"], ["sheriff", "godfather"])
    assert o.faction == "SERIAL_KILLER" and o.winners == [1, 2]
    assert "Serial Killers are the last killers standing" in o.reason


def test_a_lone_neutral_killer_wins_when_everyone_else_is_dead():
    assert win(["werewolf"], ["sheriff"]).faction == "WEREWOLF"
    assert win(["arsonist"], ["godfather"]).faction == "ARSONIST"


def test_different_kinds_of_neutral_killer_keep_fighting():
    assert win(["serial_killer", "werewolf"], ["sheriff"]) is None
    assert win(["arsonist", "serial_killer", "serial_killer"]) is None


def test_a_neutral_killer_does_not_win_while_town_or_mafia_live():
    assert win(["serial_killer", "sheriff"]) is None
    assert win(["werewolf", "godfather"]) is None
    assert win(["arsonist", "jester"], ["sheriff"]).faction == "ARSONIST"  # a Jester never blocks a win


def test_town_and_mafia_still_need_every_neutral_killer_dead():
    assert win(["sheriff", "werewolf"]) is None
    assert win(["sheriff", "doctor"], ["arsonist"]).faction == "TOWN"


# ------------------------------------------------------------------------------------------ wording
def test_the_new_abilities_have_confirmations_and_the_winners_have_text():
    comp = Composer(default_bank(), fixed=True)
    s = make_state(CAST)
    for role, ability, target in [("janitor", "clean", 3), ("werewolf", "rampage", 3), ("arsonist", "douse", 3)]:
        text = comp.confirm_text(s, role, ability, target, True)
        assert text and "{" not in text
    assert comp.confirm_text(s, "arsonist", "ignite", None, True) != comp.confirm_text(s, "arsonist", "ignite", None, False)
    bank = default_bank()
    for key in ("end.werewolf", "end.arsonist", "ui.end.title.werewolf", "ui.end.title.arsonist", "death.cleaned"):
        assert bank.has(key)
