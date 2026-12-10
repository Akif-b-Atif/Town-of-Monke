# Mafia roles

The Mafia wins when **no Town and no Serial Killer remain alive** (Neutral roles that do not kill do not matter).
Their goal on the role card is *"Kill everyone who would oppose the Mafia."*

Back to the [roles overview](README.md).

**How the Mafia works as a team**

- Mafia members are told who their teammates are on their role card.
- At **night**, living Mafia can talk in the **Mafia Lair** channel. During the day they can read it but not write.
  (A jailed Mafia member can read but not write.)
- The Mafia gets **exactly one kill per night**. Who performs it depends on who is alive and free; see
  [The Mafia kill chain](../rules.md#the-mafia-kill-chain).
- Mafia members **cannot target each other** with any ability: not kills or orders, roleblocks, frames or investigations.
- Dead Mafia keep read-only access to the Lair.

---

## Godfather

| | |
|---|---|
| **Team / type** | Mafia Leader (`Godfather`) |
| **Unique** | Yes. Every game has exactly one Godfather |
| **Attack / defense** | Basic / Basic |
| **Roleblock immune** | No |
| **Sheriff result** | **Innocent** |

### What it does
Each night you **order the Mafioso to kill** a target of your choice. If there is no Mafioso (dead, or roleblocked or
jailed that night), **you carry out the kill yourself**.

You have **Basic defense**, so a Mafioso or Serial Killer cannot kill you at night, and the Sheriff sees you as
**innocent**.

### What you see
Your role card lists your teammates. If the Mafioso is unavailable, you are told you had to take over the kill.

### Interactions
- Your order overrides whatever the Mafioso wanted to do.
- **Roleblocked or jailed:** your order is lost and the Mafioso picks a target alone.
- With a small game (5 or 6 players) the default role list has **no Mafioso**, so you do all the killing.

### Tips
- Let the Mafioso take the risk. If your kill is the one that happens, you will be exposed if it fails.
- Your Sheriff result is your best asset when defending yourself.

---

## Mafioso

| | |
|---|---|
| **Team / type** | Mafia Killing (`MK`) |
| **Unique** | Yes |
| **Attack / defense** | Basic / None |
| **Roleblock immune** | No |
| **Sheriff result** | Suspicious |

### What it does
You carry out the Godfather's kill. If the Godfather gives **no order**, you choose a victim yourself.

### What you see
You are told when you receive an order from the Godfather.

### Interactions
- If you are **roleblocked or jailed**, the Godfather performs the kill himself (if he is free).
- You cannot target other Mafia.
- A Basic attack cannot kill a Godfather, a Serial Killer, or a Veteran on alert, and a healed target survives.

### Tips
- Stay quiet by day. You are the first to die if the town suspects the Mafia.

---

## Consigliere

| | |
|---|---|
| **Team / type** | Mafia Support (`MS`) |
| **Unique** | No |
| **Attack / defense** | None / None |
| **Roleblock immune** | No |
| **Sheriff result** | Suspicious |

### What it does
Each night you investigate one player and learn their **exact role** (not just innocent or suspicious).

### What you see
The player's role in your dawn recap, and in `/journal`.

### Interactions
- **Roleblocked** or **jailed:** you learn nothing.
- You cannot investigate other Mafia.
- A Framer's frame does not fool you: you always learn the real role.
- Visiting a Veteran on alert gets you shot.

### Tips
- Pass information to your family in the Lair, and point them at the Sheriff, Doctor and Jailor before the town
  finds you.

---

## Consort

| | |
|---|---|
| **Team / type** | Mafia Support (`MS`) |
| **Unique** | No |
| **Attack / defense** | None / None |
| **Roleblock immune** | Yes |
| **Sheriff result** | Suspicious |

### What it does
Each night you **roleblock** one player, exactly like the [Escort](town.md#escort): their night ability does not work and they
are told they were blocked.

- The **Jailor**, **Veteran**, **Escorts** and other **Consorts** are immune. You are told the target is immune.
- Roleblocking a **Serial Killer** makes them attack **you** instead of their target.
- You cannot target other Mafia.

### Night order
Step 3 of [How the night resolves](../rules.md#how-the-night-resolves), together with the Escort.

### Interactions
- Visiting a Veteran on alert gets you shot.
- If your target is in jail, the roleblock fails ("target in jail").
- A Lookout watching your target sees you as a visitor.

### Tips
- Block the Doctor or the Sheriff on the night the Mafia strikes.
- Do not block a Serial Killer.

---

## Framer

| | |
|---|---|
| **Team / type** | Mafia Support (`MS`) |
| **Unique** | No |
| **Attack / defense** | None / None |
| **Roleblock immune** | No |
| **Sheriff result** | Suspicious |

### What it does
Each night you **frame** one player. For that night:

- a **Sheriff** who investigates them sees **suspicious**, even if they are Town;
- an **Investigator** sees the **Framer / Vampire / Jester** bucket;
- a **Consigliere** is not fooled and learns the real role.

A frame lasts one night. You cannot frame other Mafia.

### Night order
Visits are collected in step 6; the frame is used by the investigations in step 10.

### Interactions
- **Roleblocked** or **jailed:** you do not frame.
- A Lookout watching your target sees you as a visitor.

### Tips
- Frame the player the Sheriff is most likely to check, or a Town player the town already doubts.
- Frame a player on the same night the Mafia wants the town to look at them.

---

## Janitor

| | |
|---|---|
| **Team / type** | Mafia Support (`MS`) |
| **Unique** | No |
| **Attack / defense** | None / None |
| **Roleblock immune** | No |
| **Sheriff result** | Suspicious |

### What it does
Each night you **clean** one player. If that player **dies that night**, nobody learns their role or reads their last will: the
dawn announcement says the body could not be identified. **Only you** learn the role and the will, in your dawn recap.

- You have a **limited number of cleans**: one per 5 players, at least one. A clean is spent only when the player really
  dies. If your target survives, you keep it.
- You cannot target other Mafia.
- A clean hides the role and will only. The cause of death is still announced, and a death note is still shown.

### What you see
"You cleaned Maya (#3)'s body. They were a Sheriff." and, if they wrote one, their will.

### Night order
Visits are collected in step 6; cleaning is applied in step 12 (Deaths), only to players who died.

### Interactions
- **Roleblocked** or **jailed:** you do not clean.
- A Lookout watching your target sees you as a visitor.
- Visiting a Veteran on alert gets you shot.

### Tips
- Clean the player the Mafia is killing: the town loses its clue about who the Mafia wants dead.
- Do not waste cleans on players who are unlikely to die.
