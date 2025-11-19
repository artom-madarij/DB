from flask import Flask, jsonify
from controllers.universal_controller import universal_blueprint
from flask_cors import CORS

app = Flask(__name__)
CORS(app) 

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = '' 
app.config['MYSQL_DB'] = 'steam_'               

app.register_blueprint(universal_blueprint, url_prefix='/api')

@app.route('/')
def home():
    return jsonify({
        'message': 'Steam Universal CRUD API is running on port 5001!',
        'endpoints': {
            'CRUD Operations': '/api/<table_name>',
            'One-to-Many Relationship': '/api/<main_table>/<id>/<foreign_table>',
            'Many-to-Many Relationship': '/api/<main_table>/<id>/<related_table>/via/<junction_table>'
        }
    })

if __name__ == '__main__':
    app.run(debug=True, port=5001)