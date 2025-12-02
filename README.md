# Mystical Adventures: Realm of Magic & Mystery

A full-featured Python RPG adventure game with Pygame GUI, web interface, weapons, battles, and character progression.

**Repository:** https://github.com/Purpl-1234/supreme-carnival

## 🎮 Play Online

**[Play the game now!](https://duty-beside-pine-plate.trycloudflare.com)** - Temporary public URL (created via Cloudflare Tunnel). This link is live while the tunnel is running from this workspace; for a permanent public link deploy to Render/Railway (see `DEPLOY.md`).

## Features

- **5 Playable Classes**: Warrior, Mage, Dark Knight, Paladin, Ranger
- **14+ Enemy Types & 4 Bosses**: Dragons, Phoenixes, Demons, Gods, and legendary boss encounters
- **⚔️ Weapon System**: Swords, Scythes, Sickles with damage bonuses and 15% synergy bonuses
- **40+ Unique Moves**: Class-specific abilities with cooldowns and mana costs
- **Status Effects**: Poison, burn, stun, slow, drain, and more
- **💾 Save/Load**: Persist your progress with JSON saves
- **Inventory System**: Potions, weapons, equipment management
- **Visual Polish**: Floating damage numbers, glowing borders, boss badges, weapon display
- **Web & GUI Versions**: Play in browser or with Pygame desktop app

## Quick Start

### Play Online (No Install)
Click the link above and play instantly in your browser!

### Run Locally

**Requirements**: Python 3.12 and Pygame 2.6.1 (or newer)

```bash
# Clone repository
git clone https://github.com/Purpl-1234/supreme-carnival.git
cd supreme-carnival

# Install dependencies
pip install -r requirements.txt

# Run GUI version
python adventure_game_gui.py

# Or run web version
# In production/cloud the server reads the `PORT` env var. Locally it defaults to 5000.
python web_server.py
# Then open http://localhost:5000
```

## Game Structure

- `adventure_game_gui.py` - Main Pygame GUI (1500+ lines, fully featured)
- `adventure_game.py` - CLI version with core logic
- `web_server.py` - Flask backend for web play
- `templates/game.html` - Web frontend
- `requirements.txt` - Dependencies

## Features Details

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
