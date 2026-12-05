"""V2 patch 1: Consort, Bodyguard, Vigilante, Lookout, Investigator, Framer (and how a Framer changes the Sheriff)."""
import pytest

from monke import constants as C
from monke.compose import CAUSE_KEYS, Composer
from monke.engine.appearance import BUCKET_OF, BUCKETS
from monke.errors import Rejected
from monke.roles import all_defs
from monke.text.bank import default_bank
from tests.helpers import dead, keys, make_state, private, run_night

CAST = {1: "jailor", 2: "sheriff", 3: "doctor", 4: "bodyguard", 5: "vigilante", 6: "lookout", 7: "investigator",
        8: "godfather", 9: "mafioso", 10: "consort", 11: "framer", 12: "serial_killer", 13: "veteran", 14: "escort",
        15: "jester", 16: "consigliere", 17: "bodyguard", 18: "consort", 19: "investigator", 20: "lookout"}


def night2(s):
    s.night_number = 2  # a Vigilante may not shoot on the first night


def run(actions, **kw):
    return run_night(actions, cast=CAST, **kw)


# ------------------------------------------------------------------------------------------ Consort
def test_consort_distracts_like_an_escort():
    s, ev = run([(10, "roleblock", 3), (3, "heal", 2), (9, "kill", 2)])
    assert dead(s) == [2]  # the Doctor was distracted, so the Mafioso's kill landed
    assert "block.you_were_blocked" in keys(ev, 3)


@pytest.mark.parametrize("target", [1, 13, 14])  # Jailor, Veteran, Escort
def test_consort_cannot_distract_the_immune(target):
    s, ev = run([(10, "roleblock", target)])
    assert "block.target_immune" in keys(ev, 10)


# ------------------------------------------------------------------------------------------ Bodyguard
def test_bodyguard_and_attacker_fight_and_the_target_lives():
    s, ev = run([(4, "guard", 2), (9, "kill", 2)])
    assert dead(s) == [4, 9] and s.players[2].alive
    assert s.players[4].death["causes"] == [C.MAFIA_KILL]  # the blow landed on the Bodyguard
    assert s.players[9].death["causes"] == [C.BODYGUARD]  # and the Bodyguard's hit killed the attacker
    assert "bodyguard.fought" in keys(ev, 4) and "bodyguard.saved_target" in keys(ev, 2)


def test_a_doctor_can_save_the_bodyguard_who_still_kills_the_attacker():
    s, ev = run([(4, "guard", 2), (9, "kill", 2), (3, "heal", 4)])
    assert dead(s) == [9] and s.players[4].alive and s.players[2].alive


def test_two_bodyguards_each_fight_one_attacker():
    s, _ = run([(4, "guard", 2), (17, "guard", 2), (9, "kill", 2), (12, "kill", 2)])
    assert dead(s) == [4, 9, 12, 17] and s.players[2].alive


def test_one_bodyguard_only_fights_once_a_night():
    s, _ = run([(4, "guard", 2), (9, "kill", 2), (12, "kill", 2)])
    assert dead(s) == [2, 4, 9] and s.players[12].alive  # the second attacker gets through


def test_a_bodyguard_may_guard_themselves_a_limited_number_of_times():
    s, ev = run([(4, "guard", 4), (9, "kill", 4)])  # they still take the blow, but take the attacker with them
    assert dead(s) == [4, 9] and s.players[4].state["self_guards_left"] == 3  # 20 players -> 4 self-guards
    assert "bodyguard.fought_self" in keys(ev, 4) and "bodyguard.saved_target" not in keys(ev, 4)

    s, _ = run([(4, "guard", 4), (9, "kill", 4), (3, "heal", 4)])  # a Doctor can save them
    assert dead(s) == [9] and s.players[4].alive

    def none_left(st):
        st.players[4].state["self_guards_left"] = 0
    with pytest.raises(Rejected) as e:
        run([(4, "guard", 4)], mutate=none_left)
    assert e.value.reason == "bodyguard.no_self_guard"
    s, _ = run([(4, "guard", 3)], mutate=none_left)  # guarding someone else is still fine
    assert s.players[4].alive


@pytest.mark.parametrize("players,expected", [(5, 1), (9, 1), (10, 2), (20, 4)])
def test_self_guards_scale_with_the_player_count(players, expected):
    cast = {i: "sheriff" for i in range(1, players + 1)}
    cast[1] = "bodyguard"
    assert make_state(cast).players[1].state["self_guards_left"] == expected


