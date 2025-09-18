from functools import wraps


from flask import jsonify, request
from jwt import ExpiredSignatureError, InvalidTokenError
from services.models.models import User,Role
import jwt

from config.config import Config as cfg
SECRET_KEY='tasmac'


def authorize(required_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            token = request.headers.get("Authorization")
            if not token:
                return jsonify({"error": "Token is missing"}),
            token = token.replace("Bearer ", "")
            try:
                payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            except ExpiredSignatureError:
                return jsonify({"error": "Token has expired"}), 401
            except InvalidTokenError:
                return jsonify({"error": "Invalid token"}), 401

            current_user = payload.get('sub')
            if not current_user:
                return jsonify({"error": "Unauthorized access"}), 403

            current_user_data = User.query.filter_by(username=current_user).first()
            role = Role.query.filter_by(role_id=current_user_data.role_id).first()
            usertype = role.role_name

            if usertype not in required_roles:
                return jsonify({"error": "Access denied for user type"}), 403

            # Check if the decorated function accepts user_id
            if 'user_id' in f.__code__.co_varnames:
                return f(*args, **kwargs, user_id=current_user_data.user_id)
            else:
                return f(*args, **kwargs)

        return decorated_function
    return decorator

