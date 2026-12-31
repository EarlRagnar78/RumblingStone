# Combat — D&D 3.5 SRD Reference

<!-- indice: generato da scripts/indice_references.py, non scriverlo a mano -->
**In questo file**

- Combat Sequence
- Action Types per Round
- The Full Attack
- Attack Bonus Calculation
- Damage
- Conditions Quick Reference
- Attacks of Opportunity (AoO)
- Grapple
- Movement and Terrain
- Cover and Concealment
- Damage, Death, and Dying
<!-- /indice -->

Source: d20srd.org/srd/combat/

---

## Combat Sequence

1. **Roll Initiative**: d20 + DEX modifier (+ misc bonuses like Improved Initiative)
2. **Surprise round** (if applicable): only aware combatants act; only standard OR move action
3. **Combat rounds** (6 seconds each): all combatants act in initiative order

**Flat-footed**: Before your first action in combat (or if caught unaware). Lose DEX bonus to AC; cannot use Dodge bonus; cannot make attacks of opportunity.

---

## Action Types per Round

| Action Type | Count per Round | Examples |
|---|---|---|
| Standard | 1 | Attack, cast most spells, activate item |
| Move | 1 | Move speed, draw weapon, stand from prone |
| Full-Round | Replaces std+move | Full attack, charge (at speed), run |
| Free | Unlimited (GM discretion) | Drop item, speak phrase, cease concentration |
| Swift | 1 per round | Some spells/abilities (Complete Adventurer) |
| Immediate | 1 per round* | Immediate-action spells (uses next round's swift) |

*Only 1 immediate + 0 swift, OR 0 immediate + 1 swift per round.

**Convert actions downward**: Standard → Move; Full-Round → Standard+Move

---

## The Full Attack

A character who has multiple attacks from high BAB MUST take a Full-Round Action to use all of them. Moving AND attacking (single strike) = Standard Action only (no iteratives).

**Two-Weapon Fighting penalties (base):**
- Primary hand: −6
- Off hand: −10
- With Two-Weapon Fighting feat: −4/−4
- With light off-hand weapon (no feat): −4/−8
- With TWF feat + light off-hand: −2/−2

---

## Attack Bonus Calculation

**Melee attack:** BAB + STR mod + size mod + misc
**Ranged attack:** BAB + DEX mod + range penalty + size mod + misc
**Touch attack:** BAB + STR/DEX mod + size mod (ignores armor/natural/shield bonus to AC)
**Ranged touch attack:** as above, range penalty applies

**Power Attack**: Before attack roll, declare penalty to attack (up to BAB) → equal bonus to damage (two-handed: 2× damage bonus)

**Combat Expertise**: Before attack roll, declare penalty (up to 5) → equal dodge bonus to AC until next turn (requires INT 13)

---

## Damage

**Damage roll** = weapon die + STR mod (melee / thrown) + magic + misc
- Two-handed weapon: STR × 1.5 (round down)
- Off-hand weapon: STR × 0.5 (minimum +0 from strength, but penalties apply fully)

**Critical Hits**:
1. Roll within threat range (e.g., 18–20 for scimitar) → threat
2. Confirm: roll again; if it would hit the opponent's AC → critical
3. Roll damage crit-multiplier times (×2 standard, ×3 e.g. lance, ×4 e.g. scythe), **with all usual flat bonuses each time** (Str, enhancement, Power Attack). Exception: extra damage dice over and above the weapon's normal damage (sneak attack, *flaming*, etc.) are rolled only once — never multiplied. (Verified vs SRD Combat I.)

---

## Conditions Quick Reference

| Condition | Key Effects |
|---|---|
| Blinded | −2 AC, lose DEX to AC, −4 attacks, attackers get +2; 50% miss chance |
| Confused | Roll d% each round for action |
| Cowering | Lose DEX, −2 AC; no actions |
| Dazed | No actions; AC, saves normal |
| Dazzled | −1 attack rolls, Spot checks |
| Dead | Dead |
| Deafened | −4 Initiative; 20% spell failure; −4 Listen |
| Dying | −1 to −9 HP; unconscious, no actions; each round 10% chance to stabilize, otherwise lose 1 HP |
| Energy Drained | −1 effective level per negative level; −1 all d20 rolls per level |
| Entangled | −2 attacks, −4 DEX; move at half speed; spells need Concentration DC 15+spell level |
| Exhausted | STR/DEX −6; half speed; becomes fatigued after rest |
| Fascinated | Flat-footed; only Spot/Listen as free actions |
| Fatigued | STR/DEX −2; cannot run/charge |
| Flat-Footed | Lose DEX to AC; cannot make AoOs; before first turn |
| Frightened | Flee if possible; −2 attacks/saves/checks |
| Grappled | No DEX bonus to AC vs. opponents you aren't grappling; threaten no squares (no AoOs); limited actions; attacks inside grapple at −4 (light weapon only) |
| Helpless | DEX 0; attackers get +4 to hit; adjacent gets coup de grace |
| Incorporeal | Immune to nonmagic/mundane; 50% with magic; own attacks only affect incorporeal/ethereal |
| Invisible | +2 attacks; defenders lose DEX; 50% miss |
| Nauseated | Only move action; no attack/cast/concentration |
| Panicked | Drop items; flee; −2 attacks/saves/checks |
| Paralyzed | STR/DEX 0; helpless; falls prone |
| Petrified | Object; retain INT; immune to everything practically |
| Pinned | Held in grapple; only escape attempt; −4 AC vs. grappler; cannot cast (usually) |
| Prone | −4 melee attacks; +4 AC vs. ranged; −4 AC vs. melee; move = crawl (5 ft/move action) |
| Shaken | −2 attacks/saves/checks (not as severe as frightened/panicked) |
| Sickened | −2 attacks/damage/saves/checks |
| Stable | Dying but no longer losing HP; still unconscious |
| Staggered | 0 HP; only single actions (standard OR move) |
| Stunned | Lose DEX; drop items; no actions; attackers get +2 |
| Turned | Fleeing from cleric/paladin's turning |
| Unconscious | Helpless; asleep or knocked out |

---

## Attacks of Opportunity (AoO)

**Provoked by (in melee threatened area):**
- Moving out of a threatened square (not a 5-ft step)
- Making a ranged attack
- Casting a spell with Verbal/Somatic components (unless defensively: Concentration DC 15+spell level)
- Using a skill in melee (some skills)
- Standing from prone
- Drawing a weapon without Improved Draw / Quick Draw
- Retrieving a stored item

**AoO does NOT provoke unless stated otherwise.**

**Combat Reflexes feat**: DEX mod extra AoOs per round (still only 1 per triggering creature per round)

**5-foot step**: Free; does not provoke; only if you haven't moved otherwise this round.

---

## Grapple

1. Provoke AoO (unless you have Improved Grapple feat)
2. Make melee touch attack vs. opponent
3. If hits: opposed Grapple checks: d20 + BAB + STR mod + size mod
4. Success → grappling; both are grappled

**While grappling (Full-Round to do one):**
- Attack with light weapon or natural weapon (−4 attack)
- Pin opponent (opponent is pinned; you are still grappled)
- Damage opponent (deal unarmed/light weapon damage)
- Draw light weapon
- Escape grapple (opposed grapple or Escape Artist vs. grapple check)
- Retrieve spell component
- Cast defensively (very limited)

---

## Movement and Terrain

| Terrain | Cost |
|---|---|
| Normal | 1 sq = 5 ft |
| Difficult | 2 sq = 5 ft |
| Steep slope/rubble | 2 sq = 5 ft |
| Dense undergrowth | 4 sq = 5 ft |
| Mud/shallow water | 2 sq = 5 ft |
| Deep water/swimming | Swim check |

**Charge**: Move up to 2× speed in straight line; +2 to attack; −2 to AC until next turn; provokes AoO during movement if applicable

**Run**: 4× speed (3× in heavy armor); straight line; lose DEX bonus to AC (unless Run feat); can sustain Con-score rounds, then DC 10 Con checks

### Stairs

Source: d20srd.org/srd/dungeons.htm, «Miscellaneous Features» › «Stairs» (SRD 3.5).

- **Gradual stairs** (rise less than 5 ft per 5 ft of horizontal distance): no effect on movement. Attacking a foe below: +1 attack roll (higher ground). Most dungeon stairs are gradual, except spiral stairs.
- **Steep stairs** (45° or steeper): moving up, each square of stairs costs 2 squares of movement. Running or charging down: DC 10 Balance check on entering the first steep stairs square. Failure: stumble, movement ends 1d2×5 ft later. Failure by 5 or more: 1d6 damage and prone in the square where movement ends. Steep stairs raise Tumble DCs by 5.
- **Spiral stairs**: steep stairs. The central support gives cover (see Cover) against foes below.

---

## Cover and Concealment

**Cover:**
- Soft cover (other creatures): +4 AC vs. ranged
- Standard cover (half): +4 AC, +2 Reflex
- Improved cover (¾): +8 AC, +4 Reflex
- Total cover: Cannot be targeted directly

**Concealment (miss chance):**
- 20% concealment (light fog, foliage)
- 50% concealment (total darkness, Heavy concealment)
- Total concealment: target must guess square; 50% miss; cannot make AoOs

---

## Damage, Death, and Dying

| HP | State |
|---|---|
| ≥1 | Conscious and active |
| 0 | Staggered (standard OR move, not both) |
| −1 to −9 | Dying: unconscious, lose 1 HP/round |
| −10 or below | Dead |

**Massive Damage**: A single attack dealing 50+ damage (that doesn't already kill) → Fort save DC 15 or die regardless of remaining HP. Core rule in 3.5 (check `campaign/lore/house-rules.md` for any waiver).

**Stabilize**: Someone adjacent can use a DC 15 Heal check (standard action) to stabilize a dying character. Also: Heal spell, healing magic.

**Natural Stabilization**: 10% chance per round to stabilize naturally.

**Recovery (stable, unaided)**: each hour, 10% chance to regain consciousness (disabled at negative HP); on a failed roll, lose 1 HP. With help/rest: natural healing 1 HP/level per 8 hours of rest (×2 with complete bed rest for a full day and night).

### Rest and recovery — there is no short or long rest

3.5 and PF1e have **no short rest and no long rest** (those are 5e). What exists:

| Time | What comes back (SRD) |
|---|---|
| **8 hours of rest** (sleep or equivalent) | natural healing **1 HP per character level**; **1 point** of each temporarily damaged ability; *fatigued* removed; arcane casters (wizard 1 h of study, sorcerer/bard 15 min) regain spells after the rest; "per day" abilities refresh |
| **complete bed rest, a full day and night** | **2 HP per level**, 2 ability points |
| **each hour** | nonlethal damage heals **1 HP per character level**; *exhausted* becomes *fatigued* after 1 hour of complete rest |
| **divine casters** | prepare at a fixed time of day (1 hour of prayer); they need no rest, only that the time comes round |
| anything shorter | nothing comes back by itself: a pause is time to use wands, potions and spare spells |

A module that offers the party "a short rest" must say instead **how many hours**
and **what those hours give** under the rows above. `validate_modules.py` and
`validate_standalone.py` reject "riposo breve/lungo" and "short/long rest".

