# Mystical Adventures: Realm of Magic & Mystery

A complex fantasy adventure game with multiple magic systems, character classes, and strategic combat mechanics.

## Features

### 🎮 Character Classes (5 Options)

1. **Warrior** - Physical powerhouse with earth affinities
   - High HP and Defense
   - Moves: Slash, Power Strike, Whirlwind, Shield Bash, Earthquake
   - Special: Heroic Stand (boost defense)

2. **Mage** - Intelligence-based spellcaster
   - High Mana and Magic Defense
   - Elemental spells: Fireball, Blizzard, Lightning Storm
   - Special: Spell Amplification (50% damage boost)

3. **Dark Knight** - Hybrid dark magic warrior
   - Balanced stats with dark magic affinity
   - Moves: Shadow Slash, Dark Pulse, Life Drain, Curse, Infernal Flame
   - Special: Dark Ascension (stat boost)

4. **Paladin** - Holy defender and healer
   - Light magic specialist with support abilities
   - Moves: Holy Strike, Divine Light, Heal, Holy Shield, Sanctified Smite
   - Special: Divine Blessing (protect allies)

5. **Ranger** - Agile ranged attacker
   - High Dexterity and Speed
   - Moves: Arrow Shot, Multi-Shot, Wind Arrow, Root Strike, Volley
   - Special: Eagle Eye (guaranteed accuracy)

### ✨ Magic Systems

- **Elemental Magic**: Fire, Water, Earth, Air, Lightning, Ice
- **Dark Magic**: Life drain, curses, shadow attacks
- **Light Magic**: Holy attacks, healing, protection
- **Nature Magic**: Earth and air-based spells
- **Arcane Magic**: Pure arcane damage

### ⚔️ Combat Mechanics

- **Physical Attacks**: Based on Strength stat
- **Magic Attacks**: Based on Intelligence stat
- **Hybrid Moves**: Combination of physical and magical damage
- **Defensive Moves**: Reduce incoming damage
- **Utility Moves**: Healing, buffs, debuffs
- **Accuracy System**: Moves can miss based on accuracy rating
- **Cooldowns**: Some powerful moves require cooldown turns
- **Status Effects**: Stuns, slows, curses, buffs

### 📊 Character Progression

- Level system with experience gain
- Stat bonuses from leveling
- Multiple magic schools and element affinities
- Resistance systems for different damage types

### 🗺️ Exploration

Discover and battle in multiple locations:
- **Dark Forest** - Shadow creatures
- **Volcanic Crater** - Fire elementals and dragons
- **Frozen Tundra** - Ice giants and blizzard wisps
- **Ancient Temple** - Cursed priests and guardians
- **Abyss Gate** - Demon lords and chaos elementals

## How to Play

### Starting the Game

```bash
python adventure_game.py
```

### Running the Pygame GUI (recommended)

If you have Pygame installed, the game will prefer the graphical interface. You can also run the GUI directly:

```bash
python adventure_game_gui.py
```

Or use the provided launcher which prefers a virtualenv if present:

```bash
./run_game.sh gui   # launches GUI
./run_game.sh cli   # launches text CLI
```

### Dependencies

Install requirements with pip (preferably in a virtualenv):

```bash
pip install -r requirements.txt
```

### Main Menu Options

1. **Explore** - Venture into dangerous locations and engage in combat
2. **View Character Stats** - See detailed character information
3. **View Character Moves** - Review all available abilities
4. **View Inventory** - Check collected items
5. **Rest** - Restore HP and Mana
6. **Quit** - Exit the game

### Battle System

During battles:
- Choose a move from your available moves list
- Select a target from living enemies
- Watch the battle unfold with detailed logs
- Status effects (buffs/debuffs) apply during combat
- Moves with cooldowns cannot be used until ready

### Combat Tips

- **Manage Mana**: Magic attacks cost mana, plan carefully
- **Use Cooldowns Strategically**: Save powerful moves for critical moments
- **Exploit Affinities**: Characters gain damage bonuses with certain elements
- **Leverage Resistances**: Dark Knights resist dark magic, Paladins resist light magic
- **Special Abilities**: Use powerful special moves when needed
- **Defensive Moves**: Don't just attack - use defense and healing moves to survive

### Character Building Strategies

- **Warrior**: Focus on physical damage and defense
- **Mage**: Manage mana carefully, use area-of-effect spells
- **Dark Knight**: Use Life Drain to sustain yourself
- **Paladin**: Use healing moves to support yourself
- **Ranger**: Use accuracy and speed for consistent damage

## Game Progression

- Defeat enemies to gain experience and level up
- Higher levels unlock more challenging locations
- Each defeated enemy grants stat improvements
- Rest between battles to restore resources

## Game Over Conditions

- **Victory**: Defeat all enemies in a location
- **Defeat**: Your HP reaches 0

## Stats Explained

- **HP** - Health points (determines how much damage you can take)
- **Mana** - Magic points (required to cast spells)
- **Strength** - Increases physical attack damage
- **Intelligence** - Increases magic attack damage
- **Dexterity** - Improves accuracy and speed
- **Defense** - Reduces physical damage taken
- **Magic Defense** - Reduces magic damage taken
- **Speed** - Affects action order (affects cooldown timing)

## Enjoy Your Adventure!

Will you become a legendary hero? The fate of the realm rests in your hands!
