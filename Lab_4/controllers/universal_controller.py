from flask import Blueprint, jsonify, request
from services.universal_service import UniversalService

universal_blueprint = Blueprint('universal', __name__)
universal_service = UniversalService()

@universal_blueprint.route('/<string:table_name>', methods=['GET'])
def get_all(table_name):
    try:
        data = universal_service.get_all(table_name)
        return jsonify({
            'table': table_name,
            'data': data,
            'count': len(data)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@universal_blueprint.route('/<string:table_name>/<int:record_id>', methods=['GET'])
def get_by_id(table_name, record_id):
    try:
        data = universal_service.get_by_id(table_name, record_id)
        if data:
            return jsonify(data), 200
        return jsonify({'error': 'Record not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@universal_blueprint.route('/<string:table_name>', methods=['POST'])
def create_record(table_name):
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        new_id = universal_service.create(table_name, data)
        if new_id:
            return jsonify({
                'message': 'Record created successfully',
                'id': new_id
            }), 201
        return jsonify({'error': 'Failed to create record'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@universal_blueprint.route('/<string:table_name>/<int:record_id>', methods=['PUT'])
def update_record(table_name, record_id):
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        success = universal_service.update(table_name, record_id, data)
        if success:
            return jsonify({'message': 'Record updated successfully'}), 200
        return jsonify({'error': 'Failed to update record'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@universal_blueprint.route('/<string:table_name>/<int:record_id>', methods=['DELETE'])
def delete_record(table_name, record_id):
    try:
        success = universal_service.delete(table_name, record_id)
        if success:
            return jsonify({'message': 'Record deleted successfully'}), 200
        return jsonify({'error': 'Record not found or delete failed'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@universal_blueprint.route('/<string:main_table>/<int:main_id>/<string:foreign_table>', methods=['GET'])
def get_one_to_many(main_table, main_id, foreign_table):
    try:
        data = universal_service.get_one_to_many_relationship(
            main_table, foreign_table, main_id
        )
        
        return jsonify({
            'relationship': 'ONE_TO_MANY',
            'main_table': main_table,
            'main_id': main_id,
            'foreign_table': foreign_table,
            'data': data,
            'count': len(data)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@universal_blueprint.route('/<string:main_table>/all/<string:foreign_table>', methods=['GET'])
def get_all_one_to_many(main_table, foreign_table):
    try:
        data = universal_service.get_all_one_to_many_relationships(
            main_table, foreign_table
        )
        
        return jsonify({
            'relationship': 'ALL_ONE_TO_MANY',
            'main_table': main_table,
            'foreign_table': foreign_table,
            'data': data,
            'total_relationships': len(data)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@universal_blueprint.route('/<string:main_table>/<int:main_id>/<string:related_table>/via/<string:junction_table>', methods=['GET'])
def get_many_to_many(main_table, main_id, related_table, junction_table):
    try:
        data = universal_service.get_many_to_many_relationship(
            main_table, related_table, junction_table, main_id
        )
        
        return jsonify({
            'relationship': 'MANY_TO_MANY',
            'main_table': main_table,
            'main_id': main_id,
            'related_table': related_table,
            'junction_table': junction_table,
            'data': data,
            'count': len(data)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@universal_blueprint.route('/debug/tables', methods=['GET'])
def debug_tables():

    try:
        connection = universal_service.universal_dao.get_connection()
        with connection.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
        connection.close()
        
        table_list = [list(table.values())[0] for table in tables]
        return jsonify({'tables': table_list}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@universal_blueprint.route('/debug/table-structure/<string:table_name>', methods=['GET'])
def debug_table_structure(table_name):

    try:
        connection = universal_service.universal_dao.get_connection()
        with connection.cursor() as cursor:
            cursor.execute(f"DESCRIBE {table_name}")
            structure = cursor.fetchall()
        connection.close()
        
        primary_key = universal_service.universal_dao.get_primary_key(table_name)
        foreign_keys = universal_service.universal_dao.get_foreign_keys(table_name)
        
        return jsonify({
            'table': table_name,
            'primary_key': primary_key,
            'foreign_keys': foreign_keys,
            'structure': structure
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@universal_blueprint.route('/debug/test-connection', methods=['GET'])
def debug_test_connection():

    try:
        connection = universal_service.universal_dao.get_connection()
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1 as test")
            result = cursor.fetchone()
        connection.close()
        
        return jsonify({
            'status': 'success',
            'message': 'Database connection is working',
            'test_result': result
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500