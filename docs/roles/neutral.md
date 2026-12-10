# Neutral roles

Neutral roles do not belong to the Town or the Mafia. Each has its own goal.

**Neutral killers** (the Serial Killer, Werewolf and Arsonist) win only when **every Town, Mafia and other kind of neutral
killer is dead**. Killers of the **same kind are teammates**: if two Serial Killers are the last two alive, they win together.
If two different kinds are left (say a Werewolf and a Serial Killer), the game continues until one kind remains or the
stalemate rule ends it.

Back to the [roles overview](README.md).

---

## Serial Killer

| | |
|---|---|
| **Team / type** | Neutral Killing (`NK`) |
| **Unique** | No |
| **Attack / defense** | Basic / Basic |
| **Roleblock immune** | No |
| **Sheriff result** | Suspicious |

### Goal
Be the last one standing, with nobody left who could stop you. In practice: **be the only kind of killer left, with no Town
and no Mafia alive.**

### What it does
Each night you may kill one player. You have **Basic defense**, so Mafioso kills cannot hurt you.

### Interactions
- **Roleblocked:** you lash out and **attack whoever roleblocked you**, even if you had picked no target.
- **Jailed:** you lash out and **attack the Jailor** (a Basic attack; they die unless healed).
- Your Basic attack cannot kill a Godfather, another Serial Killer or an alert Veteran.
- A healed target survives your attack.
- Sheriffs see you as suspicious.

### Notes
- If two Serial Killers are the last two killers alive, they **win together**.
- You do not win while any other kind of killer (a Werewolf or an Arsonist) is alive.

### Tips
- Do not draw attention. Both Town and Mafia want you dead.
- Beware the Jailor and the Escort: they punish you, but only if you attack them.

---

## Werewolf

| | |
|---|---|
| **Team / type** | Neutral Killing (`NK`) |
| **Unique** | No |
| **Attack / defense** | Powerful / Basic |
| **Roleblock immune** | No |
| **Sheriff result** | Innocent on odd nights, Suspicious on even nights |

### Goal
Be the last kind of killer standing, with no Town and no Mafia alive. Several Werewolves win together.

### What it does
- **Odd nights (1, 3, 5, ...):** you have no ability.
- **Even nights (2, 4, 6, ...):** you may **rampage** at one player's house. You attack **the owner**, even if they are not
  home, **and everyone who visits that house**, each with a **Powerful** attack. You never attack yourself.
- Choose **your own house** to **stay home**: you attack only those who visit you.
- You have **Basic defense**.

### What you see
Nothing special: your victims die and are announced at dawn as killed by a Werewolf.

### Night order
Rampage attacks are built in step 9 together with the other attacks, from the visits of step 6.

### Interactions
- A **Doctor** who heals a victim saves them. A **Bodyguard** guarding a victim fights you: Powerful against your Basic
  defense, so you die.
- **Roleblocked** or **jailed:** you do not rampage.
- A visit to a house that is in jail fails, so a rampage at a prisoner does nothing.
- A Sheriff sees you as innocent on odd nights and suspicious on even nights. An Investigator puts you with the Sheriff and
  the Executioner.

### Tips
- Stay home on a night you expect healers and protectors to be busy, or rampage at a house a Doctor is likely to visit.
- You are weakest on odd nights, so stay quiet.

---

## Arsonist

| | |
|---|---|
| **Team / type** | Neutral Killing (`NK`) |
| **Unique** | No |
| **Attack / defense** | Unstoppable (fire) / Basic |
| **Roleblock immune** | No |
| **Sheriff result** | Suspicious |

### Goal
Be the last kind of killer standing, with no Town and no Mafia alive. Several Arsonists win together.

### What it does
Each night you may do **one** of two things:

- **Douse** one player. Dousing is **silent**: the player is never told. **Anyone who visits your house** is doused too.
- **Ignite.** Every doused player burns, **and so does anyone who visits a doused player that night**. Fire is
  **Unstoppable**, so no Doctor or Bodyguard can stop it. Everyone burned leaves your list.

You have **Basic defense**.

### What you see
At every dawn you receive the **list of doused players** who are still alive (or a note that nobody is doused).

### Night order
Ignite attacks are built in step 9 from last night's list. Dousing is added after the attacks, so a player doused tonight
is not burned tonight.

### Interactions
- **Roleblocked** or **jailed:** you do not douse or ignite. Players who visit you are still doused, unless you are in jail.
- Doused players are never told, so a Lookout watching you only sees the visitors.
- A doused player who dies by other means leaves your list.

### Tips
- Be patient: douse many players, then ignite once.
- Visitors to your house are a free douse, so a quiet night at home is not wasted.

---

## Jester

| | |
|---|---|
| **Team / type** | Neutral Evil (`NE`) |
| **Unique** | No |
| **Attack / defense** | Unstoppable (haunt only) / None |
| **Roleblock immune** | No |
| **Sheriff result** | Innocent |

### Goal
Get yourself **lynched** by the town.

### What it does
You have no ability while alive. If the town lynches you:

1. **You win**, and the town is told so. **The game keeps going** for everyone else.
2. Your ghost may **haunt** one living player **who voted guilty** against you. Haunting is an **Unstoppable** attack
   and kills them.
3. The haunt is a night action. It stays available until you use it, so you can wait until a later night.

### Interactions
- Doctors cannot stop a haunt.
- If everyone who voted guilty is already dead, there is nobody left to haunt.
- Neutral Evil roles do **not** stop the Town or the Mafia from winning. If *only* Neutral Evil roles remain alive, the
  game ends in a **draw**.
- The Jester appears **innocent** to the Sheriff.

### Tips
- Be suspicious, but not too suspicious. If the town is sure you are the Jester, they will not lynch you.
- Your "win" is shared with whichever team finishes the game.
