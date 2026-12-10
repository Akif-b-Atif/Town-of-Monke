import pytest

from monke import constants as C
from monke.engine import handle
from monke.engine import commands as K
from monke.errors import Rejected
from tests.helpers import dead, keys, make_state, private, run_night


def test_mafioso_kills_unprotected_town():
    s, _ = run_night([(7, "kill", 3)])
    assert dead(s) == [3]
    assert s.players[3].death["causes"] == [C.MAFIA_KILL]


def test_doctor_heals_mafia_target():
    s, ev = run_night([(7, "kill", 3), (4, "heal", 3)])
    assert dead(s) == []
    assert "attack.doctor_target_attacked" in keys(ev, 4)
    assert "attack.saved_target" in keys(ev, 3)
    assert "attack.target_healed" in keys(ev, 7)


def test_basic_cannot_beat_basic_defense():
    s, ev = run_night([(7, "kill", 9)])  # Mafia vs Serial Killer
    assert dead(s) == [] and "attack.too_strong" in keys(ev, 7)
    s, _ = run_night([(9, "kill", 6)])  # SK vs Godfather
    assert dead(s) == []


def test_escort_blocks_doctor_and_sheriff():
    s, _ = run_night([(5, "roleblock", 4), (4, "heal", 3), (7, "kill", 3)])
    assert dead(s) == [3]
    s, ev = run_night([(5, "roleblock", 3), (3, "investigate", 9)])
    assert not any(k.startswith("sheriff.result") for k in keys(ev, 3))
    assert "block.you_were_blocked" in keys(ev, 3)


@pytest.mark.parametrize("target", [2, 1])
def test_escort_cannot_block_veteran_or_jailor(target):
    s, ev = run_night([(5, "roleblock", target)])
    assert "block.target_immune" in keys(ev, 5)


def test_veteran_alert_shoots_visitors_only():
    acts = [(2, "alert", None), (5, "roleblock", 2), (4, "heal", 2), (3, "investigate", 2),
            (7, "kill", 2), (8, "investigate", 9)]
    s, _ = run_night(acts)
    assert dead(s) == [3, 4, 5, 7]  # all visitors die; vet survives (Basic defense on alert); consigliere safe
    assert s.players[2].alive and s.players[8].alive
    assert s.players[2].state["alerts_left"] == 1


def test_blocked_sk_kills_escort_jailed_sk_kills_jailor():
    s, _ = run_night([(5, "roleblock", 9), (9, "kill", 3)])
    assert dead(s) == [5]
    s, _ = run_night([(9, "kill", 3)], prisoner=9)
    assert dead(s) == [1]


def test_visitors_to_prisoner_fail():
    s, ev = run_night([(4, "heal", 3), (7, "kill", 3), (8, "investigate", 3)], prisoner=3)
    assert dead(s) == []
    assert all("jail.target_in_jail" in keys(ev, n) for n in (4, 8))  # heal / investigate: generic note
    assert "jail.attack_blocked" in keys(ev, 7)  # an attack gets its own, clearer note


def test_attacker_and_prisoner_are_told_when_an_attack_hits_the_jail():
    s, ev = run_night([(7, "kill", 3)], prisoner=3)
    assert dead(s) == []
    assert "jail.attack_blocked" in keys(ev, 7) and "jail.target_in_jail" not in keys(ev, 7)
    assert keys(ev, 3).count("jail.attacked_in_jail") == 1
    assert keys(ev, 3).index("jail.attacked_in_jail") < keys(ev, 3).index("jail.release")
    assert "jail.attacked_in_jail" in [e["text_key"] for e in s.players[3].journal]  # also in /journal


def test_serial_killer_attack_on_the_prisoner_is_reported_too():
    s, ev = run_night([(9, "kill", 3)], prisoner=3)
    assert dead(s) == []
    assert "jail.attack_blocked" in keys(ev, 9) and "jail.attacked_in_jail" in keys(ev, 3)


def test_prisoner_hears_it_once_even_with_two_attackers():
    s, ev = run_night([(7, "kill", 3), (9, "kill", 3)], prisoner=3)
    assert keys(ev, 3).count("jail.attacked_in_jail") == 1  # no head-count of killers leaks
    assert "jail.attack_blocked" in keys(ev, 7) and "jail.attack_blocked" in keys(ev, 9)


def test_godfather_and_mafioso_both_hear_that_the_ordered_target_was_in_jail():
    s, ev = run_night([(6, "order", 3)], prisoner=3)
    assert "jail.attack_blocked" in keys(ev, 7) and "jail.attack_blocked" in keys(ev, 6)
    s, ev = run_night([(6, "order", 3), (5, "roleblock", 7)], prisoner=3)  # Mafioso blocked: Godfather kills
    assert keys(ev, 6).count("jail.attack_blocked") == 1


def test_non_attacks_on_the_prisoner_keep_the_generic_note_and_do_not_alert_the_prisoner():
    s, ev = run_night([(4, "heal", 3), (8, "investigate", 3), (5, "roleblock", 3)], prisoner=3)
    assert all("jail.target_in_jail" in keys(ev, n) for n in (4, 8, 5))
    assert "jail.attacked_in_jail" not in keys(ev, 3)


def test_nobody_is_told_when_nobody_attacks_the_prisoner():
    s, ev = run_night([(7, "kill", 4)], prisoner=3)
    assert "jail.attacked_in_jail" not in keys(ev, 3) and "jail.attack_blocked" not in keys(ev, 7)


