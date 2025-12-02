import pygame
import random
import time
import json
import os
from enum import Enum
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field

# Note: Pygame will be initialized when the GUI `Game` is constructed.

# Screen dimensions
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 900
FPS = 60

# Colors
COLOR_BG = (20, 20, 30)
COLOR_PANEL = (40, 40, 60)
COLOR_TEXT = (200, 200, 220)
COLOR_ACCENT = (100, 150, 255)
COLOR_HEALTH = (255, 50, 50)
COLOR_MANA = (100, 150, 255)
COLOR_ENEMY = (200, 50, 50)
COLOR_PLAYER = (50, 200, 100)
COLOR_BUTTON = (80, 100, 150)
COLOR_BUTTON_HOVER = (100, 130, 200)
COLOR_BUTTON_ACTIVE = (120, 160, 255)
class ElementType(Enum):
    FIRE = "Fire"
    WATER = "Water"
    EARTH = "Earth"
    AIR = "Air"
    LIGHTNING = "Lightning"
    ICE = "Ice"
    DARK = "Dark"
    LIGHT = "Light"
    PSYCHIC = "Psychic"
    POISON = "Poison"
    METAL = "Metal"
    SPIRIT = "Spirit"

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

class GameState(Enum):
    MENU = "menu"
    CLASS_SELECT = "class_select"
    LOCATION_SELECT = "location_select"
    BATTLE = "battle"
    LEVEL_UP = "level_up"
    GAME_OVER = "game_over"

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
    effect: str = ""
    cooldown: int = 0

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
        return sum([
            self.hp,
            self.mana,
            self.strength,
            self.intelligence,
            self.dexterity,
            self.defense,
            self.magic_defense,
            self.speed,
        ])

@dataclass
class StatusEffect:
    name: str
    duration: int
    effect_type: str
    stat_changes: Dict[str, int] = field(default_factory=dict)
    
    def apply(self, character):
        for stat, change in self.stat_changes.items():
            if hasattr(character.stats, stat):
                setattr(character.stats, stat, getattr(character.stats, stat) + change)


@dataclass
class Weapon:
    name: str
    weapon_type: str  # e.g. 'Sword', 'Scythe', 'Sickle'
    damage_bonus: int = 0
    speed_bonus: int = 0
    element: Optional[ElementType] = None

    def as_dict(self):
        return {
            'name': self.name,
            'weapon_type': self.weapon_type,
            'damage_bonus': self.damage_bonus,
            'speed_bonus': self.speed_bonus,
            'element': self.element.name if self.element else None,
        }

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
        self.affinity = {}
        self.magic_resistance = {}
        self.move_cooldowns: Dict[str, int] = {}
        self.weapon: Optional[Weapon] = None
        
    @abstractmethod
    def get_class_moves(self) -> List[Move]:
        pass
    
    @abstractmethod
    def get_special_ability(self) -> Move:
        pass
    
    def take_damage(self, damage: int, element: Optional[ElementType] = None) -> int:
        damage_reduction = self.stats.defense * 0.1
        final_damage = max(1, int(damage * (1 - damage_reduction / 100)))
        
        if element and element in self.affinity:
            final_damage = int(final_damage * (1 + self.affinity[element]))
        
        self.current_hp -= final_damage
        return final_damage
    
    def take_magic_damage(self, damage: int, school: Optional[MagicSchool] = None) -> int:
        damage_reduction = self.stats.magic_defense * 0.15
        final_damage = max(1, int(damage * (1 - damage_reduction / 100)))
        
        if school and school in self.magic_resistance:
            final_damage = int(final_damage * (1 + self.magic_resistance[school]))
        
        self.current_hp -= final_damage
        return final_damage
    
    def heal(self, amount: int) -> int:
        actual_heal = min(amount, self.stats.hp - self.current_hp)
        self.current_hp += actual_heal
        return actual_heal
    
    def restore_mana(self, amount: int) -> int:
        actual_restore = min(amount, self.stats.mana - self.current_mana)
        self.current_mana += actual_restore
        return actual_restore
    
    def use_move(self, move: Move) -> bool:
        if self.current_mana < move.mana_cost:
            return False
        if move.name in self.move_cooldowns and self.move_cooldowns[move.name] > 0:
            return False
        
        self.current_mana -= move.mana_cost
        if move.cooldown > 0:
            self.move_cooldowns[move.name] = move.cooldown
        return True
    
    def update_cooldowns(self):
        for move in self.move_cooldowns:
            if self.move_cooldowns[move] > 0:
                self.move_cooldowns[move] -= 1
    
    def add_status_effect(self, effect: StatusEffect):
        self.status_effects.append(effect)
        effect.apply(self)
    
    def update_status_effects(self):
        self.status_effects = [e for e in self.status_effects if e.duration > 0]
        for effect in self.status_effects:
            effect.duration -= 1
    
    def is_alive(self) -> bool:
        return self.current_hp > 0

    def equip_weapon(self, weapon):
        """Equip a Weapon instance or a dict describing a weapon."""
        if isinstance(weapon, dict):
            elem = weapon.get('element')
            elem_type = ElementType[elem] if elem else None
            self.weapon = Weapon(weapon.get('name'), weapon.get('weapon_type'),
                                 weapon.get('damage_bonus', 0), weapon.get('speed_bonus', 0), elem_type)
        elif isinstance(weapon, Weapon):
            self.weapon = weapon

    def unequip_weapon(self):
        self.weapon = None

    def get_weapon_bonus(self) -> int:
        return self.weapon.damage_bonus if self.weapon else 0

    def can_use_move(self, move: Move) -> bool:
        """Check if move can be used based on weapon requirements."""
        # Scythe moves require scythe or sickle equipped
        if "scythe" in move.name.lower() or "reaper" in move.name.lower():
            if not self.weapon or self.weapon.weapon_type not in ['Scythe', 'Sickle']:
                return False
        # Sickle moves require sickle equipped
        if "sickle" in move.name.lower():
            if not self.weapon or self.weapon.weapon_type != 'Sickle':
                return False
        # Sword moves work best with sword (or any weapon)
        if "sword" in move.name.lower():
            if not self.weapon or self.weapon.weapon_type not in ['Sword', 'Scythe', 'Sickle']:
                return False
        return True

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
              Move("Slash", MoveType.PHYSICAL, 15, 0, accuracy=0.95, effect="Basic attack"),
              Move("Sword Strike", MoveType.PHYSICAL, 20, 0, accuracy=0.92, effect="Strike with sword", cooldown=1),
              Move("Power Strike", MoveType.PHYSICAL, 25, 0, accuracy=0.90, effect="High damage", cooldown=2),
              Move("Whirlwind", MoveType.PHYSICAL, 20, 10, accuracy=0.85, element=ElementType.EARTH, 
                  magic_school=MagicSchool.NATURE, effect="Hits all", cooldown=3),
              Move("Reaper's Scythe", MoveType.HYBRID, 28, 18, accuracy=0.82, element=ElementType.DARK,
                  magic_school=MagicSchool.DARK, effect="Heavy reap, chance to bleed", cooldown=4),
              Move("Shield Bash", MoveType.DEFENSIVE, 10, 5, accuracy=0.95, effect="Reduce damage", cooldown=2),
              Move("Earthquake", MoveType.HYBRID, 30, 20, accuracy=0.80, element=ElementType.EARTH, 
                  magic_school=MagicSchool.NATURE, effect="AOE, stuns", cooldown=4),
           ]
    
    def get_special_ability(self) -> Move:
        return Move("Heroic Stand", MoveType.DEFENSIVE, 0, 25, effect="Boost defense", cooldown=5)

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
            Move("Fireball", MoveType.MAGIC, 20, 15, accuracy=0.90, element=ElementType.FIRE, 
                 magic_school=MagicSchool.ELEMENTAL, effect="Fire damage", cooldown=2),
            Move("Blizzard", MoveType.MAGIC, 25, 20, accuracy=0.85, element=ElementType.ICE, 
                 magic_school=MagicSchool.ELEMENTAL, effect="Ice AOE, slows", cooldown=3),
            Move("Lightning Storm", MoveType.MAGIC, 30, 25, accuracy=0.80, element=ElementType.LIGHTNING, 
                 magic_school=MagicSchool.ELEMENTAL, effect="Multi-hit", cooldown=4),
            Move("Mana Shield", MoveType.DEFENSIVE, 0, 20, effect="Shield", cooldown=3),
            Move("Arcane Burst", MoveType.MAGIC, 35, 30, accuracy=0.75, magic_school=MagicSchool.ARCANE, 
                 effect="Powerful arcane", cooldown=5),
        ]
    
    def get_special_ability(self) -> Move:
        return Move("Spell Amplification", MoveType.UTILITY, 0, 25, effect="50% damage boost", cooldown=5)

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
            Move("Shadow Slash", MoveType.HYBRID, 18, 8, accuracy=0.95, element=ElementType.DARK, 
                 magic_school=MagicSchool.DARK, effect="Dark attack"),
            Move("Dark Pulse", MoveType.MAGIC, 22, 15, accuracy=0.90, element=ElementType.DARK, 
                 magic_school=MagicSchool.DARK, effect="Dark magic", cooldown=2),
            Move("Life Drain", MoveType.MAGIC, 15, 12, accuracy=0.90, element=ElementType.DARK, 
                 magic_school=MagicSchool.DARK, effect="Drain HP", cooldown=2),
            Move("Curse", MoveType.MAGIC, 0, 15, accuracy=0.80, element=ElementType.DARK, 
                 magic_school=MagicSchool.DARK, effect="Weaken", cooldown=3),
            Move("Infernal Flame", MoveType.HYBRID, 28, 20, accuracy=0.85, element=ElementType.FIRE, 
                 magic_school=MagicSchool.DARK, effect="Fire dark", cooldown=4),
        ]
    
    def get_special_ability(self) -> Move:
        return Move("Dark Ascension", MoveType.HYBRID, 0, 30, effect="Transform", cooldown=6)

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
            Move("Holy Strike", MoveType.HYBRID, 18, 8, accuracy=0.95, element=ElementType.LIGHT, 
                 magic_school=MagicSchool.LIGHT, effect="Holy attack"),
            Move("Divine Light", MoveType.MAGIC, 20, 15, accuracy=0.95, element=ElementType.LIGHT, 
                 magic_school=MagicSchool.LIGHT, effect="Light magic", cooldown=2),
            Move("Heal", MoveType.UTILITY, 0, 15, effect="Restore HP", cooldown=2),
            Move("Holy Shield", MoveType.DEFENSIVE, 0, 18, effect="Protect", cooldown=3),
            Move("Sanctified Smite", MoveType.HYBRID, 26, 18, accuracy=0.90, element=ElementType.LIGHT, 
                 magic_school=MagicSchool.LIGHT, effect="Light attack", cooldown=4),
        ]
    
    def get_special_ability(self) -> Move:
        return Move("Divine Blessing", MoveType.UTILITY, 0, 25, effect="Blessing", cooldown=6)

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
            Move("Arrow Shot", MoveType.PHYSICAL, 14, 0, accuracy=0.98, effect="Ranged"),
            Move("Multi-Shot", MoveType.PHYSICAL, 18, 8, accuracy=0.90, effect="Multi-hit", cooldown=2),
              Move("Sickle Spin", MoveType.PHYSICAL, 16, 4, accuracy=0.93, effect="Close-range spin", cooldown=1),
            Move("Wind Arrow", MoveType.HYBRID, 16, 10, accuracy=0.92, element=ElementType.AIR, 
                 magic_school=MagicSchool.NATURE, effect="Wind attack", cooldown=2),
            Move("Root Strike", MoveType.HYBRID, 20, 12, accuracy=0.85, element=ElementType.EARTH, 
                 magic_school=MagicSchool.NATURE, effect="Root trap", cooldown=3),
              Move("Scythe Sweep", MoveType.HYBRID, 24, 15, accuracy=0.80, element=ElementType.EARTH,
                  magic_school=MagicSchool.DARK, effect="Wide sweep with scythe", cooldown=4),
        ]
    
    def get_special_ability(self) -> Move:
        return Move("Eagle Eye", MoveType.UTILITY, 0, 20, effect="Accuracy boost", cooldown=5)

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