def test_a_jailed_target_cannot_be_guarded():
    s, ev = run([(4, "guard", 3)], prisoner=3)
    assert "jail.target_in_jail" in keys(ev, 4)


# ------------------------------------------------------------------------------------------ Vigilante
def test_vigilante_cannot_shoot_on_the_first_night():
    with pytest.raises(Rejected) as e:
        run([(5, "shoot", 9)])
    assert e.value.reason == "vigilante.first_night"


def test_vigilante_kills_a_mafioso_without_guilt():
    s, _ = run([(5, "shoot", 9)], mutate=night2)
    assert dead(s) == [9] and s.players[9].death["causes"] == [C.VIGILANTE]
    assert s.players[5].alive and s.players[5].state["guilt_night"] is None
    assert s.players[5].state["bullets_left"] == 2


def test_killing_a_neutral_is_not_an_innocent():
    s, _ = run([(5, "shoot", 15)], mutate=night2)  # the Jester
    assert not s.players[15].alive and s.players[5].state["guilt_night"] is None


def test_killing_a_town_player_means_guilt_tomorrow_night():
    s, ev = run([(5, "shoot", 2)], mutate=night2)
    assert dead(s) == [2] and s.players[5].alive
    assert s.players[5].state["guilt_night"] == 3
    assert "vigilante.guilt_warning" in keys(ev, 5)


def test_a_saved_target_means_no_guilt():
    s, _ = run([(5, "shoot", 2), (3, "heal", 2)], mutate=night2)
    assert s.players[2].alive and s.players[5].state["guilt_night"] is None


def test_guilt_kills_the_vigilante_and_nothing_can_stop_it():
    def guilty(s):
        night2(s)
        s.players[5].state["guilt_night"] = 2
    s, ev = run([(3, "heal", 5)], mutate=guilty)  # even a Doctor cannot save them
    assert dead(s) == [5] and s.players[5].death["causes"] == [C.GUILT]
    assert "vigilante.guilt_death" in keys(ev, 5)


def test_a_vigilante_with_no_bullets_has_no_prompt_and_is_rejected():
    def empty(s):
        night2(s)
        s.players[5].state["bullets_left"] = 0
    with pytest.raises(Rejected) as e:
        run([(5, "shoot", 9)], mutate=empty)
    assert e.value.reason == "vigilante.no_bullets"


def test_a_roleblocked_vigilante_keeps_the_bullet():
    s, _ = run([(10, "roleblock", 5), (5, "shoot", 9)], mutate=night2)
    assert s.players[9].alive and s.players[5].state["bullets_left"] == 3


# ------------------------------------------------------------------------------------------ Mafia targets
@pytest.mark.parametrize("actor,ability,target", [(10, "roleblock", 8), (10, "roleblock", 9), (11, "frame", 8),
                                                  (11, "frame", 10), (16, "investigate", 8), (16, "investigate", 11)])
def test_no_mafia_ability_can_target_another_mafia_member(actor, ability, target):
    with pytest.raises(Rejected):
        run([(actor, ability, target)])


# ------------------------------------------------------------------------------------------ Lookout
def test_lookout_sees_who_visited_but_not_what_they_did():
    s, ev = run([(6, "watch", 3), (14, "roleblock", 3), (2, "investigate", 3)])
    (key, v), = [(k, v) for k, v in private(ev, 6) if k == "lookout.result"]
    assert v["target"] == 3 and v["players"] == [2, 14]


def test_lookout_with_no_visitors():
    s, ev = run([(6, "watch", 15)])
    assert "lookout.nobody" in keys(ev, 6)


def test_lookout_does_not_list_themselves_but_sees_another_lookout():
    s, ev = run([(6, "watch", 3), (20, "watch", 3)])
    assert dict(private(ev, 6))["lookout.result"]["players"] == [20]
    assert dict(private(ev, 20))["lookout.result"]["players"] == [6]


def test_a_lookout_may_watch_their_own_house():
    s, ev = run([(6, "watch", 6), (3, "heal", 6)])
    assert dict(private(ev, 6))["lookout.result"]["players"] == [3]  # their own watch is not a visit


