#!/usr/bin/env python3
"""
Web server to run the adventure game via Flask.
Access the game at: http://localhost:5000
"""

from flask import Flask, render_template, jsonify, request
import json
import os

# Prefer the pure-Python game logic (headless-friendly). Fall back to GUI module if needed.
try:
    from adventure_game import Game, MoveType, ElementType
except Exception:
    from adventure_game_gui import Game, MoveType, ElementType

app = Flask(__name__)
game_instance = None
game_state_data = {}

def init_game():
    """Initialize a new game instance."""
    global game_instance
    game_instance = Game()
    # If the Game implementation doesn't expose `locations` (CLI Game),
    # provide a fallback mapping so the web UI can list locations.
    if not hasattr(game_instance, 'locations'):
        try:
            import importlib
            ag = importlib.import_module('adventure_game')
            game_instance.locations = {
                "Dark Forest": [lambda: ag.Enemy("Shadow Wraith", "Dark Spirit", 1)],
                "Volcanic Crater": [lambda: ag.Enemy("Lava Elemental", "Elemental", 2)],
                "Frozen Tundra": [lambda: ag.Enemy("Frost Giant", "Giant", 2)],
                "Ancient Temple": [lambda: ag.Enemy("Cursed Priest", "Dark Mage", 3)],
                "Abyss Gate": [lambda: ag.Enemy("Demon Lord", "Dark Entity", 4)],
            }
        except Exception:
            # If that fails, set a minimal static list of locations
            game_instance.locations = {
                "Dark Forest": [],
                "Volcanic Crater": [],
                "Frozen Tundra": [],
                "Ancient Temple": [],
                "Abyss Gate": [],
            }
    return game_instance

@app.route('/')
def index():
    """Serve the game page."""
    return render_template('game.html')

@app.route('/api/new-game', methods=['POST'])
def new_game():
    """Start a new game."""
    init_game()
    return jsonify({
        'status': 'ok',
        'state': 'MENU',
        'message': 'Game initialized'
    })

@app.route('/api/select-class', methods=['POST'])
def select_class():
    """Select a player class."""
    data = request.json
    class_name = data.get('class_name')
    
    if not game_instance:
        init_game()
    
    # Create player based on class selection
    if class_name == 'Warrior':
        from adventure_game_gui import Warrior
        game_instance.player = Warrior(class_name)
    elif class_name == 'Mage':
        from adventure_game_gui import Mage
        game_instance.player = Mage(class_name)
    elif class_name == 'DarkKnight':
        from adventure_game_gui import DarkKnight
        game_instance.player = DarkKnight(class_name)
    elif class_name == 'Paladin':
        from adventure_game_gui import Paladin
        game_instance.player = Paladin(class_name)
    elif class_name == 'Ranger':
        from adventure_game_gui import Ranger
        game_instance.player = Ranger(class_name)
    
    game_instance.state = 'LOCATION_SELECT'
    
    return jsonify({
        'status': 'ok',
        'player': class_name,
        'state': 'LOCATION_SELECT'
    })