class Dragon(Enemy):
    def __init__(self, name: str, level: int):
        super().__init__(name, "Dragon", level)
        self.stats.hp = int(self.stats.hp * 2.5)
        self.stats.strength = int(self.stats.strength * 1.8)
        self.stats.intelligence = int(self.stats.intelligence * 1.5)
        self.stats.defense = int(self.stats.defense * 1.6)
        self.stats.magic_defense = int(self.stats.magic_defense * 1.4)
        self.current_hp = self.stats.hp
        self.affinity = {ElementType.FIRE: 0.4, ElementType.LIGHTNING: 0.3}
        self.magic_resistance = {MagicSchool.DARK: 0.2}
    
    def get_class_moves(self) -> List[Move]:
        return [
            Move("Flame Breath", MoveType.MAGIC, 35, 20, accuracy=0.90, element=ElementType.FIRE,
                 magic_school=MagicSchool.ELEMENTAL, effect="AOE fire damage", cooldown=2),
            Move("Claw Swipe", MoveType.PHYSICAL, 28, 0, accuracy=0.95, effect="Powerful attack"),
            Move("Dragon Roar", MoveType.HYBRID, 40, 25, accuracy=0.85, element=ElementType.LIGHTNING,
                 magic_school=MagicSchool.ELEMENTAL, effect="Stuns enemies", cooldown=3),
        ]
    
    def get_special_ability(self) -> Move:
        return Move("Apocalypse Inferno", MoveType.MAGIC, 60, 40, accuracy=0.75, element=ElementType.FIRE,
                   magic_school=MagicSchool.ELEMENTAL, effect="Devastating AOE", cooldown=5)

class Phoenix(Enemy):
    def __init__(self, name: str, level: int):
        super().__init__(name, "Phoenix", level)
        self.stats.hp = int(self.stats.hp * 2.2)
        self.stats.intelligence = int(self.stats.intelligence * 2.0)
        self.stats.magic_defense = int(self.stats.magic_defense * 1.8)
        self.stats.defense = int(self.stats.defense * 1.2)
        self.current_hp = self.stats.hp
        self.affinity = {ElementType.FIRE: 0.5}
        self.magic_resistance = {MagicSchool.LIGHT: 0.3, MagicSchool.ELEMENTAL: 0.25}
    
    def get_class_moves(self) -> List[Move]:
        return [
            Move("Phoenix Fire", MoveType.MAGIC, 30, 18, accuracy=0.95, element=ElementType.FIRE,
                 magic_school=MagicSchool.ELEMENTAL, effect="Fire blast", cooldown=2),
            Move("Rising Flames", MoveType.HYBRID, 25, 15, accuracy=0.90, element=ElementType.FIRE,
                 magic_school=MagicSchool.ELEMENTAL, effect="Heal self 50% damage dealt"),
            Move("Immolation", MoveType.MAGIC, 45, 30, accuracy=0.80, element=ElementType.FIRE,
                 magic_school=MagicSchool.ELEMENTAL, effect="AOE burn", cooldown=4),
        ]

