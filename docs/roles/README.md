# Roles

> **Version note.** Town of Monke 1.1.0 shipped with **10 roles**. Version 2.0 is being added in patches and plans 24
> roles in total; this page lists every role currently in the code (**19** after patch 2). The category pages
> ([Town](town.md), [Mafia](mafia.md), [Neutral](neutral.md)) gain an entry per role and the tables below gain rows.

Every player gets one secret role at the start of the game. Your role decides your **team**, your **goal** and what
you can do at night (or during the day).

## The roles at a glance

| Role | Team | Type | Ability | Attack | Defense | Sheriff sees | Unique* |
|---|---|---|---|---|---|---|---|
| [Jailor](town.md#jailor) | Town | Leader | Jail one player by day, interrogate and optionally execute at night | Unstoppable | None | Innocent | Yes |
| [Veteran](town.md#veteran) | Town | Killing | Go on alert; shoot every visitor | Powerful | None (Basic on alert) | Innocent | Yes |
| [Sheriff](town.md#sheriff) | Town | Investigative | Check whether a player is suspicious | None | None | Innocent | No |
| [Doctor](town.md#doctor) | Town | Protective | Heal one player; a few self-heals | None | None | Innocent | No |
| [Escort](town.md#escort) | Town | Support | Roleblock one player | None | None | Innocent | No |
| [Vigilante](town.md#vigilante) | Town | Killing | Shoot one player at night (3 bullets, never on night 1); killing a Town player means death by guilt | Basic | None | Innocent | No |
| [Bodyguard](town.md#bodyguard) | Town | Protective | Guard one player (or yourself a few times); if they are attacked you and the attacker fight and both die | Powerful (guard fights only) | None | Innocent | No |
| [Lookout](town.md#lookout) | Town | Investigative | Watch one player's house and learn who visited | None | None | Innocent | No |
| [Investigator](town.md#investigator) | Town | Investigative | Learn which small group of roles a player belongs to | None | None | Innocent | No |
| [Godfather](mafia.md#godfather) | Mafia | Leader | Order the Mafia's nightly kill | Basic | Basic | **Innocent** | Yes |
| [Mafioso](mafia.md#mafioso) | Mafia | Killing | Carry out the nightly kill | Basic | None | Suspicious | Yes |
| [Consigliere](mafia.md#consigliere) | Mafia | Support | Learn a player's exact role | None | None | Suspicious | No |
| [Consort](mafia.md#consort) | Mafia | Support | Roleblock one player | None | None | Suspicious | No |
| [Framer](mafia.md#framer) | Mafia | Support | Frame a player for the night | None | None | Suspicious | No |
| [Janitor](mafia.md#janitor) | Mafia | Support | Clean a body so its role and will stay secret | None | None | Suspicious | No |
| [Serial Killer](neutral.md#serial-killer) | Neutral | Killing | Kill one player each night | Basic | Basic | Suspicious | No |
| [Werewolf](neutral.md#werewolf) | Neutral | Killing | Rampage at a house on even nights: attack its owner and every visitor | Powerful | Basic | Innocent on odd nights, Suspicious on even | No |
| [Arsonist](neutral.md#arsonist) | Neutral | Killing | Douse players silently, then ignite them all | Unstoppable (fire) | Basic | Suspicious | No |
| [Jester](neutral.md#jester) | Neutral | Evil | Get lynched, then haunt a voter | Unstoppable (haunt only) | None | Innocent | No |

\* **Unique** roles can appear at most once per game. Non-unique roles can appear more than once, which is how small
games can end up with two Sheriffs or two Doctors (the default role lists do this on purpose).

## Role types and the tokens you use in role lists

Role lists (see [Role lists and settings](../role-lists-and-settings.md)) can contain exact role names or *tokens*
that stand for "any role of this type". Tokens are what make a game unpredictable.

| Token | Meaning | Currently draws from |
|---|---|---|
| `Jailor` | The Jailor (exactly one required in every game) | Jailor |
| `Godfather` | The Godfather (exactly one required in every game) | Godfather |
| `TK` | Town Killing | Veteran, Vigilante |
| `TI` | Town Investigative | Sheriff, Investigator, Lookout |
| `TP` | Town Protective | Doctor, Bodyguard |
| `TS` | Town Support | Escort |
| `MK` | Mafia Killing | Mafioso |
| `MS` | Mafia Support | Consigliere, Consort, Framer, Janitor |
| `NK` | Neutral Killing | Serial Killer, Werewolf, Arsonist |
| `NE` | Neutral Evil | Jester |
| `RT` | Random Town | Any Town role except the Jailor |
| `RM` | Random Mafia | Any Mafia role except the Godfather |
| `RN` | Random Neutral | Any Neutral role |
| `Any` | Anything | Any role except Jailor and Godfather |

A token means "a random role of this type", so `TI` can now be a Sheriff, an Investigator or a Lookout. Types that still
hold a single role (`TS`, `MK`, `NE`) will gain more as 2.0 is finished. Only **unique** roles run out of a type; a
non-unique role can be drawn again.

## Attack and defense levels

Every kill has an **attack level** and every player has a **defense level**. An attack only kills if its level is
**higher** than the target's defense.

| Level | Name | Examples |
|---|---|---|
| 0 | None | Sheriff, Doctor, Escort, Consigliere, Lookout, Investigator, Consort, Framer, Janitor |
| 1 | Basic | Mafioso and Godfather attacks, Serial Killer attacks, Vigilante shots. Godfather, Serial Killer, Werewolf, Arsonist and an alert Veteran have Basic defense |
| 2 | Powerful | Veteran shots, Werewolf rampages, the Bodyguard's hit in a guard fight |
| 3 | Unstoppable | Jailor executions, Jester haunts, the Arsonist's fire |

Two extra rules:

- A **heal** from a Doctor stops any attack below Unstoppable, regardless of defense.
- A **Bodyguard** guarding the target of an attack below Unstoppable fights the attacker instead (see
  [Bodyguard](town.md#bodyguard)).
- Unstoppable attacks ignore defense, healing and guards.

So a Mafioso (Basic) cannot kill a Godfather, a Serial Killer, a Werewolf, an Arsonist or a Veteran on alert, and a Doctor can
never save someone from an execution, a haunt or fire.

## Roleblock immunity

The **Jailor**, **Veteran**, **Escort** and **Consort** cannot be roleblocked. Everyone else can.

## What the Sheriff sees

| Result | Roles |
|---|---|
| Innocent | All Town roles, the **Godfather**, the **Jester**, a **Werewolf on an odd night** |
| Suspicious | Mafioso, Consigliere, Consort, Framer, Janitor, Serial Killer, Arsonist, a **Werewolf on an even night**, and **anyone a Framer framed that night** |

Remember: an "innocent" result is not proof of Town. The Godfather and the Jester both pass, and a framed Town player fails.

## What the Investigator sees

The Investigator learns which **bucket** a player's role is in. Buckets are fixed: the same role always gives the same bucket,
and each result names every role in it (including roles that are not in the game yet, so a bucket never reveals which of
its roles are in play).

| # | Roles in the bucket | Clue |
|---|---|---|
| 1 | Vigilante, Veteran, Mafioso, Ambusher | Gunpowder, holsters, spent shells |
| 2 | Medium, Janitor, Retributionist | Grave dirt, candles, bleach |
| 3 | Survivor, Vampire Hunter, Amnesiac | A stake, a vest, a lost memory |
| 4 | Spy, Blackmailer, Jailor | Secrets, sealed letters, keys and handcuffs |
| 5 | Sheriff, Executioner, Werewolf | A badge, a noose, claws |
| 6 | Framer, Vampire, Jester | A grin, a cape, forged papers (also what a **framed** player looks like) |
| 7 | Lookout, Forger, Witch | A spyglass, a quill, a cauldron |
| 8 | Escort, Transporter, Consort, Hypnotist | Perfume, a pocket watch, a ticket |
| 9 | Doctor, Disguiser, Serial Killer | Knives and scalpels, masks |
| 10 | Investigator, Consigliere, Mayor | Files, stamps, a sash |
| 11 | Bodyguard, Godfather, Arsonist | Broad shoulders, a suit, smoke |

## Which teams win how

See [Win conditions](../rules.md#win-conditions).

## Adding documentation for a new role (v2.0 prep)

When a role is added, follow [`TEMPLATE.md`](TEMPLATE.md) and also update:

1. The "at a glance" table above.
2. The token table above (new roles change what a token draws from).
3. The relevant category page.
4. [`../rules.md`](../rules.md#how-the-night-resolves) if the role adds a new step to the night order.
5. [`../../CHANGELOG.md`](../../CHANGELOG.md).
