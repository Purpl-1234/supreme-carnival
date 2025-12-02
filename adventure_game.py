import random
from enum import Enum
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from dataclasses import dataclass, field

# Enums for game elements
class ElementType(Enum):
    FIRE = "Fire"
    WATER = "Water"
    EARTH = "Earth"
    AIR = "Air"
    LIGHTNING = "Lightning"
    ICE = "Ice"
    DARK = "Dark"
    LIGHT = "Light"

class MagicSchool(Enum):
    ELEMENTAL = "Elemental"
    DARK = "Dark"
    LIGHT = "Light"
    NATURE = "Nature"
    ARCANE = "Arcane"

class MoveType(Enum):
    PHYSICAL = "Physical"
    MAGIC = "Magic"
    HYBRID = "Hybrid"
    DEFENSIVE = "Defensive"
    UTILITY = "Utility"

# Data classes
@dataclass
class Move:
    name: str
    move_type: MoveType
    base_damage: int
    mana_cost: int
    element: Optional[ElementType] = None
    magic_school: Optional[MagicSchool] = None
    accuracy: float = 1.0
    effect: str = ""  # Description of special effects
    cooldown: int = 0

    def __str__(self):
        return f"{self.name} ({self.move_type.value}) - DMG: {self.base_damage}, MANA: {self.mana_cost}"

@dataclass
class Stat:
    hp: int = 100
    mana: int = 50
    strength: int = 10
    intelligence: int = 10
    dexterity: int = 10
    defense: int = 5
    magic_defense: int = 5
    speed: int = 10

    def get_total_stats(self):
        return sum([self.hp, self.mana, self.strength, self.intelligence, 
                   self.dexterity, self.defense, self.magic_defense, self.speed])

@dataclass
class StatusEffect:
    name: str
    duration: int
    effect_type: str  # "buff" or "debuff"
    stat_changes: Dict[str, int] = field(default_factory=dict)
    
    def apply(self, character):
        for stat, change in self.stat_changes.items():
            if hasattr(character.stats, stat):
                setattr(character.stats, stat, getattr(character.stats, stat) + change)

class Character(ABC):
    def __init__(self, name: str, char_class: str, stats: Stat, moves: List[Move] = None):
        self.name = name
        self.char_class = char_class
        self.stats = stats
        self.current_hp = stats.hp
        self.current_mana = stats.mana
        self.moves = moves or []
        self.status_effects: List[StatusEffect] = []
        self.level = 1
        self.experience = 0
        self.affinity = {}  # Element affinities
        self.magic_resistance = {}  # Resistance to different magic schools
        self.move_cooldowns: Dict[str, int] = {}
        
    @abstractmethod
    def get_class_moves(self) -> List[Move]:
        pass
    
    @abstractmethod
    def get_special_ability(self) -> Move:
        pass
    
    def take_damage(self, damage: int, element: Optional[ElementType] = None) -> int:
        """Calculate actual damage taken considering defenses and affinities"""
        damage_reduction = self.stats.defense * 0.1
        final_damage = max(1, int(damage * (1 - damage_reduction / 100)))
        
        # Element affinity modifier
        if element and element in self.affinity:
            final_damage = int(final_damage * (1 + self.affinity[element]))
        
        self.current_hp -= final_damage
        return final_damage
    
    def take_magic_damage(self, damage: int, school: Optional[MagicSchool] = None) -> int:
        """Calculate magic damage with magic defense"""
        damage_reduction = self.stats.magic_defense * 0.15
        final_damage = max(1, int(damage * (1 - damage_reduction / 100)))
        
        # Magic school resistance
        if school and school in self.magic_resistance:
            final_damage = int(final_damage * (1 + self.magic_resistance[school]))
        
        self.current_hp -= final_damage
        return final_damage
    
    def heal(self, amount: int) -> int:
        """Heal character"""
        actual_heal = min(amount, self.stats.hp - self.current_hp)
        self.current_hp += actual_heal
        return actual_heal
    
    def restore_mana(self, amount: int) -> int:
        """Restore mana"""
        actual_restore = min(amount, self.stats.mana - self.current_mana)
        self.current_mana += actual_restore
        return actual_restore
    
    def use_move(self, move: Move) -> bool:
        """Check if character can use a move"""
        if self.current_mana < move.mana_cost:
            return False
        if move.name in self.move_cooldowns and self.move_cooldowns[move.name] > 0:
            return False
        
        self.current_mana -= move.mana_cost
        if move.cooldown > 0:
            self.move_cooldowns[move.name] = move.cooldown
        return True
    
    def update_cooldowns(self):
        """Reduce cooldown timers"""
        for move in self.move_cooldowns:
            if self.move_cooldowns[move] > 0:
                self.move_cooldowns[move] -= 1
    
    def add_status_effect(self, effect: StatusEffect):
        """Add a status effect"""
        self.status_effects.append(effect)
        effect.apply(self)
    
    def update_status_effects(self):
        """Update status effect durations"""
        self.status_effects = [e for e in self.status_effects if e.duration > 0]
        for effect in self.status_effects:
            effect.duration -= 1
    
    def is_alive(self) -> bool:
        return self.current_hp > 0
    
    def get_status_display(self) -> str:
        status = f"\n{self.name} ({self.char_class})"
        status += f"\n  HP: {self.current_hp}/{self.stats.hp}"
        status += f"\n  Mana: {self.current_mana}/{self.stats.mana}"
        status += f"\n  Level: {self.level}"
        if self.status_effects:
            status += f"\n  Status: {', '.join([e.name for e in self.status_effects])}"
        return status