def test_a_lookouts_watch_of_their_own_house_is_not_shown_to_another_lookout():
    s, ev = run([(6, "watch", 6), (20, "watch", 6)])
    assert "lookout.nobody" in keys(ev, 20) and dict(private(ev, 20)).get("lookout.nobody") == {"target": 6}


def test_a_visit_to_a_jailed_player_fails_so_the_lookout_sees_nothing():
    s, ev = run([(6, "watch", 3)], prisoner=3)
    assert "jail.target_in_jail" in keys(ev, 6) and "lookout.result" not in keys(ev, 6)


def test_a_roleblocked_lookout_learns_nothing():
    s, ev = run([(14, "roleblock", 6), (6, "watch", 3)])
    assert "block.you_were_blocked" in keys(ev, 6) and "lookout.result" not in keys(ev, 6)


def test_watching_a_veteran_on_alert_gets_the_lookout_shot():
    s, _ = run([(13, "alert", None), (6, "watch", 13)])
    assert dead(s) == [6]


# ------------------------------------------------------------------------------------------ Investigator and Framer
def test_every_role_gives_its_own_bucket():
    for slot, role in CAST.items():
        actor = 19 if role == "investigator" and slot == 7 else 7
        s, ev = run([(actor, "investigate", slot)])
        got = [k for k in keys(ev, actor) if k.startswith("investigator.bucket.")]
        assert got == [f"investigator.bucket.{BUCKET_OF[role]}"], (role, got)


def test_every_registered_role_is_in_exactly_one_bucket():
    listed = [r for roles in BUCKETS.values() for r in roles]
    assert len(listed) == len(set(listed))
    assert {d.id for d in all_defs()} <= set(listed)
    assert all(3 <= len(roles) <= 4 for roles in BUCKETS.values())


def test_every_bucket_text_names_all_of_its_roles():
    bank = default_bank()
    for n, roles in BUCKETS.items():
        for i in range(bank.count(f"investigator.bucket.{n}")):
            text = bank.variants(f"investigator.bucket.{n}")[i].lower()
            for r in roles:
                assert r.replace("_", " ") in text, (n, i, r)


def test_a_framed_player_looks_guilty_to_the_sheriff_and_like_a_framer_to_the_investigator():
    s, ev = run([(11, "frame", 3), (2, "investigate", 3), (7, "investigate", 3)])
    assert "sheriff.result.guilty" in keys(ev, 2)
    assert "investigator.bucket.6" in keys(ev, 7)


def test_the_godfather_looks_innocent_and_cannot_be_framed_by_his_own_side():
    s, ev = run([(2, "investigate", 8)])
    assert "sheriff.result.innocent" in keys(ev, 2)
    with pytest.raises(Rejected):
        run([(11, "frame", 8)])


def test_the_consigliere_is_not_fooled_by_a_frame():
    s, ev = run([(11, "frame", 3), (16, "investigate", 3)])
    assert dict(private(ev, 16))["consig.result"]["role_id"] == "doctor"


def test_a_frame_lasts_one_night():
    s, ev = run([(2, "investigate", 3)])  # no Framer acted
    assert "sheriff.result.innocent" in keys(ev, 2)


@pytest.mark.parametrize("target,key", [(10, "guilty"), (11, "guilty"), (4, "innocent"), (6, "innocent"), (7, "innocent")])
def test_sheriff_results_for_the_new_roles(target, key):
    s, ev = run([(2, "investigate", target)])
    assert f"sheriff.result.{key}" in keys(ev, 2)


# ------------------------------------------------------------------------------------------ wording
def test_the_new_abilities_have_prompt_confirmations_and_every_cause_has_text():
    comp = Composer(default_bank(), fixed=True)
    s = make_state(CAST)
    for role, ability in [("vigilante", "shoot"), ("lookout", "watch"), ("bodyguard", "guard"), ("framer", "frame"),
                          ("investigator", "investigate"), ("consort", "roleblock")]:
        text = comp.confirm_text(s, role, ability, 3, True)
        assert text and "{" not in text, (role, ability)
    bank = default_bank()
    for cause in (C.BODYGUARD, C.VIGILANTE, C.GUILT):
        assert bank.has(f"death.cause.{CAUSE_KEYS[cause]}") and bank.has(f"ui.cause.{CAUSE_KEYS[cause]}")
