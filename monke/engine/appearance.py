"""How a player APPEARS to the investigating roles (Sheriff, Investigator). Pure data and small functions, so the
rules live in one place and the night pipeline only asks."""
from __future__ import annotations

from .. import constants as C
from ..roles import get_def

# The Investigator's buckets: fixed groups of 3 or 4 roles. The same role always gives the same bucket. Roles that do not
# exist in the game yet are listed too, so a bucket never gives away which of its roles are in play. The wording of each
# bucket lives in flavour.yaml (`investigator.bucket.N`).
BUCKETS = {
    1: ("vigilante", "veteran", "mafioso", "ambusher"),
    2: ("medium", "janitor", "retributionist"),
    3: ("survivor", "vampire_hunter", "amnesiac"),
    4: ("spy", "blackmailer", "jailor"),
    5: ("sheriff", "executioner", "werewolf"),
    6: ("framer", "vampire", "jester"),
    7: ("lookout", "forger", "witch"),
    8: ("escort", "transporter", "consort", "hypnotist"),
    9: ("doctor", "disguiser", "serial_killer"),
    10: ("investigator", "consigliere", "mayor"),
    11: ("bodyguard", "godfather", "arsonist"),
}
BUCKET_OF = {role: n for n, roles in BUCKETS.items() for role in roles}
FRAMED_BUCKET = 6  # a framed player looks like a Framer, a Vampire or a Jester


def bucket_names(n: int) -> list:
    return [r.replace("_", " ").title() for r in BUCKETS[n]]


def bucket_of(role_id: str, framed: bool = False) -> int:
    return FRAMED_BUCKET if framed else BUCKET_OF[role_id]


def sheriff_result(s, p, framed: bool = False) -> str:
    """'Innocent' or 'Guilty'. A framed player is always Guilty; otherwise the role decides (the Godfather is
    Innocent, other Mafia and non-Town killers are Guilty)."""
    if framed:
        return "Guilty"
    if p.role_id == "werewolf":  # innocent on odd nights, guilty on even nights (when it can rampage)
        return "Guilty" if s.night_number % 2 == 0 else "Innocent"
    return get_def(p.role_id).sheriff_result