class God(Enemy):
    def __init__(self, name: str, level: int):
        super().__init__(name, "God", level)
        self.stats.hp = int(self.stats.hp * 3.5)
        self.stats.strength = int(self.stats.strength * 2.2)
        self.stats.intelligence = int(self.stats.intelligence * 2.5)
        self.stats.defense = int(self.stats.defense * 2.0)
        self.stats.magic_defense = int(self.stats.magic_defense * 2.3)
        self.current_hp = self.stats.hp
        self.affinity = {ElementType.LIGHTNING: 0.5, ElementType.LIGHT: 0.4}
        self.magic_resistance = {MagicSchool.LIGHT: 0.4, MagicSchool.ARCANE: 0.3}
    
    def get_class_moves(self) -> List[Move]:
        return [
            Move("Divine Wrath", MoveType.HYBRID, 50, 35, accuracy=0.90, element=ElementType.LIGHTNING,
                 magic_school=MagicSchool.LIGHT, effect="AOE lightning", cooldown=2),
            Move("Godly Judgment", MoveType.MAGIC, 45, 30, accuracy=0.95, element=ElementType.LIGHT,
                 magic_school=MagicSchool.LIGHT, effect="Powerful light", cooldown=2),
            Move("Celestial Smash", MoveType.HYBRID, 60, 40, accuracy=0.85, element=ElementType.LIGHTNING,
                 magic_school=MagicSchool.LIGHT, effect="Massive impact", cooldown=3),
        ]
    
    def get_special_ability(self) -> Move:
        return Move("Omnipotent Strike", MoveType.HYBRID, 80, 50, accuracy=0.80,
                   effect="Ultimate godly power", cooldown=6)

class Leviathan(Enemy):
    def __init__(self, name: str, level: int):
        super().__init__(name, "Leviathan", level)
        self.stats.hp = int(self.stats.hp * 3.0)
        self.stats.strength = int(self.stats.strength * 2.0)
        self.stats.intelligence = int(self.stats.intelligence * 1.8)
        self.stats.defense = int(self.stats.defense * 2.2)
        self.stats.speed = int(self.stats.speed * 1.2)
        self.current_hp = self.stats.hp
        self.affinity = {ElementType.WATER: 0.5, ElementType.LIGHTNING: -0.2}
        self.magic_resistance = {MagicSchool.ELEMENTAL: 0.3}
    
    def get_class_moves(self) -> List[Move]:
        return [
            Move("Tidal Wave", MoveType.MAGIC, 40, 25, accuracy=0.90, element=ElementType.WATER,
                 magic_school=MagicSchool.ELEMENTAL, effect="AOE water damage", cooldown=2),
            Move("Abyssal Crush", MoveType.PHYSICAL, 35, 0, accuracy=0.85, effect="Devastating crush"),
            Move("Tsunami", MoveType.HYBRID, 55, 35, accuracy=0.80, element=ElementType.WATER,
                 magic_school=MagicSchool.ELEMENTAL, effect="Massive tidal wave", cooldown=4),
        ]

class Demon(Enemy):
    def __init__(self, name: str, level: int):
        super().__init__(name, "Demon", level)
        self.stats.hp = int(self.stats.hp * 2.3)
        self.stats.strength = int(self.stats.strength * 2.1)
        self.stats.intelligence = int(self.stats.intelligence * 1.9)
        self.current_hp = self.stats.hp
        self.affinity = {ElementType.DARK: 0.5, ElementType.FIRE: 0.3}
        self.magic_resistance = {MagicSchool.DARK: 0.4, MagicSchool.LIGHT: -0.3}
    
    def get_class_moves(self) -> List[Move]:
        return [
            Move("Hellfire", MoveType.MAGIC, 32, 20, accuracy=0.90, element=ElementType.DARK,
                 magic_school=MagicSchool.DARK, effect="Dark fire", cooldown=2),
            Move("Infernal Bite", MoveType.PHYSICAL, 30, 0, accuracy=0.92, effect="Vicious bite"),
            Move("Demonic Corruption", MoveType.MAGIC, 28, 18, accuracy=0.85, element=ElementType.DARK,
                 magic_school=MagicSchool.DARK, effect="Weaken enemy", cooldown=3),
        ]

class Titan(Enemy):
    def __init__(self, name: str, level: int):
        super().__init__(name, "Titan", level)
        self.stats.hp = int(self.stats.hp * 2.8)
        self.stats.strength = int(self.stats.strength * 2.3)
        self.stats.defense = int(self.stats.defense * 1.9)
        self.stats.intelligence = int(self.stats.intelligence * 1.5)
        self.current_hp = self.stats.hp
        self.affinity = {ElementType.EARTH: 0.4}
        self.magic_resistance = {MagicSchool.NATURE: 0.3}
    
    def get_class_moves(self) -> List[Move]:
        return [
            Move("Colossal Slam", MoveType.PHYSICAL, 42, 0, accuracy=0.90, effect="Massive impact", cooldown=2),
            Move("Earthquake", MoveType.HYBRID, 38, 22, accuracy=0.85, element=ElementType.EARTH,
                 magic_school=MagicSchool.NATURE, effect="Stuns and AOE", cooldown=3),
            Move("Titan's Fury", MoveType.PHYSICAL, 50, 0, accuracy=0.80, effect="Overwhelming power", cooldown=3),
        ]

class ShadowEmperor(Enemy):
    def __init__(self, name: str, level: int):
        super().__init__(name, "Shadow Emperor", level)
        self.stats.hp = int(self.stats.hp * 4.0)
        self.stats.strength = int(self.stats.strength * 2.5)
        self.stats.intelligence = int(self.stats.intelligence * 2.8)
        self.stats.defense = int(self.stats.defense * 2.2)
        self.stats.magic_defense = int(self.stats.magic_defense * 2.5)
        self.current_hp = self.stats.hp
        self.affinity = {ElementType.DARK: 0.6, ElementType.PSYCHIC: 0.3}
        self.magic_resistance = {MagicSchool.DARK: 0.5, MagicSchool.ARCANE: 0.3}

    def get_class_moves(self) -> List[Move]:
        return [
            Move("Void Eruption", MoveType.MAGIC, 70, 40, accuracy=0.8, element=ElementType.DARK,
                 magic_school=MagicSchool.DARK, effect="Huge dark AOE, chance to stun", cooldown=3),
            Move("Spectral Strike", MoveType.HYBRID, 55, 20, accuracy=0.9, element=ElementType.PSYCHIC,
                 magic_school=MagicSchool.ARCANE, effect="Deals psychic damage and confuses", cooldown=2),
            Move("Shadowbind", MoveType.UTILITY, 0, 25, accuracy=0.95, effect="Binds and weakens target", cooldown=4),
        ]

    def get_special_ability(self) -> Move:
        return Move("Emperor's Dread", MoveType.MAGIC, 0, 60, accuracy=0.7, effect="Mass fear, reduces enemy stats", cooldown=8)

class DragonKing(Enemy):
    def __init__(self, name: str, level: int):
        super().__init__(name, "Dragon King", level)
        self.stats.hp = int(self.stats.hp * 5.0)
        self.stats.strength = int(self.stats.strength * 3.0)
        self.stats.intelligence = int(self.stats.intelligence * 2.5)
        self.stats.defense = int(self.stats.defense * 2.8)
        self.current_hp = self.stats.hp
        self.affinity = {ElementType.FIRE: 0.7, ElementType.METAL: 0.2}
        self.magic_resistance = {MagicSchool.ELEMENTAL: 0.4}

    def get_class_moves(self) -> List[Move]:
        return [
            Move("Royal Flame", MoveType.MAGIC, 85, 50, accuracy=0.75, element=ElementType.FIRE,
                 magic_school=MagicSchool.ELEMENTAL, effect="Massive AOE blaze", cooldown=4),
            Move("King's Claw", MoveType.PHYSICAL, 60, 0, accuracy=0.9, effect="Crushing physical strike"),
            Move("Metallic Roar", MoveType.HYBRID, 50, 30, accuracy=0.85, element=ElementType.METAL,
                 magic_school=MagicSchool.ARCANE, effect="Piercing roar, reduces defense", cooldown=3),
        ]

    def get_special_ability(self) -> Move:
        return Move("Dragon's Wrath", MoveType.HYBRID, 120, 80, accuracy=0.6, element=ElementType.FIRE, cooldown=10)