@app.route('/api/select-location', methods=['POST'])
def select_location():
    """Select a battle location."""
    data = request.json
    location_name = data.get('location')
    # Attempt to use the locations mapping on the game instance. Some Game
    # implementations (CLI) provide no factories, so we handle both cases.
    if location_name in getattr(game_instance, 'locations', {}):
        factories = game_instance.locations.get(location_name) or []
        # factories may be a list of callables; pick the first available
        enemy = None
        for f in factories:
            try:
                if callable(f):
                    enemy = f()
                    break
            except Exception:
                continue

        # If we couldn't produce an enemy via factories, try minimal fallback
        if enemy is None:
            # Try to instantiate a generic Enemy from the adventure module
            try:
                import importlib
                ag = importlib.import_module('adventure_game')
                enemy = ag.Enemy(location_name + " Foe", "Beast", 1)
            except Exception:
                return jsonify({'status': 'error', 'message': 'No enemy definitions available for this location'}), 500

        # Create a Battle object from the same module as the game where possible
        try:
            # If the game class provides a Battle attribute, use it
            if hasattr(game_instance, 'Battle'):
                game_instance.current_battle = game_instance.Battle(game_instance.player, [enemy])
            else:
                # Fall back to the adventure_game Battle implementation if available
                import importlib
                ag = importlib.import_module('adventure_game')
                game_instance.current_battle = ag.Battle(game_instance.player, [enemy])
        except Exception:
            # Last resort: attach a minimal battle-like object
            class MinimalBattle:
                def __init__(self, player, enemies):
                    self.player = player
                    self.enemies = enemies
                    self.battle_log = ["Battle started"]
                    self.battle_over = False
                    self.victory = False
                def enemy_turn(self):
                    pass
            game_instance.current_battle = MinimalBattle(game_instance.player, [enemy])

        game_instance.state = 'BATTLE'

        # Determine enemy HP safely
        if hasattr(enemy, 'current_hp'):
            enemy_hp_value = enemy.current_hp
        elif hasattr(enemy, 'stats') and hasattr(enemy.stats, 'hp'):
            enemy_hp_value = enemy.stats.hp
        else:
            enemy_hp_value = 0

        return jsonify({
            'status': 'ok',
            'state': 'BATTLE',
            'enemy': getattr(enemy, 'name', 'Unknown'),
            'player_hp': getattr(game_instance.player, 'current_hp', 0),
            'enemy_hp': enemy_hp_value
        })
    
    return jsonify({'status': 'error', 'message': 'Location not found'})

@app.route('/api/get-state', methods=['GET'])
def get_state():
    """Get current game state."""
    if not game_instance:
        return jsonify({'status': 'error', 'message': 'Game not initialized'})
    
    state_info = {
        'state': str(game_instance.state).split('.')[-1] if game_instance and getattr(game_instance, 'state', None) else 'MENU',
        'player': None,
        'battle': None
    }
    
    if game_instance.player:
        state_info['player'] = {
            'name': game_instance.player.name,
            'hp': game_instance.player.current_hp,
            'max_hp': game_instance.player.stats.hp,
            'mana': game_instance.player.current_mana,
            'max_mana': game_instance.player.stats.mana,
            'level': game_instance.player.level,
            'moves': [{'name': m.name, 'mana_cost': m.mana_cost} for m in game_instance.player.moves]
        }
    
    if game_instance.current_battle:
        enemies = []
        for enemy in game_instance.current_battle.enemies:
            if enemy.is_alive():
                enemies.append({
                    'name': enemy.name,
                    'hp': enemy.current_hp,
                    'max_hp': enemy.stats.hp
                })
        state_info['battle'] = {
            'enemies': enemies,
            'log': game_instance.current_battle.battle_log[-5:],
            'over': game_instance.current_battle.battle_over,
            'victory': getattr(game_instance.current_battle, 'victory', False)
        }
    
    return jsonify(state_info)

@app.route('/api/execute-move', methods=['POST'])
def execute_move():
    """Execute a player move."""
    data = request.json
    move_name = data.get('move_name')
    
    if not game_instance or not getattr(game_instance, 'current_battle', None):
        return jsonify({'status': 'error', 'message': 'No active battle'})
    
    # Find the move
    move = None
    for m in game_instance.player.moves:
        if m.name == move_name:
            move = m
            break
    
    if not move:
        return jsonify({'status': 'error', 'message': 'Move not found'})
    
    # Execute player move
    game_instance.current_battle.execute_move(game_instance.player, move, game_instance.current_battle.enemies[0])
    
    # Enemy turn
    if not game_instance.current_battle.battle_over:
        game_instance.current_battle.enemy_turn()
    
    return get_state()

@app.route('/api/classes', methods=['GET'])
def get_classes():
    """Get available player classes."""
    return jsonify({
        'classes': ['Warrior', 'Mage', 'DarkKnight', 'Paladin', 'Ranger']
    })

@app.route('/api/locations', methods=['GET'])
def get_locations():
    """Get available battle locations."""
    if not game_instance:
        init_game()
    
    return jsonify({
        'locations': list(game_instance.locations.keys())
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', '0') == '1'
    print(f"Starting Adventure Game Web Server on 0.0.0.0:{port} (debug={debug})")
    app.run(debug=debug, host='0.0.0.0', port=port)
