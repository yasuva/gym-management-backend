from flask import Blueprint, request, jsonify
from models import db, Admin, User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.json

    # check if username already exists
    existing_user = User.query.filter_by(username=data["username"]).first()

    if existing_user:
        return jsonify({"message": "Username already exists"}), 400

    # create new user
    new_user = User(
        name=data["name"],
        username=data["username"],
        password=data["password"]
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"})


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json

    username = data.get("username")
    password = data.get("password")

   
    admin = Admin.query.filter_by(username=username).first()

    if admin:
        if admin.password == password:
            return jsonify({
                "message": "Admin login success",
                "role": "admin",
                "id": admin.id
            })
        else:
            return jsonify({"message": "Wrong admin password"}), 401

   
    user = User.query.filter_by(username=username).first()

    if user:
        if user.password == password:
            return jsonify({
                "message": "User login success",
                "role": "user",
                "id": user.id
            })
        else:
            return jsonify({"message": "Wrong user password"}), 401

   
    return jsonify({"message": "User not found"}), 404