class DemonOverlord(Enemy):
    def __init__(self, name: str, level: int):
        super().__init__(name, "Demon Overlord", level)
        self.stats.hp = int(self.stats.hp * 4.2)
        self.stats.strength = int(self.stats.strength * 2.6)
        self.stats.intelligence = int(self.stats.intelligence * 2.2)
        self.stats.defense = int(self.stats.defense * 2.0)
        self.current_hp = self.stats.hp
        self.affinity = {ElementType.DARK: 0.5, ElementType.POISON: 0.3}
        self.magic_resistance = {MagicSchool.DARK: 0.45}

    def get_class_moves(self) -> List[Move]:
        return [
            Move("Hellstorm", MoveType.MAGIC, 65, 35, accuracy=0.85, element=ElementType.DARK,
                 magic_school=MagicSchool.DARK, effect="Burn and poison", cooldown=3),
            Move("Abyssal Siphon", MoveType.MAGIC, 40, 25, accuracy=0.9, element=ElementType.DARK,
                 magic_school=MagicSchool.DARK, effect="Drain life", cooldown=2),
            Move("Corrupting Touch", MoveType.HYBRID, 45, 15, accuracy=0.9, element=ElementType.POISON,
                 magic_school=MagicSchool.DARK, effect="Applies poison", cooldown=2),
        ]

    def get_special_ability(self) -> Move:
        return Move("Overlord's Command", MoveType.UTILITY, 0, 60, accuracy=0.8, effect="Summon lesser demons", cooldown=8)

class CelestialSeraph(Enemy):
    def __init__(self, name: str, level: int):
        super().__init__(name, "Celestial Seraph", level)
        self.stats.hp = int(self.stats.hp * 4.5)
        self.stats.intelligence = int(self.stats.intelligence * 3.0)
        self.stats.magic_defense = int(self.stats.magic_defense * 3.0)
        self.stats.defense = int(self.stats.defense * 1.8)
        self.current_hp = self.stats.hp
        self.affinity = {ElementType.LIGHT: 0.6, ElementType.SPIRIT: 0.3}
        self.magic_resistance = {MagicSchool.LIGHT: 0.5}

    def get_class_moves(self) -> List[Move]:
        return [
            Move("Radiant Lance", MoveType.MAGIC, 75, 45, accuracy=0.85, element=ElementType.LIGHT,
                 magic_school=MagicSchool.LIGHT, effect="Piercing light", cooldown=3),
            Move("Seraphic Hymn", MoveType.UTILITY, 0, 30, accuracy=1.0, effect="Heals allies and buffs", cooldown=4),
            Move("Spirit Bind", MoveType.MAGIC, 50, 25, accuracy=0.9, element=ElementType.SPIRIT,
                 magic_school=MagicSchool.LIGHT, effect="Silences and weakens enemies", cooldown=3),
        ]

    def get_special_ability(self) -> Move:
        return Move("Ascension", MoveType.UTILITY, 0, 80, accuracy=0.7, effect="Massive heal and cleanse", cooldown=10)

class FloatingText:
    """Floating damage/heal numbers for visual feedback."""
    def __init__(self, x: float, y: float, text: str, color: Tuple[int, int, int], duration: int = 1500):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.start_time = pygame.time.get_ticks()
        self.duration = duration
        self.font = pygame.font.Font(None, 28)
    
    def is_alive(self) -> bool:
        return pygame.time.get_ticks() - self.start_time < self.duration
    
    def draw(self, screen: pygame.Surface):
        elapsed = pygame.time.get_ticks() - self.start_time
        progress = elapsed / self.duration
        
        # Move upward over time
        y = self.y - progress * 40
        
        # Fade out
        alpha = int(255 * (1 - progress))
        surf = self.font.render(self.text, True, self.color)
        surf.set_alpha(alpha)
        
        screen.blit(surf, (self.x, y))


class Button:
    
    def draw(self, screen: pygame.Surface):
        # Smooth hover scale animation
        target_scale = 1.05 if self.hovered else 1.0
        self.hover_scale += (target_scale - self.hover_scale) * 0.1
        
        # Draw shadow/depth effect
        shadow_color = (10, 10, 15)
        pygame.draw.rect(screen, shadow_color, (self.rect.x + 3, self.rect.y + 3, self.rect.width, self.rect.height), 0)
        
        # Select color with gradient effect
        if self.active:
            color = COLOR_BUTTON_ACTIVE
        elif self.hovered:
            color = COLOR_BUTTON_HOVER
        else:
            color = COLOR_BUTTON
        
        # Draw main button
        pygame.draw.rect(screen, color, self.rect, 0)
        
        # Draw glowing border when hovered
        if self.hovered:
            pygame.draw.rect(screen, COLOR_ACCENT, self.rect, 3)
        else:
            pygame.draw.rect(screen, COLOR_ACCENT, self.rect, 2)
        
        # Render text
        text_surface = self.font.render(self.text, True, COLOR_TEXT)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
    
    def update(self, mouse_pos: Tuple[int, int], mouse_clicked: bool) -> bool:
        self.hovered = self.rect.collidepoint(mouse_pos)
        if self.hovered and mouse_clicked:
            self.active = True
            return True
        self.active = False
        return False

