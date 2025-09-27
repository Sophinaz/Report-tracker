import os
from flask import Flask, request, jsonify, g
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from db import init_db_pool, get_db, put_db, query, execute
import json
from datetime import datetime
from auth import authenticate_user, create_user_account
from adminApi import register_admin_routes
from userApi import register_user_routes
from utils import json_sanitize

app = Flask(__name__)

# Configure CORS
CORS(app, origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"], 
     allow_headers=["Content-Type", "Authorization"], 
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])


app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'super-secret-change-me')
jwt = JWTManager(app)


DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@db:5432/report_tracker')
init_db_pool(DATABASE_URL)

@app.teardown_appcontext
def teardown_db(exception=None):
    put_db()

# ----------------- Helper functions -----------------

# ----------------- Auth endpoints -----------------

# User registration (self-service)
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'msg': 'username and password required'}), 400

    success, message = create_user_account(username, password, is_admin=False)
    if success:
        return jsonify({'msg': message}), 201
    else:
        return jsonify({'msg': message}), 400

# User login (self-service)
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'msg': 'username/password required'}), 400
    
    success, result = authenticate_user(username, password)
    if not success:
        return jsonify({'msg': result}), 401
    
    token = create_access_token(identity=json.dumps(result))
    return jsonify(access_token=token)


# Get current user info
@app.route('/api/me', methods=['GET'])
@jwt_required()
def get_me():
    identity_str = get_jwt_identity()
    identity = json.loads(identity_str)  # Decode JSON string to dict
    return jsonify(identity)

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    try:
        # Test database connection
        query('SELECT 1')
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return jsonify({
        'status': 'healthy' if db_status == "connected" else 'unhealthy',
        'database': db_status,
        'timestamp': datetime.now().isoformat()
    })

# ----------------- Register route modules -----------------
register_admin_routes(app)
register_user_routes(app)




if __name__ == '__main__': 
    print('🚀 Starting Report Tracker Backend...')
    print('📋 Default admin credentials:')
    print('   Username: admin')
    print('   Password: adminpass')
    print('🔗 API available at: http://localhost:5000')
    print('📊 Database: PostgreSQL on port 5432')
    print('-' * 50)
    app.run(host='0.0.0.0', port=5000)