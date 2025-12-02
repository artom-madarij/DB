from flask import Blueprint, jsonify, request
import mysql.connector
from config import db_config

sp_bp = Blueprint('sp_bp', __name__)

def get_connection():
    return mysql.connector.connect(**db_config)

@sp_bp.route('/reviews', methods=['POST'])
def create_review():
    try:
        data = request.json
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.callproc('sp_insert_user_review', [
            data['user_id'],
            data['game_id'], 
            data['rating'],
            data.get('comment', '')
        ])
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Review created successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@sp_bp.route('/link-user-game', methods=['POST'])
def link_user_game():
    try:
        data = request.json
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.callproc('sp_link_user_game_by_names', [
            data['user_name'],
            data['game_title']
        ])
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'User and game linked successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@sp_bp.route('/game-stats', methods=['GET'])
def get_game_stats():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.callproc('sp_get_game_price_stats')
        result = []
        for result_set in cursor.stored_results():
            result = result_set.fetchall()
        
        cursor.close()
        conn.close()
        
        if result:
            stats = {
                'max_price': float(result[0][0]),
                'min_price': float(result[0][1]),
                'avg_price': float(result[0][2]),
                'sum_price': float(result[0][3])
            }
            return jsonify(stats)
        return jsonify({'error': 'No stats found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@sp_bp.route('/create-random-tables', methods=['POST'])
def create_random_tables():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.callproc('sp_create_random_tables')
        result = []
        for result_set in cursor.stored_results():
            result = result_set.fetchall()
        
        conn.commit()
        cursor.close()
        conn.close()
        
        if result:
            return jsonify({
                'table1': result[0][0],
                'table2': result[0][1],
                'message': 'Random tables created successfully'
            })
        return jsonify({'error': 'Failed to create tables'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@sp_bp.route('/insert-nonames', methods=['POST'])
def insert_nonames():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.callproc('sp_insert_nonames')
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': '10 Noname users inserted successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500