class Battle:
    def __init__(self, player: Character, enemies: List[Character]):
        self.player = player
        self.enemies = enemies
        self.turn_count = 0
        self.battle_log: List[str] = []
        self.current_target = 0
        self.selected_move = None
        self.battle_over = False
        self.victory = False
        self.last_action_message = ""
        self.last_action_time = 0
        self.floating_texts: List[FloatingText] = []  # For damage/heal numbers
    
    def log(self, message: str):
        self.battle_log.append(message)
        if len(self.battle_log) > 20:
            self.battle_log.pop(0)
    
    def calculate_damage(self, attacker: Character, move: Move, defender: Character) -> int:
        weapon_bonus = attacker.get_weapon_bonus() if hasattr(attacker, 'get_weapon_bonus') else 0
        
        # Weapon synergy bonus: +15% damage if move matches weapon
        synergy_bonus = 1.0
        if attacker.weapon:
            if "scythe" in move.name.lower() and attacker.weapon.weapon_type == 'Scythe':
                synergy_bonus = 1.15
            elif "sickle" in move.name.lower() and attacker.weapon.weapon_type == 'Sickle':
                synergy_bonus = 1.15
            elif "sword" in move.name.lower() and attacker.weapon.weapon_type == 'Sword':
                synergy_bonus = 1.15

        if move.move_type == MoveType.PHYSICAL:
            base_damage = int((move.base_damage + (attacker.stats.strength // 3) + weapon_bonus) * synergy_bonus)
            # If the move has no element but weapon provides one, use weapon element
            element = move.element or (attacker.weapon.element if attacker.weapon else None)
            damage = defender.take_damage(base_damage, element)
        elif move.move_type == MoveType.MAGIC:
            base_damage = move.base_damage + (attacker.stats.intelligence // 2)
            damage = defender.take_magic_damage(base_damage, move.magic_school)
        elif move.move_type == MoveType.HYBRID:
            base_damage = int((move.base_damage + ((attacker.stats.strength + attacker.stats.intelligence) // 4) + weapon_bonus) * synergy_bonus)
            # hybrid: split between magic and physical
            magic_part = int(base_damage * 0.6)
            physical_part = int(base_damage * 0.4)
            damage = defender.take_magic_damage(magic_part, move.magic_school)
            element = move.element or (attacker.weapon.element if attacker.weapon else None)
            damage += defender.take_damage(physical_part, element)
        else:
            damage = 0
        
        # Add floating damage text with synergy indicator if bonus applied
        if damage > 0:
            damage_text = f"-{damage}"
            if synergy_bonus > 1.0:
                damage_text += "✨"  # Show synergy bonus
            ft = FloatingText(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2, damage_text, COLOR_HEALTH)
            self.floating_texts.append(ft)
        
        return damage
    
    def execute_move(self, attacker: Character, move: Move, target: Character) -> bool:
        if not attacker.use_move(move):
            if attacker.current_mana < move.mana_cost:
                self.log(f"{attacker.name} doesn't have enough mana!")
            else:
                self.log(f"{move.name} is on cooldown!")
            return False

        if random.random() > move.accuracy:
            self.log(f"{attacker.name}'s {move.name} missed!")
            self.last_action_message = f"{attacker.name}'s {move.name} missed!"
            self.last_action_time = pygame.time.get_ticks()
            return False

        if move.move_type == MoveType.DEFENSIVE:
            effect = StatusEffect(f"{move.name}", 2, "buff", {"defense": 5, "magic_defense": 3})
            attacker.add_status_effect(effect)
            self.log(f"{attacker.name} uses {move.name}!")
            self.last_action_message = f"{attacker.name} uses {move.name}!"
            self.last_action_time = pygame.time.get_ticks()
        elif move.move_type == MoveType.UTILITY:
            if "heal" in move.name.lower():
                heal = attacker.heal(30)
                self.log(f"{attacker.name} heals for {heal} HP!")
                self.last_action_message = f"{attacker.name} heals for {heal} HP!"
                self.last_action_time = pygame.time.get_ticks()
            else:
                self.log(f"{attacker.name} uses {move.name}!")
                self.last_action_message = f"{attacker.name} uses {move.name}!"
                self.last_action_time = pygame.time.get_ticks()
        else:
            damage = self.calculate_damage(attacker, move, target)
            self.log(f"{attacker.name} uses {move.name}! Deals {damage} damage!")
            self.last_action_message = f"{attacker.name} uses {move.name}! Deals {damage} dmg"
            self.last_action_time = pygame.time.get_ticks()

            if move.effect and "stun" in move.effect.lower():
                target.add_status_effect(StatusEffect("Stunned", 1, "debuff", {"speed": -5, "dexterity": -3}))
            elif move.effect and "slow" in move.effect.lower():
                target.add_status_effect(StatusEffect("Slowed", 2, "debuff", {"speed": -3}))
            elif move.effect and "drain" in move.effect.lower():
                heal_amount = int(damage * 0.5)
                attacker.heal(heal_amount)
                self.log(f" Heals {heal_amount} HP!")
                self.last_action_message += f" Heals {heal_amount} HP!"
                self.last_action_time = pygame.time.get_ticks()

        return True
    
    def player_attack(self, move: Move, target: Character):
        self.execute_move(self.player, move, target)
        self.player.update_cooldowns()
        
        if not self.is_over():
            self.enemy_turn()
        
        # After both sides acted, update statuses and cooldowns
        self.end_turn_update()
        self.check_battle_over()

    def end_turn_update(self):
        """Update status durations and cooldowns for player and enemies at end of turn."""
        # Update player
        self.player.update_status_effects()
        self.player.update_cooldowns()

        # Update enemies
        for enemy in self.enemies:
            enemy.update_status_effects()
            enemy.update_cooldowns()
    
    def enemy_turn(self):
        for enemy in self.enemies:
            if not enemy.is_alive():
                continue
            # Enemy AI heuristic: prefer life-drain when low HP, else use highest damage usable move
            usable_moves = [m for m in enemy.moves if enemy.current_mana >= m.mana_cost and enemy.move_cooldowns.get(m.name, 0) == 0]
            chosen = None
            if usable_moves:
                # Prefer drain/heal style moves if enemy is below 60% HP
                if enemy.current_hp < enemy.stats.hp * 0.6:
                    drains = [m for m in usable_moves if 'drain' in (m.effect or '').lower() or 'life drain' in m.name.lower()]
                    if drains:
                        chosen = random.choice(drains)
                if not chosen:
                    # pick the usable move with highest base_damage
                    chosen = max(usable_moves, key=lambda m: m.base_damage)
            else:
                chosen = Move("Attack", MoveType.PHYSICAL, 10, 0)

            if not self.execute_move(enemy, chosen, self.player):
                basic_move = Move("Attack", MoveType.PHYSICAL, 8, 0)
                self.execute_move(enemy, basic_move, self.player)

            enemy.update_cooldowns()
        # After all enemies acted, update statuses and cooldowns
        self.end_turn_update()
    
    def is_over(self) -> bool:
        if not self.player.is_alive():
            return True
        if all(not enemy.is_alive() for enemy in self.enemies):
            return True
        return False
    
    def check_battle_over(self):
        if not self.player.is_alive():
            self.battle_over = True
            self.victory = False
            self.log("You have been defeated!")
        elif all(not enemy.is_alive() for enemy in self.enemies):
            self.battle_over = True
            self.victory = True
            self.player.level += 1
            self.player.experience += 100
            self.log("Victory! You defeated all enemies!")

class Game:
    def __init__(self):
        # Initialize Pygame subsystems on-demand to avoid side-effects at import time
        try:
            pygame.init()
        except Exception:
            pass

        try:
            pygame.mixer.init()
        except Exception:
            # audio might not be available in headless environments; ignore
            pass

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Mystical Adventures: Realm of Magic & Mystery")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        
        # Animation timer for menu title pulse effect
        self.frame_count = 0
        
        self.state = GameState.MENU
        self.player: Optional[Character] = None
        self.current_battle: Optional[Battle] = None
        self.buttons: List[Button] = []
        self.character_classes = [
            ("Warrior", Warrior),
            ("Mage", Mage),
            ("Dark Knight", DarkKnight),
            ("Paladin", Paladin),
            ("Ranger", Ranger),
        ]
        # Store factories (callables) that return fresh enemy instances when invoked.
        self.locations = {
            "Dark Forest": [
                lambda: Enemy("Shadow Wraith", "Dark Spirit", 1),
                lambda: Enemy("Forest Guardian", "Beast", 1),
            ],
            "Volcanic Crater": [
                lambda: Dragon("Fire Dragon", 2),
                lambda: Phoenix("Phoenix Guardian", 2),
            ],
            "Frozen Tundra": [
                lambda: Enemy("Frost Giant", "Giant", 2),
                lambda: Enemy("Blizzard Wisp", "Elemental", 2),
            ],
            "Ancient Temple": [
                lambda: Demon("Corrupted Demon", 3),
                lambda: Enemy("Temple Guardian", "Warrior", 3),
            ],
            "Abyss Gate": [
                lambda: Leviathan("Leviathan of the Deep", 4),
                lambda: Demon("Demon Prince", 4),
            ],
            "Mythical Peak": [
                lambda: Titan("Mountain Titan", 4),
                lambda: God("Sky God", 5),
            ],
            "Dragon's Crown": [
                lambda: DragonKing("Dragon King", 8),
            ],
            "Abyssal Throne": [
                lambda: DemonOverlord("Demon Overlord", 9),
            ],
            "Shadow Palace": [
                lambda: ShadowEmperor("Shadow Emperor", 10),
            ],
            "Sky Citadel": [
                lambda: CelestialSeraph("Celestial Seraph", 9),
            ],
            "Hell's Inferno": [
                lambda: Demon("Demon Lord", 5),
                lambda: Dragon("Infernal Dragon", 5),
            ],
            "Celestial Realm": [
                lambda: God("Light God", 6),
                lambda: Phoenix("Eternal Phoenix", 5),
            ],
        }
        self.visited_locations = set()
        self.show_inventory = False
        self.inventory = []
        # save file
        self.save_path = os.path.join(os.getcwd(), "savegame.json")
        self.last_message = ""
        self.last_message_time = 0
        # audio cache
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        # attempt to play background music if present
        try:
            music_path = os.path.join(os.getcwd(), 'assets', 'music.ogg')
            if os.path.exists(music_path) and pygame.mixer.get_init():
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.set_volume(0.4)
                pygame.mixer.music.play(-1)
        except Exception:
            pass

    def play_sfx(self, relpath: str, volume: float = 0.8):
        """Play a short sound effect if mixer is available and the file exists."""
        try:
            if not pygame.mixer.get_init():
                return
            path = os.path.join(os.getcwd(), relpath)
            if not os.path.exists(path):
                return
            snd = self.sounds.get(path)
            if not snd:
                snd = pygame.mixer.Sound(path)
                self.sounds[path] = snd
            snd.set_volume(volume)
            snd.play()
        except Exception:
            pass
    
    def draw_menu(self):
        self.screen.fill(COLOR_BG)
        
        # Animated title with pulsing glow effect
        pulse = abs(pygame.time.get_ticks() % 2000 - 1000) / 1000.0  # 0 to 1 oscillation
        title_color = tuple(int(c + (255 - c) * pulse * 0.3) for c in COLOR_ACCENT)
        
        title = self.font_large.render("MYSTICAL ADVENTURES", True, title_color)
        subtitle = self.font_medium.render("Realm of Magic & Mystery", True, COLOR_TEXT)
        
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 100))
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 180))
        
        # Decorative lines
        pygame.draw.line(self.screen, COLOR_ACCENT, (200, 250), (SCREEN_WIDTH - 200, 250), 2)
        
        start_button = Button(SCREEN_WIDTH // 2 - 100, 350, 200, 60, "Start Game")
        load_button = Button(SCREEN_WIDTH // 2 - 100, 450, 200, 60, "Load Game")
        save_button = Button(SCREEN_WIDTH // 2 - 100, 550, 200, 60, "Save Game")
        quit_button = Button(SCREEN_WIDTH // 2 - 100, 650, 200, 60, "Quit")

        self.buttons = [start_button, load_button, save_button, quit_button]

        for button in self.buttons:
            button.draw(self.screen)

        # show brief status message (save/load success or failure)
        if self.last_message:
            elapsed = pygame.time.get_ticks() - self.last_message_time
            if elapsed < 2000:
                msg_surf = self.font_small.render(self.last_message, True, COLOR_ACCENT)
                self.screen.blit(msg_surf, (SCREEN_WIDTH // 2 - msg_surf.get_width() // 2, 740))
    
    def draw_class_select(self):
        self.screen.fill(COLOR_BG)
        title = self.font_large.render("Choose Your Class", True, COLOR_ACCENT)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))
        
        self.buttons = []
        for i, (class_name, _) in enumerate(self.character_classes):
            y = 150 + i * 130
            button = Button(SCREEN_WIDTH // 2 - 150, y, 300, 100, class_name)
            self.buttons.append(button)
            button.draw(self.screen)
    
    def draw_location_select(self):
        self.screen.fill(COLOR_BG)
        title = self.font_large.render("Choose Location", True, COLOR_ACCENT)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))
        
        self.buttons = []
        available = [loc for loc in self.locations.keys() if loc not in self.visited_locations]
        
        for i, location in enumerate(available):
            y = 150 + i * 120
            button = Button(SCREEN_WIDTH // 2 - 150, y, 300, 100, location)
            self.buttons.append(button)
            button.draw(self.screen)
        
        back_button = Button(50, SCREEN_HEIGHT - 80, 200, 60, "Back to Menu")
        self.buttons.append(back_button)
        back_button.draw(self.screen)
    
    def draw_battle(self):
        self.screen.fill(COLOR_BG)
        
        # Draw player with subtle glow border
        glow_color = tuple(min(255, c + 30 * abs(((self.frame_count // 5) % 2) - 0.5) * 2) for c in COLOR_PLAYER)
        pygame.draw.rect(self.screen, glow_color, (45, 45, 360, 310), 3)
        pygame.draw.rect(self.screen, COLOR_PANEL, (50, 50, 350, 300))
        player_name = self.font_medium.render(f"{self.player.name}", True, COLOR_PLAYER)
        self.screen.blit(player_name, (70, 70))
        # Show equipped weapon
        weapon_name = self.player.weapon.name if getattr(self.player, 'weapon', None) else "None"
        weapon_surf = self.font_small.render(f"Weapon: {weapon_name}", True, COLOR_ACCENT)
        self.screen.blit(weapon_surf, (70, 95))
        
        # HP Bar
        hp_ratio = max(0, self.player.current_hp / self.player.stats.hp)
        pygame.draw.rect(self.screen, COLOR_HEALTH, (70, 120, int(300 * hp_ratio), 20))
        pygame.draw.rect(self.screen, COLOR_TEXT, (70, 120, 300, 20), 2)
        hp_text = self.font_small.render(f"HP: {self.player.current_hp}/{self.player.stats.hp}", True, COLOR_TEXT)
        self.screen.blit(hp_text, (80, 100))
        
        # Mana Bar
        mana_ratio = max(0, self.player.current_mana / self.player.stats.mana)
        pygame.draw.rect(self.screen, COLOR_MANA, (70, 160, int(300 * mana_ratio), 20))
        pygame.draw.rect(self.screen, COLOR_TEXT, (70, 160, 300, 20), 2)
        mana_text = self.font_small.render(f"Mana: {self.player.current_mana}/{self.player.stats.mana}", True, COLOR_TEXT)
        self.screen.blit(mana_text, (80, 140))
        
        level_text = self.font_small.render(f"Level: {self.player.level}", True, COLOR_TEXT)
        self.screen.blit(level_text, (70, 200))
        
        # Display player status effects
        if self.player.status_effects:
            status_text = ", ".join([e.name for e in self.player.status_effects])
            status_surf = self.font_small.render(status_text, True, COLOR_ACCENT)
            self.screen.blit(status_surf, (70, 230))
        
        # Draw enemies
        self.buttons = []
        enemy_index = 0
        for i, enemy in enumerate(self.current_battle.enemies):
            if enemy.is_alive():
                x = 750 + (i % 2) * 300
                y = 50 + (i // 2) * 250
                
                # Add subtle glow border around enemy (animate based on frame count)
                glow_color = tuple(min(255, c + 30 * abs(((self.frame_count // 5) % 2) - 0.5) * 2) for c in COLOR_ENEMY)
                pygame.draw.rect(self.screen, glow_color, (x - 5, y - 5, 290, 210), 3)
                
                pygame.draw.rect(self.screen, COLOR_PANEL, (x, y, 280, 200))
                
                # Show BOSS badge if it's a boss enemy
                is_boss = isinstance(enemy, (ShadowEmperor, DragonKing, DemonOverlord, CelestialSeraph))
                if is_boss:
                    boss_badge = self.font_small.render("★ BOSS ★", True, (255, 215, 0))
                    self.screen.blit(boss_badge, (x + 180, y + 10))
                
                enemy_name = self.font_medium.render(f"{enemy.name}", True, COLOR_ENEMY)
                self.screen.blit(enemy_name, (x + 10, y + 10))
                
                hp_ratio = max(0, enemy.current_hp / enemy.stats.hp)
                pygame.draw.rect(self.screen, COLOR_HEALTH, (x + 10, y + 50, int(250 * hp_ratio), 15))
                pygame.draw.rect(self.screen, COLOR_TEXT, (x + 10, y + 50, 250, 15), 2)
                
                hp_text = self.font_small.render(f"{enemy.current_hp}/{enemy.stats.hp}", True, COLOR_TEXT)
                self.screen.blit(hp_text, (x + 15, y + 70))
                
                # Display status effects
                if enemy.status_effects:
                    status_text = ", ".join([e.name for e in enemy.status_effects])
                    status_surf = self.font_small.render(status_text, True, COLOR_ACCENT)
                    self.screen.blit(status_surf, (x + 10, y + 90))
        
        # Draw moves
        if not self.current_battle.battle_over:
            base_buttons: List[Button] = []
            for i, move in enumerate(self.player.moves):
                row = i // 2
                col = i % 2
                x = 450 + col * 450
                y = 450 + row * 100
                
                # Determine if move can be used and show cooldown/weapon requirement
                cd = self.player.move_cooldowns.get(move.name, 0)
                can_use_weapon = self.player.can_use_move(move)
                can_use = (self.player.current_mana >= move.mana_cost) and (cd == 0) and can_use_weapon
                
                button_text = move.name
                if not can_use_weapon:
                    button_text += " (Need Weapon)"
                elif cd > 0:
                    button_text += f" (CD {cd})"
                elif self.player.current_mana < move.mana_cost:
                    button_text += " (No Mana)"
                
                button = Button(x, y, 400, 80, button_text)
                base_buttons.append(button)
                button.draw(self.screen)
            
            # Special move button
            special = self.player.get_special_ability()
            cd_special = self.player.move_cooldowns.get(special.name, 0)
            can_use_special = (self.player.current_mana >= special.mana_cost) and (cd_special == 0)
            if cd_special > 0:
                button_text = f"{special.name} (CD {cd_special})"
            elif self.player.current_mana < special.mana_cost:
                button_text = special.name + " (No Mana)"
            else:
                button_text = special.name
            special_button = Button(450, 750, 400, 80, button_text)
            base_buttons.append(special_button)
            special_button.draw(self.screen)

            # Inventory toggle button
            inv_button = Button(900, 750, 200, 80, "Inventory")
            base_buttons.append(inv_button)
            inv_button.draw(self.screen)

            # If inventory is open, render inventory panel and item buttons
            item_buttons: List[Button] = []
            if self.show_inventory:
                panel_w, panel_h = 500, 400
                panel_x = SCREEN_WIDTH // 2 - panel_w // 2
                panel_y = SCREEN_HEIGHT // 2 - panel_h // 2
                pygame.draw.rect(self.screen, COLOR_PANEL, (panel_x, panel_y, panel_w, panel_h))
                pygame.draw.rect(self.screen, COLOR_ACCENT, (panel_x, panel_y, panel_w, panel_h), 3)
                title = self.font_medium.render("Inventory", True, COLOR_ACCENT)
                self.screen.blit(title, (panel_x + 20, panel_y + 10))

                for idx, item in enumerate(self.inventory):
                    iy = panel_y + 60 + idx * 60
                    item_text = f"{item['name']} x{item.get('count', 0)}"
                    btn = Button(panel_x + 20, iy, panel_w - 40, 50, item_text)
                    item_buttons.append(btn)
                    btn.draw(self.screen)

            # set combined buttons list so click handling knows indices
            self.buttons = base_buttons + item_buttons
        
        # Draw battle log
        log_rect = pygame.Rect(50, 450, 350, 400)
        pygame.draw.rect(self.screen, COLOR_PANEL, log_rect)
        pygame.draw.rect(self.screen, COLOR_ACCENT, log_rect, 2)
        
        log_y = 470
        for message in self.current_battle.battle_log[-10:]:
            log_text = self.font_small.render(message, True, COLOR_TEXT)
            self.screen.blit(log_text, (70, log_y))
            log_y += 30
        
        # Draw recent action flash (center screen) for 1 second
        if hasattr(self.current_battle, 'last_action_message') and self.current_battle.last_action_message:
            elapsed = pygame.time.get_ticks() - getattr(self.current_battle, 'last_action_time', 0)
            if elapsed < 1000:
                action_text = self.font_medium.render(self.current_battle.last_action_message, True, COLOR_ACCENT)
                self.screen.blit(action_text, (SCREEN_WIDTH // 2 - action_text.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
        
        # Draw and update floating texts (damage/heal numbers)
        if hasattr(self.current_battle, 'floating_texts'):
            for ft in self.current_battle.floating_texts[:]:
                if ft.is_alive():
                    ft.draw(self.screen)
                else:
                    self.current_battle.floating_texts.remove(ft)
        
        # Draw battle over message
        if self.current_battle.battle_over:
            if self.current_battle.victory:
                message = "VICTORY!"
                color = COLOR_PLAYER
            else:
                message = "DEFEAT!"
                color = COLOR_ENEMY
            
            game_over_text = self.font_large.render(message, True, color)
            self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
            
            continue_button = Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 100, 200, 60, "Continue")
            self.buttons = [continue_button]
            continue_button.draw(self.screen)
    
    def handle_menu_click(self, button_index: int):
        # 0: Start, 1: Load, 2: Save, 3: Quit
        if button_index == 0:
            self.state = GameState.CLASS_SELECT
        elif button_index == 1:
            ok = self.load_game()
            self.last_message = "Loaded game." if ok else "No save found."
            self.last_message_time = pygame.time.get_ticks()
            if ok:
                self.state = GameState.LOCATION_SELECT
        elif button_index == 2:
            ok = self.save_game()
            self.last_message = "Game saved." if ok else "Failed to save."
            self.last_message_time = pygame.time.get_ticks()
        elif button_index == 3:
            return False
        return True
    
    def handle_class_select_click(self, button_index: int):
        if 0 <= button_index < len(self.character_classes):
            _, char_class = self.character_classes[button_index]
            self.player = char_class("Hero")
            # initialize a starter inventory
            self.inventory = [
                {"name": "Health Potion", "type": "heal", "value": 50, "count": 3},
                {"name": "Mana Potion", "type": "mana", "value": 30, "count": 2},
            ]
            # Give a starter weapon depending on chosen class
            starter_weapon = None
            if self.player.char_class == 'Warrior':
                starter_weapon = {'name': 'Bronze Sword', 'weapon_type': 'Sword', 'damage_bonus': 6, 'speed_bonus': 0}
            elif self.player.char_class == 'Ranger':
                starter_weapon = {'name': 'Iron Sickle', 'weapon_type': 'Sickle', 'damage_bonus': 4, 'speed_bonus': 1}
            elif self.player.char_class == 'Mage':
                starter_weapon = {'name': 'Apprentice Scythe', 'weapon_type': 'Scythe', 'damage_bonus': 3, 'speed_bonus': 0}
            else:
                starter_weapon = {'name': 'Rusty Sword', 'weapon_type': 'Sword', 'damage_bonus': 3, 'speed_bonus': 0}

            if starter_weapon:
                # add to inventory and auto-equip
                self.inventory.append({'name': starter_weapon['name'], 'type': 'weapon', 'weapon_type': starter_weapon['weapon_type'],
                                       'damage_bonus': starter_weapon['damage_bonus'], 'speed_bonus': starter_weapon['speed_bonus'], 'count': 1})
                self.player.equip_weapon(starter_weapon)
            self.state = GameState.LOCATION_SELECT

    def save_game(self) -> bool:
        if not self.player:
            return False
        data = {
            "name": self.player.name,
            "class": self.player.char_class,
            "stats": {
                "hp": self.player.stats.hp,
                "mana": self.player.stats.mana,
                "strength": self.player.stats.strength,
                "intelligence": self.player.stats.intelligence,
                "dexterity": self.player.stats.dexterity,
                "defense": self.player.stats.defense,
                "magic_defense": self.player.stats.magic_defense,
                "speed": self.player.stats.speed,
            },
            "current_hp": self.player.current_hp,
            "current_mana": self.player.current_mana,
            "level": self.player.level,
            "experience": self.player.experience,
            "inventory": self.inventory,
            "weapon": self.player.weapon.as_dict() if getattr(self.player, 'weapon', None) else None,
            "visited_locations": list(self.visited_locations),
        }
        try:
            with open(self.save_path, 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except Exception:
            return False

    def load_game(self) -> bool:
        if not os.path.exists(self.save_path):
            return False
        try:
            with open(self.save_path, 'r') as f:
                data = json.load(f)

            class_map = {name: cls for name, cls in self.character_classes}
            cls = class_map.get(data.get('class'))
            if not cls:
                return False
            self.player = cls(data.get('name', 'Hero'))
            stats = data.get('stats', {})
            self.player.stats.hp = stats.get('hp', self.player.stats.hp)
            self.player.stats.mana = stats.get('mana', self.player.stats.mana)
            self.player.stats.strength = stats.get('strength', self.player.stats.strength)
            self.player.stats.intelligence = stats.get('intelligence', self.player.stats.intelligence)
            self.player.stats.dexterity = stats.get('dexterity', self.player.stats.dexterity)
            self.player.stats.defense = stats.get('defense', self.player.stats.defense)
            self.player.stats.magic_defense = stats.get('magic_defense', self.player.stats.magic_defense)
            self.player.stats.speed = stats.get('speed', self.player.stats.speed)
            self.player.current_hp = data.get('current_hp', self.player.stats.hp)
            self.player.current_mana = data.get('current_mana', self.player.stats.mana)
            self.player.level = data.get('level', 1)
            self.player.experience = data.get('experience', 0)
            self.inventory = data.get('inventory', [])
            self.visited_locations = set(data.get('visited_locations', []))
            # Restore equipped weapon if present
            weapon_data = data.get('weapon')
            if weapon_data:
                try:
                    self.player.equip_weapon(weapon_data)
                except Exception:
                    pass
            return True
        except Exception:
            return False
    
    def handle_location_select_click(self, button_index: int):
        available = [loc for loc in self.locations.keys() if loc not in self.visited_locations]
        
        if button_index < len(available):
            location = available[button_index]
            self.visited_locations.add(location)
            # Call each factory to create fresh enemy instances
            enemies = [factory() for factory in self.locations[location]]
            self.current_battle = Battle(self.player, enemies)
            self.state = GameState.BATTLE
        elif button_index == len(available):
            self.state = GameState.MENU
    
    def handle_battle_click(self, button_index: int):
        if self.current_battle.battle_over:
            if button_index == 0:
                self.state = GameState.LOCATION_SELECT
        else:
            m = len(self.player.moves)
            # base buttons: moves (0..m-1), special (m), inventory toggle (m+1)
            if button_index < m:
                move = self.player.moves[button_index]
                # Check weapon requirement
                if not self.player.can_use_move(move):
                    self.current_battle.log(f"{move.name} requires a specific weapon!")
                    return
                if self.player.current_mana >= move.mana_cost and \
                   (move.name not in self.player.move_cooldowns or self.player.move_cooldowns[move.name] == 0):
                    living_enemies = [e for e in self.current_battle.enemies if e.is_alive()]
                    if living_enemies:
                        self.current_battle.player_attack(move, living_enemies[0])
            elif button_index == m:
                special = self.player.get_special_ability()
                if self.player.current_mana >= special.mana_cost and \
                   (special.name not in self.player.move_cooldowns or self.player.move_cooldowns[special.name] == 0):
                    living_enemies = [e for e in self.current_battle.enemies if e.is_alive()]
                    if living_enemies:
                        self.current_battle.player_attack(special, living_enemies[0])
            elif button_index == m + 1:
                # toggle inventory display
                self.show_inventory = not self.show_inventory
            else:
                # inventory item buttons start at index m+2
                inv_idx = button_index - (m + 2)
                if 0 <= inv_idx < len(self.inventory):
                    self.use_item(inv_idx)

    def use_item(self, inv_idx: int):
        if inv_idx < 0 or inv_idx >= len(self.inventory):
            return
        item = self.inventory[inv_idx]
        if item.get('count', 0) <= 0:
            return

        if item['type'] == 'heal':
            healed = self.player.heal(item['value'])
            if self.current_battle:
                self.current_battle.log(f"Used {item['name']} and healed {healed} HP")
                self.current_battle.last_action_message = f"Used {item['name']} +{healed} HP"
                self.current_battle.last_action_time = pygame.time.get_ticks()
                # Add floating heal text
                ft = FloatingText(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 100, f"+{healed}", COLOR_MANA)
                self.current_battle.floating_texts.append(ft)
            # play heal sfx if available
            try:
                self.play_sfx('assets/sfx/heal.wav', volume=0.8)
            except Exception:
                pass
        elif item['type'] == 'mana':
            restored = self.player.restore_mana(item['value'])
            if self.current_battle:
                self.current_battle.log(f"Used {item['name']} and restored {restored} Mana")
                self.current_battle.last_action_message = f"Used {item['name']} +{restored} Mana"
                self.current_battle.last_action_time = pygame.time.get_ticks()
                # Add floating mana restore text
                ft = FloatingText(SCREEN_WIDTH // 2 + 50, SCREEN_HEIGHT // 2 + 100, f"+{restored}", COLOR_ACCENT)
                self.current_battle.floating_texts.append(ft)
            try:
                self.play_sfx('assets/sfx/mana.wav', volume=0.7)
            except Exception:
                pass
        elif item['type'] == 'weapon':
            # Equip weapon from inventory
            self.player.equip_weapon(item)
            self.current_battle.log(f"Equipped {item['name']}!")
            self.current_battle.last_action_message = f"Equipped {item['name']}!"
            self.current_battle.last_action_time = pygame.time.get_ticks()
            ft = FloatingText(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 100, f"⚔ {item['name']} Equipped!", (255, 215, 0))
            self.current_battle.floating_texts.append(ft)
            # Don't consume weapon
            return

        # decrement item count
        item['count'] = max(0, item.get('count', 1) - 1)
        # remove if empty
        if item['count'] == 0:
            self.inventory.pop(inv_idx)
        # close inventory if empty
        if not self.inventory:
            self.show_inventory = False
    
    def run(self):
        running = True
        while running:
            mouse_pos = pygame.mouse.get_pos()
            mouse_clicked = False
                        
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_clicked = True
            
            # Draw current state
            if self.state == GameState.MENU:
                self.draw_menu()
            elif self.state == GameState.CLASS_SELECT:
                self.draw_class_select()
            elif self.state == GameState.LOCATION_SELECT:
                self.draw_location_select()
            elif self.state == GameState.BATTLE:
                self.draw_battle()
            
            # Handle button clicks
            for i, button in enumerate(self.buttons):
                if button.update(mouse_pos, mouse_clicked):
                    if self.state == GameState.MENU:
                        if not self.handle_menu_click(i):
                            running = False
                    elif self.state == GameState.CLASS_SELECT:
                        self.handle_class_select_click(i)
                    elif self.state == GameState.LOCATION_SELECT:
                        self.handle_location_select_click(i)
                    elif self.state == GameState.BATTLE:
                        self.handle_battle_click(i)
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        # Clean up Pygame
        try:
            pygame.mixer.quit()
        except Exception:
            pass
        try:
            pygame.quit()
        except Exception:
            pass


def launch_gui():
    """Programmatic entrypoint for launching the Pygame GUI from other modules."""
    game = Game()
    game.run()


if __name__ == "__main__":
    launch_gui()
