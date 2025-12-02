#!/usr/bin/env python3
"""
Web server to run the adventure game via Flask.
Access the game at: http://localhost:5000
"""

from flask import Flask, render_template, jsonify, request
import json
import os
from adventure_game_gui import Game, GameState, MoveType, ElementType

app = Flask(__name__)
game_instance = None
game_state_data = {}

def init_game():
    """Initialize a new game instance."""
    global game_instance
    game_instance = Game()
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
    
    game_instance.state = GameState.LOCATION_SELECT
    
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
    
    if location_name in game_instance.locations:
        enemy_factory = game_instance.locations[location_name]
        enemy = enemy_factory()
        game_instance.current_battle = game_instance.Battle([enemy])
        game_instance.state = GameState.BATTLE
        
        return jsonify({
            'status': 'ok',
            'state': 'BATTLE',
            'enemy': enemy.name,
            'player_hp': game_instance.player.current_hp,
            'enemy_hp': enemy.current_hp
        })
    
    return jsonify({'status': 'error', 'message': 'Location not found'})

@app.route('/api/get-state', methods=['GET'])
def get_state():
    """Get current game state."""
    if not game_instance:
        return jsonify({'status': 'error', 'message': 'Game not initialized'})
    
    state_info = {
        'state': str(game_instance.state).split('.')[-1],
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
    
    if not game_instance or not game_instance.current_battle:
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
    print("Starting Adventure Game Web Server...")
    print("Access the game at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
