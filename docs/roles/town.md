# Town roles

The Town wins by eliminating every threat: all the Mafia and all Serial Killers. Neutral roles that do not kill (like
the Jester) do not have to be removed. Town roles all share the goal *"Lynch every criminal and evildoer."*

Back to the [roles overview](README.md).

---

## Jailor

| | |
|---|---|
| **Team / type** | Town Leader (`Jailor`) |
| **Unique** | Yes. Every game has exactly one Jailor |
| **Attack / defense** | Unstoppable (execution) / None |
| **Roleblock immune** | Yes |
| **Sheriff result** | Innocent |

### What it does
Each **day** you choose one player to jail. At dusk that player is locked up for the night. While they are jailed you
can talk to them privately and, if you want, **execute** them.

- The prisoner **cannot use their ability** tonight, and **nobody can harm them** (attacks against them fail).
- The conversation is **anonymous**: the prisoner sees you only as "Jailor" in the Jail channel, and you talk to them by
  sending messages to the bot in your DMs.
- **Execute** is a button on your night prompt. An execution is an Unstoppable attack, so Doctors cannot save the
  victim.
- If you execute a **Town** member, you **lose your executions for the rest of the game**. You can still jail.

### What you see
- A prompt each day to pick a prisoner (you can change your pick until the day ends).
- At night, a prompt with an Execute toggle, and the prisoner's messages relayed to your DMs. Only messages that do
  not start with `monke ` are relayed.

