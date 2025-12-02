# Mystical Adventures: How to Play

## Starting the Game

Run the game with:
```bash
python adventure_game_gui.py
```

## Main Menu

When you launch the game, you'll see the main menu with two options:
- **Start Game** - Begin your adventure
- **Quit** - Exit the game

Click "Start Game" to proceed.

## Character Selection

Choose your character class. Each has unique strengths, weaknesses, and abilities:

### 1. **Warrior** ⚔️
- **Strengths:** High HP, Defense, Physical Damage
- **Weaknesses:** Low Magic Defense
- **Best For:** Tank/Physical damage dealer
- **Signature Moves:** Slash, Power Strike, Earthquake, Heroic Stand
- **Element Affinity:** Earth, Fire
- **Special Ability:** Heroic Stand (defensive boost)

### 2. **Mage** 🔮
- **Strengths:** High Intelligence, Mana, Magic Defense
- **Weaknesses:** Low HP, Physical Defense
- **Best For:** Magical damage dealer
- **Signature Moves:** Fireball, Blizzard, Lightning Storm, Arcane Burst
- **Element Affinity:** Fire, Lightning
- **Special Ability:** Spell Amplification (50% damage boost next spell)

### 3. **Dark Knight** 🌑
- **Strengths:** Balanced stats, Dark Magic, Life Drain
- **Weaknesses:** Vulnerable to Light Magic
- **Best For:** Hybrid fighter with sustain
- **Signature Moves:** Shadow Slash, Dark Pulse, Life Drain, Curse
- **Element Affinity:** Dark, Fire
- **Special Ability:** Dark Ascension (stat boost)

### 4. **Paladin** ⚡
- **Strengths:** Holy Magic, Healing, Strong resistances
- **Weaknesses:** Moderate damage output
- **Best For:** Support/Healer
- **Signature Moves:** Holy Strike, Divine Light, Heal, Holy Shield
- **Element Affinity:** Light, Water
- **Special Ability:** Divine Blessing (group buff)

### 5. **Ranger** 🏹
- **Strengths:** High Dexterity, Speed, Accuracy
- **Weaknesses:** Lower HP and Defense
- **Best For:** Quick striker with nature magic
- **Signature Moves:** Arrow Shot, Wind Arrow, Multi-Shot, Volley
- **Element Affinity:** Air, Earth
- **Special Ability:** Eagle Eye (guaranteed accuracy + damage boost)

## Location Selection

After choosing your character, select a location to explore. Each location has different enemies and difficulty levels:

### Locations (in order of difficulty):

1. **Dark Forest** (Level 1)
   - Enemies: Shadow Wraith, Forest Guardian
   - Best for: Learning the game mechanics

2. **Volcanic Crater** (Level 2)
   - Enemies: Fire Dragon, Phoenix Guardian
   - First mythical creatures!

3. **Frozen Tundra** (Level 2)
   - Enemies: Frost Giant, Blizzard Wisp
   - Ice-focused enemies

4. **Ancient Temple** (Level 3)
   - Enemies: Corrupted Demon, Temple Guardian
   - Dark magic users

5. **Abyss Gate** (Level 4)
   - Enemies: Leviathan, Demon Prince
   - Challenging mythical bosses

6. **Mythical Peak** (Level 4-5)
   - Enemies: Mountain Titan, Sky God
   - Ultimate challenge

7. **Hell's Inferno** (Level 5)
   - Enemies: Demon Lord, Infernal Dragon
   - Extreme difficulty

8. **Celestial Realm** (Level 5-6)
   - Enemies: Light God, Eternal Phoenix
   - Final boss area

## Battle System

### Interface Breakdown:

**Left Panel (Player Status):**
- Your character name and class
- Current HP (red bar)
- Current Mana (blue bar)
- Current Level

**Right Panels (Enemy Status):**
- Enemy names and HP bars
- Shows all active enemies

**Bottom (Move Selection):**
- Click buttons to use moves
- First 5 buttons: Regular moves
- 6th button: Special ability

**Center (Battle Log):**
- Shows all actions during combat
- Displays damage dealt and taken
- Shows special effects applied

### Combat Mechanics:

1. **Click a Move Button**
   - Choose from your 5 regular moves or special ability
   - Button shows if move is unavailable:
     - "(No Mana)" = Not enough mana
     - "(CD)" = Cooldown active

2. **Automatic Enemy Turn**
   - After you act, all living enemies attack
   - Their moves are chosen randomly

3. **Continue Until Battle Ends**
   - Battle ends when all enemies or you are defeated
   - Victory = Level up + Rewards
   - Defeat = Game Over

### Move Types Explained:

- **Physical:** Damage based on Strength stat
- **Magic:** Damage based on Intelligence stat, uses Mana
- **Hybrid:** Mix of physical and magical damage
- **Defensive:** Reduces incoming damage for next turns
- **Utility:** Support moves like Healing

## Stats & Progression

### Character Stats:

- **HP** - Health Points (take damage to reduce)
- **Mana** - Magic resource (spent on spells)
- **Strength** - Increases physical damage
- **Intelligence** - Increases magical damage
- **Dexterity** - Increases accuracy and speed
- **Defense** - Reduces physical damage taken
- **Magic Defense** - Reduces magical damage taken
- **Speed** - Affects cooldown reduction

