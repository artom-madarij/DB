from flask import Blueprint, jsonify, request
from services.user_service import UserService

user_bp = Blueprint('user_bp', __name__)
service = UserService()

@user_bp.route('/users', methods=['GET'])
def get_users():
    return jsonify(service.get_all_users())

@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = service.get_user(user_id)
    return jsonify(user) if user else ('Not found', 404)

@user_bp.route('/users', methods=['POST'])
def create_user():
    data = request.json
    new_id = service.add_user(data)
    return jsonify({'user_id': new_id}), 201

@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.json
    service.update_user(user_id, data)
    return jsonify({'message': 'Updated'})

@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    service.delete_user(user_id)
    return jsonify({'message': 'Deleted'})