class Warrior(Character):
    def __init__(self, name: str):
        stats = Stat(hp=150, mana=30, strength=18, intelligence=8, 
                     dexterity=12, defense=12, magic_defense=5, speed=10)
        super().__init__(name, "Warrior", stats)
        self.affinity = {ElementType.EARTH: 0.2, ElementType.FIRE: 0.1}
        self.magic_resistance = {MagicSchool.LIGHT: 0.15}
        self.moves = self.get_class_moves()
    
    def get_class_moves(self) -> List[Move]:
        return [
            Move("Slash", MoveType.PHYSICAL, 15, 0, accuracy=0.95,
                 effect="Basic attack"),
            Move("Power Strike", MoveType.PHYSICAL, 25, 0, accuracy=0.90,
                 effect="High damage physical attack", cooldown=2),
            Move("Whirlwind", MoveType.PHYSICAL, 20, 10, accuracy=0.85,
                 element=ElementType.EARTH, magic_school=MagicSchool.NATURE,
                 effect="Hits all enemies", cooldown=3),
            Move("Shield Bash", MoveType.DEFENSIVE, 10, 5, accuracy=0.95,
                 effect="Reduces damage taken next turn", cooldown=2),
            Move("Earthquake", MoveType.HYBRID, 30, 20, accuracy=0.80,
                 element=ElementType.EARTH, magic_school=MagicSchool.NATURE,
                 effect="AOE attack, stuns enemies", cooldown=4),
        ]
    
    def get_special_ability(self) -> Move:
        return Move("Heroic Stand", MoveType.DEFENSIVE, 0, 25,
                    effect="Dramatically increases defense for 3 turns", cooldown=5)

class Mage(Character):
    def __init__(self, name: str):
        stats = Stat(hp=80, mana=120, strength=6, intelligence=18,
                     dexterity=14, defense=4, magic_defense=12, speed=12)
        super().__init__(name, "Mage", stats)
        self.affinity = {ElementType.FIRE: 0.3, ElementType.LIGHTNING: 0.25}
        self.magic_resistance = {MagicSchool.DARK: -0.1, MagicSchool.LIGHT: 0.15}
        self.moves = self.get_class_moves()
    
    def get_class_moves(self) -> List[Move]:
        return [
            Move("Fireball", MoveType.MAGIC, 20, 15, accuracy=0.90,
                 element=ElementType.FIRE, magic_school=MagicSchool.ELEMENTAL,
                 effect="Single target fire damage", cooldown=2),
            Move("Blizzard", MoveType.MAGIC, 25, 20, accuracy=0.85,
                 element=ElementType.ICE, magic_school=MagicSchool.ELEMENTAL,
                 effect="AOE ice damage, slows enemies", cooldown=3),
            Move("Lightning Storm", MoveType.MAGIC, 30, 25, accuracy=0.80,
                 element=ElementType.LIGHTNING, magic_school=MagicSchool.ELEMENTAL,
                 effect="Hits multiple enemies with lightning", cooldown=4),
            Move("Mana Shield", MoveType.DEFENSIVE, 0, 20,
                 effect="Absorbs damage using mana", cooldown=3),
            Move("Arcane Burst", MoveType.MAGIC, 35, 30, accuracy=0.75,
                 magic_school=MagicSchool.ARCANE,
                 effect="Powerful arcane damage", cooldown=5),
        ]
    
    def get_special_ability(self) -> Move:
        return Move("Spell Amplification", MoveType.UTILITY, 0, 25,
                    effect="Next spell deals 50% more damage", cooldown=5)

