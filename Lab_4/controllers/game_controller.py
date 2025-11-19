from flask import Blueprint, jsonify, request
from services.game_service import GameService

game_bp = Blueprint('game_bp', __name__)
service = GameService()

@game_bp.route('/games', methods=['GET'])
def get_games():
    return jsonify(service.get_all_games())

@game_bp.route('/games/<int:game_id>', methods=['GET'])
def get_game(game_id):
    game = service.get_game(game_id)
    return jsonify(game) if game else ('Game not found', 404)

@game_bp.route('/games', methods=['POST'])
def create_game():
    data = request.json
    new_id = service.add_game(data)
    return jsonify({'game_id': new_id}), 201

@game_bp.route('/games/<int:game_id>/users', methods=['GET'])
def get_game_users(game_id):
    """M:1 зв'язок - користувачі, які мають гру"""
    users = service.get_users_by_game(game_id)
    return jsonify(users)

@game_bp.route('/games/<int:game_id>/achievements', methods=['GET'])
def get_game_achievements(game_id):
    achievements = service.get_game_achievements(game_id)
    return jsonify(achievements)