### Night order
Jail takes effect first (the prisoner's action is cancelled), and the execution resolves with the other attacks. See
[How the night resolves](../rules.md#how-the-night-resolves).

### Interactions
- **Jailed Serial Killer:** lashes out and attacks you. Basic attack versus your lack of defense: you die unless a Doctor heals you.
- **Jailed Mafia member:** can read the Mafia Lair but cannot talk there tonight. If it is the Godfather, his order is
  lost and the Mafioso decides alone.
- **Visits to the prisoner fail.** The visitor is told the target was in jail. Attackers are told their attack was
  stopped, and the prisoner is told they were attacked in jail (once, however many tried).
- If the Jailor dies during the day, no one is jailed that night.

### Tips
- Interrogate before you execute. You have no way to verify what a prisoner says, so look for contradictions.
- Jailing a confirmed or suspected killer also protects the town for the night.
- Revealing yourself is risky, but a believable Jailor can anchor the town.

---

## Veteran

| | |
|---|---|
| **Team / type** | Town Killing (`TK`) |
| **Unique** | Yes |
| **Attack / defense** | Powerful / None (Basic while on alert) |
| **Roleblock immune** | Yes |
| **Sheriff result** | Innocent |

### What it does
On any night you may **go on alert**. Everyone who visits you that night is shot, friend or foe. You have a limited
number of alerts, equal to **one per five players in the game, minimum one** (so 5 to 9 players: 1 alert; 10 to 14: 2;
15 to 19: 3; 20: 4).

While on alert you have **Basic defense**, so a Mafioso or Serial Killer attack cannot kill you.

### What you see
- A toggle button on your night prompt, with your alerts remaining.
- A note at dawn if you shot a visitor.

### Interactions
- Visits that trigger a shot: investigating, healing, roleblocking and killing. Jailing, executing and haunting are not
  visits.
- An **Escort** who targets you cannot block you, and is shot for visiting.
- A **killer** who visits you on alert is shot **and** their attack fails.
- Alerting uses up an alert even if nobody visits.
- Being **roleblocked** does not apply to you, but being **jailed** does cancel your alert.

### Tips
- Alerts are scarce. Save them for nights you expect trouble, such as after you have claimed Veteran.
- You can kill Town by accident. Think twice before alerting if you trust the town's investigators.

---

## Sheriff

| | |
|---|---|
| **Team / type** | Town Investigative (`TI`) |
| **Unique** | No |
| **Attack / defense** | None / None |
| **Roleblock immune** | No |
| **Sheriff result** | Innocent |

### What it does
Each night you investigate one player and learn whether they are **innocent** or **suspicious**.

| Result | Meaning |
|---|---|
| Innocent | Any Town role, the **Godfather** or the **Jester** |
| Suspicious | The Mafioso, the Consigliere, the Consort, the Framer, a Serial Killer, or anyone **framed** that night |

### What you see
A line in your dawn recap. Everything you learn is also saved in `/journal`.

### Interactions
- **The Godfather looks innocent.** A clean result is not a guarantee.
- **Roleblocked:** you learn nothing and are told you were blocked.
- **Jailed:** you cannot investigate.

### Tips
- Do not out yourself too early; the Mafia will want you dead.
- Combine results with other information. "Innocent" can still be the Godfather or the Jester.

---

## Doctor

| | |
|---|---|
| **Team / type** | Town Protective (`TP`) |
| **Unique** | No |
| **Attack / defense** | None / None |
| **Roleblock immune** | No |
| **Sheriff result** | Innocent |

### What it does
Each night you protect one player. A healed player survives any attack **below Unstoppable**, regardless of their
defense. You may **heal yourself** a limited number of times per game: one per 5 players, at least one (the same scaling as
the Veteran's alerts).

### What you see
- If your patient was attacked, you are told so.
- The patient is told they were attacked and saved.
- Attackers are told their target was healed.

### Interactions
- **Cannot** stop Jailor executions or Jester haunts (Unstoppable).
- Healing a Veteran who is on alert does not stop the Veteran from shooting you.
- **Roleblocked** or **jailed:** the heal does not happen.

### Tips
- Guess what the killers want. Healing the player who is most loudly "claiming" a strong role often pays off.
- Save your self-heals for when you think you are a target.

---

## Escort

| | |
|---|---|
| **Team / type** | Town Support (`TS`) |
| **Unique** | No |
| **Attack / defense** | None / None |
| **Roleblock immune** | Yes |
| **Sheriff result** | Innocent |

### What it does
Each night you **roleblock** one player: their night ability does not work. They are told they were blocked.

- The **Jailor**, **Veteran**, other **Escorts** and **Consorts** are immune. You are told the target is immune.
- Roleblocking a **Serial Killer** makes them attack **you** instead of their target.
- Roleblocking the **Godfather** or **Mafioso** cancels their part of the kill (see
  [The Mafia kill chain](../rules.md#the-mafia-kill-chain)).

### Interactions
- Visiting a Veteran on alert gets you shot.
- If your target is in jail, the roleblock fails ("target in jail").

### Tips
- Blocking a killer is as good as saving their victim, but blocking a Serial Killer is dangerous for you.
- Blocking someone who "should" have used an ability and getting a result of nothing can reveal their role.

---

## Vigilante

| | |
|---|---|
| **Team / type** | Town Killing (`TK`) |
| **Unique** | No |
| **Attack / defense** | Basic / None |
| **Roleblock immune** | No |
| **Sheriff result** | Innocent |

### What it does
You have **three bullets** for the whole game. From the **second night** on, you may shoot one player each night. A bullet is
spent only when the shot is really fired (a roleblocked or jailed Vigilante keeps it).

**Guilt.** If your shot **kills a Town player**, you die by your own hand the **following night**. Nothing can stop that: not a
Doctor, not a Bodyguard. Killing a Mafia member, a Neutral or someone who was healed carries no guilt.

### What you see
- A warning at dawn if you killed an innocent ("The guilt will destroy you tomorrow night").
- The usual result for a target that was healed or too strong.

### Night order
Your shot is a Basic attack evaluated with the others in step 9 of [How the night resolves](../rules.md#how-the-night-resolves).
Guilt is applied at step 12 (Deaths).

### Interactions
- **Doctor:** a healed target survives and you feel no guilt.
- **Bodyguard:** a guarded target is protected; the blow lands on the Bodyguard (a Town player), so **you** feel the guilt.
- **Godfather, Serial Killer, alert Veteran:** Basic defense, so your Basic shot cannot kill them.
- **Death note:** you can write one; it is shown only if your shot kills.

### Tips
- Do not shoot on a hunch. Wait for a Sheriff result or a clear claim.
- You cannot shoot on night 1, so use it to listen and plan.

---

## Bodyguard

| | |
|---|---|
| **Team / type** | Town Protective (`TP`) |
| **Unique** | No |
| **Attack / defense** | Powerful (in a guard fight) / None |
| **Roleblock immune** | No |
| **Sheriff result** | Innocent |

### What it does
Each night you **guard** one player. If that player is attacked, you and the attacker **fight**: the attacker takes
a Powerful hit and the blow lands on you instead. You usually both die and your target lives.

**Self-guards.** You may guard **yourself** a limited number of times per game: one per 5 players, at least one (the same scaling as
the Veteran's alerts). Guarding yourself does not save you from an attack, but it takes your attacker with you. A Doctor who heals
you can still save you.

- Each Bodyguard fights **once a night**. If two attackers come for the same target and only one Bodyguard guards it, the second
  attacker gets through.
- **Unstoppable** attacks (executions, haunts) cannot be guarded against.
- A **Doctor** who heals you can save you from the blow, but your hit on the attacker still lands.

### What you see
"You stepped in and fought" at dawn, usually followed by your death. The guarded player is told a Bodyguard saved them.

### Night order
Guards are set up before step 9 (Attacks); each attack below Unstoppable is checked against the guards of its target.

### Interactions
- **Roleblocked** or **jailed:** you do not guard.
- **Guarding a prisoner:** the visit fails.
- **Attackers with Powerful defense:** none exist yet, so every attacker takes the hit.
- **Death note:** you can write one; it is shown on the body of an attacker you killed.

### Tips
- Guard the player the Mafia or a killer most wants dead, such as a claimed Sheriff.
- A guarded Doctor, plus a Doctor healing the Bodyguard, makes a very hard target.

---

## Lookout

| | |
|---|---|
| **Team / type** | Town Investigative (`TI`) |
| **Unique** | No |
| **Attack / defense** | None / None |
| **Roleblock immune** | No |
| **Sheriff result** | Innocent |

### What it does
Each night you **watch** one player's house (your own included) and learn the names of **everyone who visited** it. You do not learn
what they did, only who came. If nobody visited, you are told so.

### What you see
A line in your dawn recap and in `/journal`, for example "You watched Maya (#3)'s house. Visitors: Sam (#2), Lee (#4)."

### Night order
Visits are collected in step 6; your report is made in step 10, after attacks, from the visits that really happened.

### Interactions
- Visits that **failed** (roleblocked visitors, visits to the prisoner) are not seen.
- Watching a **Veteran on alert** counts as a visit: you are shot.
- Two Lookouts watching the same house see each other. Your own watch of your own house is not a visit, so nobody sees it.
- A Mafioso carrying out the Godfather's order is the visitor you see.

### Tips
- Watch the people the town trusts. A "protector" who visited a victim is a good lead.
- Many visitors are innocent. Doctors, Escorts and Bodyguards visit too.

---

## Investigator

| | |
|---|---|
| **Team / type** | Town Investigative (`TI`) |
| **Unique** | No |
| **Attack / defense** | None / None |
| **Roleblock immune** | No |
| **Sheriff result** | Innocent |

### What it does
Each night you **investigate** one player and learn which **bucket** of 3 or 4 roles they belong to. Buckets are fixed, so the
same role always gives the same result. See [the bucket table](README.md#what-the-investigator-sees).

### What you see
A clue and the list of roles in the bucket, for example: "Your target has an assortment of knives and scalpels. They are a
Doctor, Serial Killer or Disguiser." Results are saved in `/journal`.

### Night order
Step 10 of [How the night resolves](../rules.md#how-the-night-resolves).

### Interactions
- A **framed** player always shows as bucket 6 (Framer, Vampire or Jester).
- **Roleblocked** or **jailed:** you learn nothing.
- Visiting a Veteran on alert gets you shot.

### Tips
- Combine buckets: if two different players share a bucket with only one role in the game, you may have found it.
- A result naming a role the game does not have (such as Ambusher) is normal and tells you nothing extra.
