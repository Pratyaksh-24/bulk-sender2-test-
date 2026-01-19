from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
from backend.models.user import User
from backend.database import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({'error': 'Missing fields'}), 400

    if User.query.filter((User.username == username) | (User.email == email)).first():
        return jsonify({'error': 'User already exists'}), 400

    user = User(
        id=username, # Using username as ID for simplicity/demo, or uuid in prod
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
        role='user'
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User created successfully'}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({'error': 'Invalid credentials'}), 401

    # Generate Token
    token_payload = {
        'user_id': user.id,
        'role': user.role,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }
    
    secret = current_app.config.get('SECRET_KEY', 'dev_secret')
    token = jwt.encode(token_payload, secret, algorithm="HS256")

    return jsonify({
        'token': token,
        'user': user.to_dict()
    }), 200

@auth_bp.route('/me', methods=['GET'])
def curren_user():
    # Middleware populates request.user
    from backend.core.auth import require_auth_wrapper
    
    @require_auth_wrapper
    def _me():
        return jsonify(request.user.to_dict())
    
    return _me()