def test_the_prisoners_notice_does_not_name_the_attacker_or_a_role():
    from tests.helpers import key_text
    from monke.roles import all_defs
    text = key_text("jail.attacked_in_jail")
    assert not any(d.name in text for d in all_defs())


def test_execution_beats_defense_and_disables_on_town():
    s, _ = run_night([(1, "execute", None)], prisoner=6)  # Godfather has Basic defense
    assert dead(s) == [6] and not s.players[1].state["jailor_exec_disabled"]
    s, _ = run_night([(1, "execute", None)], prisoner=3)  # executing Town
    assert dead(s) == [3] and s.players[1].state["jailor_exec_disabled"]
    s.phase = C.NIGHT
    s.prisoner_slot = 4
    with pytest.raises(Rejected):
        handle(s, K.SubmitAction(1, "execute", None, True), 0)


def test_godfather_mafioso_chain():
    s, _ = run_night([(6, "order", 3), (5, "roleblock", 7)])  # Mafioso blocked: Godfather kills
    assert dead(s) == [3]
    s, _ = run_night([(6, "order", 3), (7, "kill", 4)])  # order overrides Mafioso's own pick
    assert dead(s) == [3]
    s, _ = run_night([(7, "kill", 4)])  # no order: Mafioso picks
    assert dead(s) == [4]
    s, _ = run_night([(6, "order", 3), (7, "kill", 4)], prisoner=6)  # jailed Godfather's order is void
    assert dead(s) == [4]


def test_only_one_mafia_kill_per_night():
    s, _ = run_night([(6, "order", 3), (7, "kill", 4)])
    assert len(dead(s)) == 1


def test_two_attackers_one_death_two_causes():
    s, _ = run_night([(7, "kill", 3), (9, "kill", 3)])
    assert dead(s) == [3]
    assert set(s.players[3].death["causes"]) == {C.MAFIA_KILL, C.SERIAL_KILLER}


def test_doctor_self_heals_are_limited_and_scale_with_the_player_count():
    s, _ = run_night([(4, "heal", 4), (9, "kill", 4)])  # 10 players: 2 self-heals
    assert dead(s) == [] and s.players[4].state["self_heals_left"] == 1

    def used_up(st):
        st.players[4].state["self_heals_left"] = 0
    with pytest.raises(Rejected):
        run_night([(4, "heal", 4)], mutate=used_up)


@pytest.mark.parametrize("n,heals", [(5, 1), (9, 1), (10, 2), (15, 3), (20, 4)])
def test_doctor_self_heal_count(n, heals):
    cast = {1: "jailor", 2: "doctor", 3: "godfather"}
    cast.update({i: "sheriff" for i in range(4, n + 1)})
    assert make_state(cast).players[2].state["self_heals_left"] == heals


@pytest.mark.parametrize("n,alerts", [(5, 1), (9, 1), (10, 2), (14, 2), (15, 3), (20, 4)])
def test_veteran_alert_count(n, alerts):
    cast = {1: "jailor", 2: "veteran", 3: "godfather"}
    cast.update({i: "sheriff" for i in range(4, n + 1)})
    assert make_state(cast).players[2].state["alerts_left"] == alerts


def test_jailed_veteran_cannot_alert():
    s, _ = run_night([(2, "alert", None)], prisoner=2)
    assert s.players[2].state["alerts_left"] == 2  # not consumed


def test_jester_haunt():
    def lynched(s):
        j = s.players[10]
        j.alive, j.death = False, {"causes": [C.LYNCHED]}
        j.state.update(haunt_available=True, haunt_targets=[3, 4])
    s, _ = run_night([(10, "haunt", 3), (4, "heal", 3)], mutate=lynched)  # ignores heal
    assert not s.players[3].alive and s.players[3].death["causes"] == [C.HAUNTED]
    assert not s.players[10].state["haunt_available"]  # once only
    s0 = make_state()
    lynched(s0)
    with pytest.raises(Rejected):  # 5 did not vote guilty
        handle(s0, K.SubmitAction(10, "haunt", 5), 0)


def test_jester_haunt_ignores_jail():
    def lynched(s):
        j = s.players[10]
        j.alive, j.death = False, {"causes": [C.LYNCHED]}
        j.state.update(haunt_available=True, haunt_targets=[3])
    s, _ = run_night([(10, "haunt", 3)], prisoner=3, mutate=lynched)
    assert not s.players[3].alive


def test_dead_player_cannot_act_and_mafia_cannot_target_mafia():
    s = make_state()
    s.players[3].alive = False
    with pytest.raises(Rejected):
        handle(s, K.SubmitAction(3, "investigate", 9), 0)
    with pytest.raises(Rejected):
        handle(make_state(), K.SubmitAction(7, "kill", 6), 0)


def test_sheriff_and_consigliere_results():
    _, ev = run_night([(3, "investigate", 6), (8, "investigate", 10), (3, "investigate", 9)])
    assert ("sheriff.result.guilty", {"target": 9}) in private(ev, 3)  # latest action wins
    s, ev = run_night([(3, "investigate", 6), (8, "investigate", 10)])
    assert ("sheriff.result.innocent", {"target": 6}) in private(ev, 3)  # Godfather looks innocent
    assert ("consig.result", {"target": 10, "role_id": "jester"}) in private(ev, 8)  # no Mafia ability targets Mafia