class DarkKnight(Character):
    def __init__(self, name: str):
        stats = Stat(hp=120, mana=80, strength=15, intelligence=13,
                     dexterity=13, defense=10, magic_defense=10, speed=11)
        super().__init__(name, "Dark Knight", stats)
        self.affinity = {ElementType.DARK: 0.3, ElementType.FIRE: 0.2}
        self.magic_resistance = {MagicSchool.DARK: 0.25, MagicSchool.LIGHT: -0.2}
        self.moves = self.get_class_moves()
    
    def get_class_moves(self) -> List[Move]:
        return [
            Move("Shadow Slash", MoveType.HYBRID, 18, 8, accuracy=0.95,
                 element=ElementType.DARK, magic_school=MagicSchool.DARK,
                 effect="Physical attack with dark magic"),
            Move("Dark Pulse", MoveType.MAGIC, 22, 15, accuracy=0.90,
                 element=ElementType.DARK, magic_school=MagicSchool.DARK,
                 effect="Dark magic damage", cooldown=2),
            Move("Life Drain", MoveType.MAGIC, 15, 12, accuracy=0.90,
                 element=ElementType.DARK, magic_school=MagicSchool.DARK,
                 effect="Deal damage and restore some HP", cooldown=2),
            Move("Curse", MoveType.MAGIC, 0, 15, accuracy=0.80,
                 element=ElementType.DARK, magic_school=MagicSchool.DARK,
                 effect="Weakens enemy stats", cooldown=3),
            Move("Infernal Flame", MoveType.HYBRID, 28, 20, accuracy=0.85,
                 element=ElementType.FIRE, magic_school=MagicSchool.DARK,
                 effect="Fire and dark magic combined", cooldown=4),
        ]
    
    def get_special_ability(self) -> Move:
        return Move("Dark Ascension", MoveType.HYBRID, 0, 30,
                    effect="Transform into shadow form, increase all stats", cooldown=6)

class Paladin(Character):
    def __init__(self, name: str):
        stats = Stat(hp=140, mana=60, strength=14, intelligence=12,
                     dexterity=11, defense=13, magic_defense=11, speed=9)
        super().__init__(name, "Paladin", stats)
        self.affinity = {ElementType.LIGHT: 0.3, ElementType.WATER: 0.15}
        self.magic_resistance = {MagicSchool.LIGHT: 0.3, MagicSchool.DARK: 0.2}
        self.moves = self.get_class_moves()
    
    def get_class_moves(self) -> List[Move]:
        return [
            Move("Holy Strike", MoveType.HYBRID, 18, 8, accuracy=0.95,
                 element=ElementType.LIGHT, magic_school=MagicSchool.LIGHT,
                 effect="Physical attack blessed with light"),
            Move("Divine Light", MoveType.MAGIC, 20, 15, accuracy=0.95,
                 element=ElementType.LIGHT, magic_school=MagicSchool.LIGHT,
                 effect="Light magic damage", cooldown=2),
            Move("Heal", MoveType.UTILITY, 0, 15,
                 effect="Restore HP to self or ally", cooldown=2),
            Move("Holy Shield", MoveType.DEFENSIVE, 0, 18,
                 effect="Protect self and allies", cooldown=3),
            Move("Sanctified Smite", MoveType.HYBRID, 26, 18, accuracy=0.90,
                 element=ElementType.LIGHT, magic_school=MagicSchool.LIGHT,
                 effect="Powerful light-infused attack", cooldown=4),
        ]
    
    def get_special_ability(self) -> Move:
        return Move("Divine Blessing", MoveType.UTILITY, 0, 25,
                    effect="Bless all allies with protection and healing", cooldown=6)

