from functools import wraps
from flask import request, jsonify, current_app
import jwt
from backend.models.user import User

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Check Header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
        
        # Check API Key (Legacy/Dev support)
        if not token:
            api_key = request.headers.get('X-API-KEY')
            if api_key:
                # Fallback to finding user by username (mock dev mode)
                user = User.query.filter_by(username=api_key).first()
                if user:
                    request.user = user
                    return f(*args, **kwargs)

        if not token:
            return jsonify({'error': 'Token is missing'}), 401

        try:
            secret = current_app.config.get('SECRET_KEY', 'dev_secret')
            data = jwt.decode(token, secret, algorithms=["HS256"])
            user = User.query.filter_by(id=data['user_id']).first()
            
            if not user:
                return jsonify({'error': 'User not found'}), 401
                
            request.user = user
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired'}), 401
        except Exception as e:
            return jsonify({'error': 'Token invalid'}), 401

        return f(*args, **kwargs)
    return decorated

# Alias for use inside other routes if needed
require_auth_wrapper = require_auth
