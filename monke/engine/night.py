"""Night resolution: one fixed pipeline N0..N12 (spec section 8). Iteration is always in ascending
slot order. Attacks are evaluated simultaneously against pre-attack state."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .. import constants as C
from ..roles import get_def, get_handler
from . import appearance, cards, deaths
from . import events as E
from .state import Action

_VISIT_ABILITIES = {"investigate", "heal", "roleblock", "kill", "mafia_kill", "watch", "guard", "frame", "shoot",
                    "rampage", "douse", "clean"}
_ATTACK_ABILITIES = {"kill", "mafia_kill", "shoot", "rampage"}  # visits that are attacks: a jailed target gets the "attacked in jail" notice


@dataclass
class Visit:
    actor: int
    target: int
    ability: str


@dataclass
class Attack:
    attacker: int
    target: int
    level: int
    cause: str
    success: bool = False
    reason: str = ""


@dataclass
class NightResult:
    deaths: list = field(default_factory=list)  # [(slot, causes)]
    death_events: list = field(default_factory=list)


def _find(s, role_id: str):
    for p in s.players.values():
        if p.role_id == role_id and p.alive:
            return p
    return None


def resolve(s, events: list) -> NightResult:
    players = s.players
    notes: dict = {}

    def note(slot: int, key: str, **vars) -> None:
        notes.setdefault(slot, []).append((key, vars))

    trace: list = []  # ARC-5: ordered, structured steps. Data only; the archive builder writes the English.

    def T(step: str, actor=None, target=None, outcome: str = "", **detail) -> None:
        trace.append({"step": step, "actor": actor, "target": target, "outcome": outcome, "detail": detail})

    kill_notes: dict = {}  # victim -> death notes of the killers whose attack succeeded (CARD-4)

    def atk(attacker: int, target: int, cause: str) -> Attack:
        return Attack(attacker, target, get_def(players[attacker].role_id).attack_level, cause)

    # N0 Freeze: latest action per player; drop dead actors (except a Jester ghost) and bad targets.
    actions: dict = {}
    for slot, act in sorted(s.night_actions.items()):
        p = players.get(slot)
        if p is None:
            continue
        h = get_handler(p.role_id)
        ab = h.ability(act.ability_id)
        if ab is None or not h.can_act(s, p, ab):
            continue
        if act.target_slot is not None:
            t = players.get(act.target_slot)
            if t is None or not t.alive:
                continue
        actions[slot] = act

    # N1 Jail
    prisoner = s.prisoner_slot if (s.prisoner_slot is not None and players[s.prisoner_slot].alive) else None
    cancelled: set = set()
    jailor = _find(s, "jailor")
    exec_by: Optional[int] = None
    if prisoner is not None:
        cancelled.add(prisoner)
        if jailor and not jailor.state.get("jailor_exec_disabled"):
            a = actions.get(jailor.slot)
            if a and a.ability_id == "execute" and a.active:
                exec_by = jailor.slot
        T("jail", jailor.slot if jailor else None, prisoner, "jailed", execute=exec_by is not None)

    # N2 Roleblock
    sk_counter: dict = {}
    for slot, act in sorted(actions.items()):
        if act.ability_id != "roleblock" or act.target_slot is None:
            continue
        if slot in cancelled:
            T("roleblock", slot, act.target_slot, "actor_cancelled")
            continue
        t = act.target_slot
        if t == prisoner:
            T("roleblock", slot, t, "target_in_jail")
            continue  # the visit fails at N5
        tdef = get_def(players[t].role_id)
        if tdef.rb_immune:
            note(slot, "block.target_immune")
            T("roleblock", slot, t, "immune")
            continue
        cancelled.add(t)
        T("roleblock", slot, t, "blocked")
        note(t, "sk.blocked_rampage" if tdef.id == "serial_killer" else "block.you_were_blocked")
        if tdef.id == "serial_killer":
            sk_counter.setdefault(t, []).append(slot)

    # N3 Mafia kill chain (6.4): exactly one Mafia kill per night.
    gf, mf = _find(s, "godfather"), _find(s, "mafioso")
    order = None
    if gf and gf.slot in actions and gf.slot not in cancelled:
        a = actions[gf.slot]
        if a.ability_id == "order" and a.target_slot is not None:
            order = a.target_slot
    mf_ok = bool(mf) and mf.slot not in cancelled and not mf.state.get("inactive")
    executor = target = None
    if order is not None:
        executor, target = (mf.slot, order) if mf_ok else (gf.slot, order)
    elif mf_ok:
        a = actions.get(mf.slot)
        if a and a.ability_id == "kill" and a.target_slot is not None:
            executor, target = mf.slot, a.target_slot
    if order is not None and gf:
        if mf_ok:
            note(mf.slot, "mafia.order_received", target=order)
        else:
            note(gf.slot, "mafia.godfather_takes_over")
    for p in (gf, mf):
        if p and p.slot in actions and actions[p.slot].ability_id in ("order", "kill"):
            del actions[p.slot]
    if executor is not None:
        actions[executor] = Action(executor, "mafia_kill", target)
    T("mafia_chain", executor, target,
      "godfather_order" if order is not None else ("mafioso_choice" if executor is not None else "no_kill"),
      godfather=gf.slot if gf else None, mafioso=mf.slot if mf else None, mafioso_available=mf_ok)

    # N4 Alerts
    alert: set = set()
    for slot, a in sorted(actions.items()):
        if a.ability_id == "alert" and a.active and slot not in cancelled:
            p = players[slot]
            if p.state.get("alerts_left", 0) > 0:
                p.state["alerts_left"] -= 1
                alert.add(slot)
                T("alert", slot, None, "on_alert")

    # N5 Visits (visits to the prisoner fail; Jailor and haunts are not visits)
    visits: list = []
    prisoner_told = False  # the prisoner hears "attacked in jail" once, however many attackers came (no head-count leak)
    for slot, a in sorted(actions.items()):
        if slot in cancelled or a.ability_id not in _VISIT_ABILITIES or a.target_slot is None:
            continue
        if prisoner is not None and a.target_slot == prisoner:
            if a.ability_id in _ATTACK_ABILITIES:
                note(slot, "jail.attack_blocked")
                if a.ability_id == "mafia_kill" and order is not None and gf and gf.slot != slot:
                    note(gf.slot, "jail.attack_blocked")  # the Godfather's order was carried out by the Mafioso
                if not prisoner_told:
                    note(prisoner, "jail.attacked_in_jail")
                    prisoner_told = True
            else:
                note(slot, "jail.target_in_jail")
            T("visit", slot, a.target_slot, "target_in_jail", ability=a.ability_id)
            continue
        visits.append(Visit(slot, a.target_slot, a.ability_id))
        T("visit", slot, a.target_slot, "ok", ability=a.ability_id)

    # N6 Alert shots
    attacks: list = []
    for v in visits:
        if v.target in alert:
            attacks.append(atk(v.target, v.actor, C.VETERAN))

    # N7 Heals
    heals: dict = {}
    for v in visits:
        if v.ability == "heal":
            heals.setdefault(v.target, []).append(v.actor)
            T("heal", v.actor, v.target, "healing")
            if v.actor == v.target:
                players[v.actor].state["self_heals_left"] -= 1
                note(v.actor, "doctor.self_heal_used")

    # N7b Guards: a Bodyguard stands in front of one player (V2)
    guards: dict = {}
    for v in visits:
        if v.ability == "guard":
            guards.setdefault(v.target, []).append(v.actor)
            if v.target == v.actor:  # a self-guard spends one of the Bodyguard's limited self-guards
                players[v.actor].state["self_guards_left"] = players[v.actor].state.get("self_guards_left", 1) - 1
            T("guard", v.actor, v.target, "guarding")

    # N8 Attacks
    for v in visits:
        if v.ability == "mafia_kill":
            attacks.append(atk(v.actor, v.target, C.MAFIA_KILL))
        elif v.ability == "kill":
            attacks.append(atk(v.actor, v.target, C.SERIAL_KILLER))
        elif v.ability == "shoot":  # the Vigilante spends a bullet when the shot is really fired (V2)
            attacks.append(atk(v.actor, v.target, C.VIGILANTE))
            shooter = players[v.actor].state
            shooter["bullets_left"] = shooter.get("bullets_left", 1) - 1
        elif v.ability == "rampage":  # the owner of the house (home or not) and everyone who visits it (V2)
            victims = {v.target} | {w.actor for w in visits if w.target == v.target}
            victims.discard(v.actor)
            for victim in sorted(victims):
                attacks.append(atk(v.actor, victim, C.WEREWOLF))
            T("rampage", v.actor, v.target, "rampage", victims=sorted(victims))
    for slot, act in sorted(actions.items()):  # an Arsonist who ignites burns last night's doused and their visitors (V2)
        if act.ability_id == "ignite" and act.active and slot not in cancelled:
            burning = {d for d in players[slot].state.get("doused", []) if players[d].alive}
            if not burning:
                continue
            victims = burning | {w.actor for w in visits if w.target in burning and w.actor != slot}
            for victim in sorted(victims):
                attacks.append(atk(slot, victim, C.ARSON))  # level 3: Unstoppable
            players[slot].state["doused"] = []
            T("ignite", slot, None, "ignited", burned=sorted(burning), victims=sorted(victims))
    for sk, escorts in sorted(sk_counter.items()):
        for e in escorts:
            attacks.append(atk(sk, e, C.SERIAL_KILLER))
    if prisoner is not None and players[prisoner].role_id == "serial_killer" and jailor:
        attacks.append(atk(prisoner, jailor.slot, C.SERIAL_KILLER))
        note(prisoner, "sk.jailed_rampage")
    if exec_by is not None:
        attacks.append(atk(exec_by, prisoner, C.EXECUTED))
        note(prisoner, "jailor.executed_notice")
    for slot, a in sorted(actions.items()):
        if a.ability_id == "haunt" and slot not in cancelled and a.target_slot is not None:
            attacks.append(atk(slot, a.target_slot, C.HAUNTED))
            note(slot, "jester.haunt_done", target=a.target_slot)
            players[slot].state["haunt_available"] = False

    died: dict = {}
    saved: set = set()
    attacked: set = set()
    spent_guards: set = set()  # each Bodyguard fights at most once a night
    i = 0
    while i < len(attacks):  # a guard fight appends a counter-attack, so this list can grow while we walk it
        a = attacks[i]
        i += 1
        if a.level < 3:  # Unstoppable attacks (execution, haunt) cannot be guarded against
            g = next((b for b in sorted(guards.get(a.target, [])) if b not in spent_guards), None)
            if g is not None:
                spent_guards.add(g)
                T("guard", g, a.target, "intercepted", attacker=a.attacker, cause=a.cause)
                if g == a.target:  # guarding yourself: you still take the blow, but you take the attacker with you
                    note(g, "bodyguard.fought_self")
                else:
                    note(g, "bodyguard.fought")
                    note(a.target, "bodyguard.saved_target")
                attacks.append(atk(g, a.attacker, C.BODYGUARD))  # the Bodyguard hits back, Powerful
                a.target = g  # and the blow lands on the Bodyguard instead
        t = players[a.target]
        d = get_def(t.role_id)
        attacked.add(a.target)
        if a.level >= 3:
            ok = True
        elif heals.get(a.target):
            ok, a.reason = False, "saved"
            saved.add(a.target)
        else:
            defense = max(d.defense_level, d.alert_defense if a.target in alert else 0)
            ok = a.level > defense
            if not ok:
                a.reason = "strong"
        a.success = ok
        T("attack", a.attacker, a.target, "success" if ok else (a.reason or "failed"), cause=a.cause, level=a.level)
        if ok:
            causes = died.setdefault(a.target, [])
            if a.cause not in causes:
                causes.append(a.cause)
            text = cards.note_of(players[a.attacker]) if a.attacker in players else ""
            if text:
                kill_notes.setdefault(a.target, []).append(text)

    for a in attacks:  # a Vigilante who kills a Town player dies of guilt tomorrow night (V2)
        if a.success and a.cause == C.VIGILANTE and get_def(players[a.target].role_id).alignment == C.TOWN:
            players[a.attacker].state["guilt_night"] = s.night_number + 1
            note(a.attacker, "vigilante.guilt_warning")
            T("guilt", a.attacker, a.target, "innocent_killed")

    # N8b Dousing (V2). Silent: the Arsonist is the only one who ever hears about it. Visitors to the Arsonist's house
    # are doused too. Burned players (just ignited) were already cleared from the list above.
    for slot, p in sorted(players.items()):
        if p.role_id != "arsonist" or not p.alive:
            continue
        doused = set(p.state.get("doused", []))
        for v in visits:
            if v.ability == "douse" and v.actor == slot:
                doused.add(v.target)
                T("douse", slot, v.target, "doused")
            elif v.target == slot and v.actor != slot:
                doused.add(v.actor)
                T("douse", slot, v.actor, "visited_the_arsonist")
        p.state["doused"] = sorted(doused)

    # N9 Investigate and watch. A Framer's target is `framed` for the night (V2).
    framed = {v.target for v in visits if v.ability == "frame"}
    for v in visits:
        if v.ability == "investigate":
            target_p = players[v.target]
            tdef = get_def(target_p.role_id)
            actor_role = players[v.actor].role_id
            if actor_role == "consigliere":
                note(v.actor, "consig.result", target=v.target, role_id=tdef.id)
                T("investigate", v.actor, v.target, "role_revealed", role=tdef.name)
            elif actor_role == "investigator":
                n = appearance.bucket_of(tdef.id, v.target in framed)
                note(v.actor, f"investigator.bucket.{n}", target=v.target)
                T("investigate", v.actor, v.target, "bucket", bucket=n, roles=" or ".join(appearance.bucket_names(n)))
            else:
                result = appearance.sheriff_result(s, target_p, v.target in framed)
                note(v.actor, "sheriff.result.innocent" if result == "Innocent" else "sheriff.result.guilty",
                     target=v.target)
                T("investigate", v.actor, v.target, "result", role=tdef.name, result=result)
        elif v.ability == "watch":
            seen = sorted({w.actor for w in visits if w.target == v.target and w.actor != v.actor
                           and w.actor != w.target})  # nobody's visit to their own house counts
            if seen:
                note(v.actor, "lookout.result", target=v.target, players=seen)
            else:
                note(v.actor, "lookout.nobody", target=v.target)
            T("watch", v.actor, v.target, "seen" if seen else "nobody", visitors=seen)

    # N10 Feedback
    for a in attacks:
        if not a.success and a.level < 3:
            note(a.attacker, "attack.target_healed" if a.reason == "saved" else "attack.too_strong")
        elif a.success and a.cause == C.VETERAN:
            note(a.attacker, "vet.shot_visitor")
    for v in visits:
        if v.ability == "heal" and v.target in attacked:
            note(v.actor, "attack.doctor_target_attacked")
    for t in sorted(saved):
        if t not in died:
            note(t, "attack.saved_target")

    for slot in sorted(players):  # guilt is not an attack: no heal, no guard, no defense can stop it (V2)
        p = players[slot]
        if p.alive and p.state.get("guilt_night") == s.night_number:
            died.setdefault(slot, []).append(C.GUILT)
            note(slot, "vigilante.guilt_death")
            T("guilt", slot, None, "suicide")

    # N11 Apply deaths (simultaneous)
    result = NightResult()
    for slot in sorted(died):
        causes = died[slot]
        result.death_events.append(deaths.kill(s, slot, causes, where="dawn", note=" ".join(kill_notes.get(slot, []))))
        result.deaths.append((slot, causes))
        T("death", slot, None, "died", causes=list(causes))
        for v in visits:  # a Janitor's clean works only if the target really died tonight (V2)
            if v.ability == "clean" and v.target == slot and not players[slot].death.get("cleaned"):
                players[slot].death["cleaned"] = True
                result.death_events[-1].payload["cleaned"] = True
                cleaner = players[v.actor]
                cleaner.state["cleans_left"] = cleaner.state.get("cleans_left", 1) - 1
                note(v.actor, "janitor.result", target=slot, role_id=players[slot].role_id)
                if players[slot].death.get("will"):
                    note(v.actor, "janitor.will", target=slot, will=players[slot].death["will"])
                T("clean", v.actor, slot, "cleaned")
        if C.EXECUTED in causes and get_def(players[slot].role_id).alignment == C.TOWN and exec_by is not None:
            players[exec_by].state["jailor_exec_disabled"] = True
            note(exec_by, "jailor.exec_disabled")
    for slot in sorted(players):
        p = players[slot]
        if p.alive and p.state.get("inactive"):
            result.death_events.append(deaths.kill(s, slot, [C.ABANDONED], where="dawn"))
            result.deaths.append((slot, [C.ABANDONED]))
            T("death", slot, None, "died", causes=[C.ABANDONED])

    for slot in list(s.modkill_queue):  # ADM2-2: an admin removal ordered during the night, announced at dawn
        if players[slot].alive:
            result.death_events.append(deaths.kill(s, slot, [C.MODERATED], where="dawn"))
            result.deaths.append((slot, [C.MODERATED]))
            T("death", slot, None, "died", causes=[C.MODERATED])
    s.modkill_queue = []
    for slot, p in sorted(players.items()):  # the Arsonist's list of doused players, every night (V2)
        if p.role_id == "arsonist" and p.alive:
            p.state["doused"] = [d for d in p.state.get("doused", []) if players[d].alive]
            if p.state["doused"]:
                note(slot, "arsonist.list", players=list(p.state["doused"]))
            else:
                note(slot, "arsonist.nobody")
    if prisoner is not None and players[prisoner].alive:
        note(prisoner, "jail.release")
    events.append(E.ev(E.T.NIGHT_TRACE, E.ADMIN, night=s.night_number, steps=trace))
    if s.prisoner_slot is not None:
        events.append(E.ev(E.T.JAIL_ENDED, E.ADMIN, prisoner=s.prisoner_slot))
    s.night_actions = {}
    s.pending_jail_slot = None
    s.prisoner_slot = None

    for slot in sorted(notes):  # QOL-9: everything one player learns at dawn is ONE 'Night n recap' DM
        for key, vars in notes[slot]:
            players[slot].journal.append({"when": f"N{s.night_number}", "text_key": key, "vars": vars})  # CARD-2
        events.append(E.ev(E.T.PRIVATE, E.to_slot(slot), text_key="ui.recap.title", vars={"night": s.night_number},
                           items=[{"text_key": k, "vars": v} for k, v in notes[slot]]))
    return result