class Ranger(Character):
    def __init__(self, name: str):
        stats = Stat(hp=100, mana=50, strength=13, intelligence=10,
                     dexterity=17, defense=7, magic_defense=7, speed=14)
        super().__init__(name, "Ranger", stats)
        self.affinity = {ElementType.AIR: 0.25, ElementType.EARTH: 0.15}
        self.magic_resistance = {MagicSchool.NATURE: 0.2}
        self.moves = self.get_class_moves()
    
    def get_class_moves(self) -> List[Move]:
        return [
            Move("Arrow Shot", MoveType.PHYSICAL, 14, 0, accuracy=0.98,
                 effect="Accurate ranged attack"),
            Move("Multi-Shot", MoveType.PHYSICAL, 18, 8, accuracy=0.90,
                 effect="Hits multiple enemies", cooldown=2),
            Move("Wind Arrow", MoveType.HYBRID, 16, 10, accuracy=0.92,
                 element=ElementType.AIR, magic_school=MagicSchool.NATURE,
                 effect="Wind-infused arrow attack", cooldown=2),
            Move("Root Strike", MoveType.HYBRID, 20, 12, accuracy=0.85,
                 element=ElementType.EARTH, magic_school=MagicSchool.NATURE,
                 effect="Traps enemy with roots", cooldown=3),
            Move("Volley", MoveType.PHYSICAL, 24, 15, accuracy=0.80,
                 effect="Massive ranged attack", cooldown=4),
        ]
    
    def get_special_ability(self) -> Move:
        return Move("Eagle Eye", MoveType.UTILITY, 0, 20,
                    effect="Next attack has 100% accuracy and increased damage", cooldown=5)

class Enemy(Character):
    def __init__(self, name: str, char_class: str, level: int):
        level_multiplier = 1 + (level - 1) * 0.15
        stats = Stat(
            hp=int(100 * level_multiplier),
            mana=int(50 * level_multiplier),
            strength=int(10 * level_multiplier),
            intelligence=int(10 * level_multiplier),
            dexterity=int(10 * level_multiplier),
            defense=int(5 * level_multiplier),
            magic_defense=int(5 * level_multiplier),
            speed=int(10 * level_multiplier)
        )
        super().__init__(name, char_class, stats)
        self.level = level
    
    def get_class_moves(self) -> List[Move]:
        return []
    
    def get_special_ability(self) -> Move:
        return Move("Enemy Attack", MoveType.PHYSICAL, 10, 0)