### Element System:

Each character has element affinities (bonuses) and resistances (damage reduction):

**Elements:** Fire, Water, Earth, Air, Lightning, Ice, Dark, Light

**Magic Schools:** Elemental, Dark, Light, Nature, Arcane

Your affinities determine how much bonus damage you deal and receive from certain elements.

### Leveling:

- Win battles to gain experience
- Level up when you win (automatic)
- Gain +10 max HP and +5 max Mana per level
- Stats increase with levels

## Enemy Types

### Regular Enemies:
- Shadow Wraith, Forest Guardian, Frost Giant, etc.
- Moderate stats and moves

### Mythical Creatures:

**Dragons** 🐉
- Massive HP and Strength
- Fire-based attacks
- Special: Apocalypse Inferno (devastating)

**Phoenix** 🔥
- High Intelligence, can heal self
- Fire specialist
- Resurrect capability

**Gods** ⚡
- Extremely high stats across the board
- Lightning and Light magic
- Ultimate power moves

**Leviathan** 🌊
- Massive defensive tank
- Water-based attacks
- Devastating AOE abilities

**Demons** 😈
- High damage output
- Dark magic specialist
- Weakens enemies with Corruption

**Titans** 🏔️
- Incredible Strength and Defense
- Earth-based attacks
- Physical devastation

## Strategy Tips

### Early Game (Levels 1-2):
- Use basic attacks to manage Mana
- Save Mana for healing/defensive moves
- Learn each class's strengths

### Mid Game (Levels 3-4):
- Balance offense and defense
- Use cooldown moves strategically
- Exploit enemy weaknesses

### Late Game (Levels 5+):
- Manage Mana carefully
- Use special abilities at critical moments
- Combine defensive and offensive moves

### Class-Specific Strategies:

**Warrior:**
- Alternate between attacks and defensive moves
- Use Earthquake for big damage
- Heroic Stand when health is low

**Mage:**
- Cast high-damage spells
- Use Mana Shield when taking damage
- Save Spell Amplification for strong spells

**Dark Knight:**
- Use Life Drain to heal while damaging
- Curse to weaken enemies
- Dark Ascension for stat boost mid-battle

**Paladin:**
- Use Heal regularly to survive
- Divine Light for consistent damage
- Holy Shield when expecting heavy damage

**Ranger:**
- Use Arrow Shot (no Mana cost) when low on Mana
- Multi-Shot and Volley for high damage
- Eagle Eye before tough enemies

## Combat Tips

1. **Mana Management**
   - Basic attacks have 0 or low Mana cost
   - Plan ahead for your powerful moves
   - Don't waste Mana on weak moves

2. **Cooldowns**
   - Powerful moves have cooldowns
   - Use cooldown time to plan next moves
   - Alternate between different moves

3. **Status Effects**
   - Stuns prevent enemy actions
   - Slows reduce enemy speed/defense
   - Curses weaken enemy stats
   - Buffs increase your stats

4. **Element Strategy**
   - Use element affinities for bonus damage
   - Avoid elements enemies resist
   - Light magic beats Dark enemies
   - Dark magic beats Light enemies

5. **Accuracy**
   - Some moves have lower accuracy
   - Dexterity increases accuracy
   - Misses waste Mana and turns

## Menu Controls

After each battle, you can:
- **Continue** - Go back to location select
- **Back to Menu** - Return to main menu
- **View Stats** - Check your character details (on location select screen)

## Game Over

Your adventure ends if your HP reaches 0. You can start a new game from the main menu.

## Winning Conditions

- Defeat all enemies in a location to win that battle
- Progress through all locations to become the ultimate hero
- Reach Celestial Realm for the true ending

## Advanced Gameplay

### Stat Bonuses:
- Each character class has different starting stats
- Leveling increases HP and Mana permanently
- Stat changes from effects are temporary (status effects)

### Affinity System:
- Characters gain bonus damage with their affinity elements
- Enemies also have affinities (beware!)
- Strategic element use is key to victory

### Magic Schools:
- Different magic types have different effects
- Some enemies resist certain schools
- Diversify your magic usage

## FAQ

**Q: My Mana is too low!**
A: Use basic attacks (0 Mana cost) or rest at the location select screen.

**Q: I keep missing attacks!**
A: Your Dexterity is low. Choose accurate moves or use defensive moves to survive.

**Q: How do I heal?**
A: Use healing moves (Heal, Rising Flames, Life Drain) or rest between battles.

**Q: Are some locations impossible?**
A: Difficulty scales with levels. Return after leveling up to beat harder areas!

**Q: Can I change characters mid-game?**
A: No, select carefully. You can restart a new game from the menu though.

**Q: What's the best character?**
A: All are balanced! Choose based on your playstyle:
- Like tanks? → Warrior
- Like casting spells? → Mage
- Like healing? → Paladin
- Like dark magic? → Dark Knight
- Like speed? → Ranger

## Have Fun!

The game is designed for exploration and experimentation. Try different strategies, learn enemy patterns, and become the ultimate adventurer. Good luck in the Realm of Magic & Mystery! 🌟

---

**Game Version:** Mystical Adventures v1.0
**Created:** 2025
**Status:** Ready to Play!
