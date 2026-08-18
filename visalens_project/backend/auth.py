import os
import time
import jwt
from functools import wraps
from flask import request, jsonify

JWT_ALG = "HS256"


def _secret():
    return os.environ.get("JWT_SECRET", "dev-secret-change-me")


def create_token(user_id, email):
    payload = {
        "user_id": user_id,
        "email": email,
        "iat": int(time.time()),
        "exp": int(time.time()) + 60 * 60 * 24 * 7,  # 7 days
    }
    return jwt.encode(payload, _secret(), algorithm=JWT_ALG)


def decode_token(token):
    return jwt.decode(token, _secret(), algorithms=[JWT_ALG])


def get_token_from_request():
    header = request.headers.get("Authorization", "")
    if header.startswith("Bearer "):
        return header[7:]
    return None


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = get_token_from_request()
        if not token:
            return jsonify({"error": "Missing auth token"}), 401
        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Session expired, please log in again"}), 401
        except Exception:
            return jsonify({"error": "Invalid auth token"}), 401
        request.user_id = payload["user_id"]
        request.user_email = payload["email"]
        return fn(*args, **kwargs)
    return wrapper
