from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app) 

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = '' 
app.config['MYSQL_DB'] = 'steam_'

try:
    from controllers.universal_controller import universal_blueprint
    app.register_blueprint(universal_blueprint, url_prefix='/api')
except ImportError as e:
    print(f"Warning: universal_controller not found: {e}")

try:
    from controllers.stored_procedures_controller import sp_bp
    app.register_blueprint(sp_bp, url_prefix='/api/sp')
except ImportError as e:
    print(f"Warning: stored_procedures_controller not found: {e}")

@app.route('/')
def home():
    endpoints = {
        'CRUD Operations': '/api/<table_name>',
        'One-to-Many Relationship': '/api/<main_table>/<id>/<foreign_table>',
        'Many-to-Many Relationship': '/api/<main_table>/<id>/<related_table>/via/<junction_table>'
    }

    try:
        from controllers.stored_procedures_controller import sp_bp
        endpoints['Stored Procedures'] = {
            'create_review': '/api/sp/reviews',
            'link_user_game': '/api/sp/link-user-game', 
            'game_stats': '/api/sp/game-stats',
            'create_random_tables': '/api/sp/create-random-tables',
            'insert_nonames': '/api/sp/insert-nonames'
        }
    except ImportError:
        pass
    
    return jsonify({
        'message': 'Steam Universal CRUD API is running on port 5001!',
        'endpoints': endpoints
    })

if __name__ == '__main__':
    app.run(debug=True, port=5001)