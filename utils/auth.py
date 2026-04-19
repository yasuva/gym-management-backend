from flask import request, jsonify

def check_role(required_role):
    role = request.headers.get("role")

    if not role:
        return jsonify({"message": "Role missing"}), 401

    if role != required_role:
        return jsonify({"message": "Access denied"}), 403

    return None