class Battle:
    def __init__(self, player: Character, enemies: List[Character]):
        self.player = player
        self.enemies = enemies
        self.turn_count = 0
        self.battle_log = []
    
    def log(self, message: str):
        self.battle_log.append(message)
        print(message)
    
    def get_valid_targets(self, caster: Character) -> List[Character]:
        """Get valid targets for an attack"""
        if caster in self.enemies:
            return [t for t in [self.player] if t.is_alive()]
        else:
            return [t for t in self.enemies if t.is_alive()]
    
    def calculate_damage(self, attacker: Character, move: Move, 
                        defender: Character) -> int:
        """Calculate damage based on move and character stats"""
        if move.move_type == MoveType.PHYSICAL:
            base_damage = move.base_damage + (attacker.stats.strength // 3)
            damage = defender.take_damage(base_damage, move.element)
        elif move.move_type == MoveType.MAGIC:
            base_damage = move.base_damage + (attacker.stats.intelligence // 2)
            damage = defender.take_magic_damage(base_damage, move.magic_school)
        elif move.move_type == MoveType.HYBRID:
            base_damage = move.base_damage + ((attacker.stats.strength + 
                          attacker.stats.intelligence) // 4)
            damage = defender.take_magic_damage(int(base_damage * 0.6), move.magic_school)
            damage += defender.take_damage(int(base_damage * 0.4), move.element)
        else:
            damage = 0
        
        return damage
    
    def execute_move(self, attacker: Character, move: Move, 
                    target: Character) -> bool:
        """Execute a move in battle"""
        if not attacker.use_move(move):
            if attacker.current_mana < move.mana_cost:
                self.log(f"{attacker.name} doesn't have enough mana!")
            else:
                self.log(f"{move.name} is on cooldown!")
            return False
        
        # Check accuracy
        if random.random() > move.accuracy:
            self.log(f"{attacker.name}'s {move.name} missed!")
            return False
        
        if move.move_type == MoveType.DEFENSIVE:
            self.log(f"{attacker.name} uses {move.name}! {move.effect}")
            # Add defensive buff
            effect = StatusEffect(f"{move.name} Active", 2, "buff",
                                {"defense": 5, "magic_defense": 3})
            attacker.add_status_effect(effect)
        elif move.move_type == MoveType.UTILITY:
            self.log(f"{attacker.name} uses {move.name}! {move.effect}")
        else:
            damage = self.calculate_damage(attacker, move, target)
            self.log(f"{attacker.name} uses {move.name} on {target.name}!")
            self.log(f"Damage dealt: {damage} HP")
            
            # Apply special effects
            if move.effect and "stun" in move.effect.lower():
                target.add_status_effect(
                    StatusEffect("Stunned", 1, "debuff", 
                               {"speed": -5, "dexterity": -3}))
            elif move.effect and "slow" in move.effect.lower():
                target.add_status_effect(
                    StatusEffect("Slowed", 2, "debuff", {"speed": -3}))
            elif move.effect and "drain" in move.effect.lower():
                heal_amount = int(damage * 0.5)
                attacker.heal(heal_amount)
                self.log(f"{attacker.name} heals for {heal_amount} HP")
        
        return True
    
    def player_turn(self):
        """Handle player's turn"""
        self.log("\n" + "="*60)
        self.log("YOUR TURN")
        self.log(self.player.get_status_display())
        
        self.log("\nEnemy Status:")
        for enemy in self.enemies:
            if enemy.is_alive():
                self.log(f"  {enemy.name}: {enemy.current_hp}/{enemy.stats.hp} HP")
        
        self.log("\nAvailable Moves:")
        for i, move in enumerate(self.player.moves, 1):
            cooldown_info = ""
            if move.name in self.player.move_cooldowns and \
               self.player.move_cooldowns[move.name] > 0:
                cooldown_info = f" [COOLDOWN: {self.player.move_cooldowns[move.name]}]"
            self.log(f"  {i}. {move}{cooldown_info}")
        
        self.log(f"  Special: {self.player.get_special_ability().name}")
        
        # Get player input
        while True:
            try:
                choice = input("\nChoose move (1-{}) or 'special' or 'quit': ".format(
                    len(self.player.moves)))
                
                if choice.lower() == 'quit':
                    return False
                elif choice.lower() == 'special':
                    move = self.player.get_special_ability()
                    break
                else:
                    move_index = int(choice) - 1
                    if 0 <= move_index < len(self.player.moves):
                        move = self.player.moves[move_index]
                        break
                
                self.log("Invalid choice. Try again.")
            except ValueError:
                self.log("Invalid input. Try again.")
        
        # Choose target
        living_enemies = [e for e in self.enemies if e.is_alive()]
        if len(living_enemies) == 1:
            target = living_enemies[0]
        else:
            self.log("\nChoose target:")
            for i, enemy in enumerate(living_enemies, 1):
                self.log(f"  {i}. {enemy.name}")
            
            while True:
                try:
                    target_choice = int(input("Choose target: ")) - 1
                    if 0 <= target_choice < len(living_enemies):
                        target = living_enemies[target_choice]
                        break
                    self.log("Invalid choice. Try again.")
                except ValueError:
                    self.log("Invalid input. Try again.")
        
        self.execute_move(self.player, move, target)
        self.player.update_cooldowns()
        return True
    
    def enemy_turn(self):
        """Handle all enemies' turns"""
        self.log("\n" + "="*60)
        self.log("ENEMY TURN")
        
        for enemy in self.enemies:
            if not enemy.is_alive():
                continue
            
            # AI: Choose a random valid move and target player
            move = random.choice(enemy.moves) if enemy.moves else \
                   Move("Attack", MoveType.PHYSICAL, 10, 0)
            
            if self.execute_move(enemy, move, self.player):
                pass
            else:
                # Use basic attack if move fails
                basic_move = Move("Attack", MoveType.PHYSICAL, 8, 0)
                self.execute_move(enemy, basic_move, self.player)
            
            enemy.update_cooldowns()
    
    def is_over(self) -> bool:
        """Check if battle is over"""
        if not self.player.is_alive():
            return True
        if all(not enemy.is_alive() for enemy in self.enemies):
            return True
        return False
    
    def get_result(self) -> str:
        """Get battle result"""
        if not self.player.is_alive():
            return "DEFEAT"
        elif all(not enemy.is_alive() for enemy in self.enemies):
            return "VICTORY"
        return "UNDECIDED"
    
    def run_battle(self) -> str:
        """Run the battle"""
        self.log("="*60)
        self.log("BATTLE START!")
        self.log("="*60)
        
        while not self.is_over():
            self.turn_count += 1
            self.log(f"\n--- TURN {self.turn_count} ---")
            
            if not self.player_turn():
                return "QUIT"
            
            if self.is_over():
                break
            
            self.enemy_turn()
            
            # Update effects
            self.player.update_status_effects()
            for enemy in self.enemies:
                enemy.update_status_effects()
        
        self.log("\n" + "="*60)
        result = self.get_result()
        if result == "VICTORY":
            self.log("VICTORY! You defeated all enemies!")
            self.player.level += 1
            self.player.experience += 100
        elif result == "DEFEAT":
            self.log("DEFEAT! You have been defeated...")
        
        self.log(self.player.get_status_display())
        self.log("="*60)
        
        return result

class Game:
    def __init__(self):
        self.player = None
        self.current_location = "Village"
        self.visited_locations = set()
        self.inventory = []
    
    def show_title(self):
        print("\n" + "="*60)
        print("  MYSTICAL ADVENTURES: REALM OF MAGIC & MYSTERY")
        print("="*60)
        print("\nWelcome, brave adventurer!")
        print("A dark shadow falls over the realm...")
        print("Ancient magics stir, and evil awakens.")
        print("Only a true hero can save us all!")
        print("\n" + "="*60)
    
    def choose_character(self) -> Character:
        """Let player choose their character"""
        print("\nChoose your character class:")
        classes = [
            ("Warrior", Warrior),
            ("Mage", Mage),
            ("Dark Knight", DarkKnight),
            ("Paladin", Paladin),
            ("Ranger", Ranger),
        ]
        
        for i, (name, _) in enumerate(classes, 1):
            print(f"  {i}. {name}")
        
        while True:
            try:
                choice = int(input("\nEnter choice (1-5): ")) - 1
                if 0 <= choice < len(classes):
                    _, char_class = classes[choice]
                    name = input("Enter your character name: ").strip()
                    if name:
                        return char_class(name)
                print("Invalid choice. Try again.")
            except ValueError:
                print("Invalid input. Try again.")
    
    def explore(self):
        """Explore and encounter enemies"""
        locations = {
            "Dark Forest": [
                Enemy("Shadow Wraith", "Dark Spirit", 1),
                Enemy("Forest Guardian", "Beast", 1),
            ],
            "Volcanic Crater": [
                Enemy("Lava Elemental", "Elemental", 2),
                Enemy("Fire Drake", "Dragon", 2),
            ],
            "Frozen Tundra": [
                Enemy("Frost Giant", "Giant", 2),
                Enemy("Blizzard Wisp", "Elemental", 2),
            ],
            "Ancient Temple": [
                Enemy("Cursed Priest", "Dark Mage", 3),
                Enemy("Temple Guardian", "Warrior", 3),
            ],
            "Abyss Gate": [
                Enemy("Demon Lord", "Dark Entity", 4),
                Enemy("Chaos Elemental", "Elemental", 4),
            ],
        }
        
        print("\nWhere would you like to explore?")
        available = [loc for loc in locations.keys() if loc not in self.visited_locations]
        
        for i, location in enumerate(available, 1):
            print(f"  {i}. {location}")
        print(f"  {len(available) + 1}. Return to Village")
        
        while True:
            try:
                choice = int(input("\nChoose location: ")) - 1
                if choice == len(available):
                    self.current_location = "Village"
                    return
                elif 0 <= choice < len(available):
                    location = available[choice]
                    print(f"\nYou venture into {location}...")
                    self.visited_locations.add(location)
                    self.start_battle(locations[location])
                    return
                print("Invalid choice.")
            except ValueError:
                print("Invalid input.")
    
    def start_battle(self, enemies: List[Character]):
        """Start a battle"""
        battle = Battle(self.player, enemies)
        result = battle.run_battle()
        
        if result == "VICTORY":
            print("\nYou gained experience and grew stronger!")
            self.player.stats.hp = min(self.player.current_hp + 20, 
                                       self.player.stats.hp)
            self.player.current_hp = self.player.stats.hp
            self.player.stats.mana = min(self.player.current_mana + 15,
                                         self.player.stats.mana)
            self.player.current_mana = self.player.stats.mana
        elif result == "DEFEAT":
            print("\nYour adventure has ended...")
            exit(0)
    
    def show_menu(self):
        """Show main menu"""
        print("\n" + "="*60)
        print("MAIN MENU")
        print("="*60)
        print(f"Current Location: {self.current_location}")
        print(f"Level: {self.player.level}")
        print(f"Class: {self.player.char_class}")
        print(f"HP: {self.player.current_hp}/{self.player.stats.hp}")
        print(f"Mana: {self.player.current_mana}/{self.player.stats.mana}")
        print("\n1. Explore")
        print("2. View Character Stats")
        print("3. View Character Moves")
        print("4. View Inventory")
        print("5. Rest (Restore HP/Mana)")
        print("6. Quit Game")
    
    def show_stats(self):
        """Display detailed character stats"""
        print("\n" + "="*60)
        print(f"{self.player.name} - {self.player.char_class}")
        print("="*60)
        print(f"Level: {self.player.level}")
        print(f"Experience: {self.player.experience}")
        print(f"\nBase Stats:")
        print(f"  HP: {self.player.stats.hp}")
        print(f"  Mana: {self.player.stats.mana}")
        print(f"  Strength: {self.player.stats.strength}")
        print(f"  Intelligence: {self.player.stats.intelligence}")
        print(f"  Dexterity: {self.player.stats.dexterity}")
        print(f"  Defense: {self.player.stats.defense}")
        print(f"  Magic Defense: {self.player.stats.magic_defense}")
        print(f"  Speed: {self.player.stats.speed}")
        print(f"\nTotal Stat Points: {self.player.stats.get_total_stats()}")
        
        if self.player.affinity:
            print(f"\nElement Affinities:")
            for element, affinity in self.player.affinity.items():
                print(f"  {element.value}: {affinity*100:.0f}%")
        
        if self.player.magic_resistance:
            print(f"\nMagic Resistances:")
            for school, resistance in self.player.magic_resistance.items():
                print(f"  {school.value}: {resistance*100:.0f}%")
    
    def show_moves(self):
        """Display all available moves"""
        print("\n" + "="*60)
        print(f"{self.player.name}'s Moves")
        print("="*60)
        
        for move in self.player.moves:
            print(f"\n{move.name}")
            print(f"  Type: {move.move_type.value}")
            print(f"  Base Damage: {move.base_damage}")
            print(f"  Mana Cost: {move.mana_cost}")
            print(f"  Accuracy: {move.accuracy*100:.0f}%")
            if move.element:
                print(f"  Element: {move.element.value}")
            if move.magic_school:
                print(f"  Magic School: {move.magic_school.value}")
            if move.effect:
                print(f"  Effect: {move.effect}")
            if move.cooldown:
                print(f"  Cooldown: {move.cooldown} turns")
        
        print(f"\nSpecial Ability: {self.player.get_special_ability().name}")
    
    def rest(self):
        """Rest to restore HP and mana"""
        print("\nYou find a safe place to rest...")
        self.player.current_hp = self.player.stats.hp
        self.player.current_mana = self.player.stats.mana
        print(f"HP and Mana fully restored!")
    
    def run(self):
        """Main game loop"""
        self.show_title()
        self.player = self.choose_character()
        
        print(f"\nWelcome, {self.player.name} the {self.player.char_class}!")
        print("Your adventure begins...")
        
        while True:
            self.show_menu()
            
            while True:
                try:
                    choice = input("\nChoose action (1-6): ").strip()
                    if choice in ['1', '2', '3', '4', '5', '6']:
                        break
                    print("Invalid choice.")
                except KeyboardInterrupt:
                    print("\nGoodbye!")
                    exit(0)
            
            if choice == '1':
                self.explore()
            elif choice == '2':
                self.show_stats()
            elif choice == '3':
                self.show_moves()
            elif choice == '4':
                print("\nInventory:", self.inventory if self.inventory else "Empty")
            elif choice == '5':
                self.rest()
            elif choice == '6':
                print("\nThanks for playing! Goodbye, brave adventurer!")
                exit(0)

if __name__ == "__main__":
    # If a graphical environment with Pygame is available, prefer launching the GUI.
    try:
        import importlib
        # Try to import the GUI module which depends on pygame
        gui_mod = importlib.import_module('adventure_game_gui')
        if hasattr(gui_mod, 'launch_gui'):
            try:
                gui_mod.launch_gui()
            except Exception:
                # If GUI run fails, fall back to text mode
                game = Game()
                game.run()
        else:
            # No launch entrypoint found; run CLI
            game = Game()
            game.run()
    except Exception:
        # Pygame or GUI not available — run text-based game
        game = Game()
        game.run()
