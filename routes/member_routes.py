from flask import Blueprint, request, jsonify
from models import db, User, Membership
from datetime import datetime, date
from utils.auth import check_role

member_bp = Blueprint("member", __name__)

# ➕ ADD MEMBER (ADMIN ONLY)
@member_bp.route("/add-member", methods=["POST"])
def add_member():

    auth = check_role("admin")
    if auth:
        return auth

    data = request.json

    user = User(
        name=data["name"],
        username=data["username"],
        password=data["password"]
    )
    db.session.add(user)
    db.session.commit()

    membership = Membership(
        user_id=user.id,
        plan=data["plan"],
        join_date=datetime.strptime(data["join_date"], "%Y-%m-%d"),
        expiry_date=datetime.strptime(data["expiry_date"], "%Y-%m-%d"),
        status="active"
    )

    db.session.add(membership)
    db.session.commit()

    return jsonify({"message": "Member added"})


# 👁️ VIEW ALL MEMBERS (ADMIN)
@member_bp.route("/members", methods=["GET"])
def get_members():

    auth = check_role("admin")
    if auth:
        return auth

    data = db.session.query(User, Membership).join(Membership).all()

    result = []
    for u, m in data:
        result.append({
            "user_id": u.id,
            "name": u.name,
            "plan": m.plan,
            "status": m.status
        })

    return jsonify(result)


# 🔁 UPDATE MEMBER (ADMIN)
@member_bp.route("/update/<int:user_id>", methods=["PUT"])
def update_member(user_id):

    auth = check_role("admin")
    if auth:
        return auth

    data = request.json

    # get user
    user = User.query.get(user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    # update user
    user.name = data.get("name", user.name)

    # get membership
    membership = Membership.query.filter_by(user_id=user_id).first()

    if membership:
        membership.plan = data.get("plan", membership.plan)
        membership.status = data.get("status", membership.status)

    db.session.commit()

    return jsonify({"message": "Updated successfully"})


# ❌ DELETE MEMBER (ADMIN)
@member_bp.route("/delete/<int:user_id>", methods=["DELETE"])
def delete_member(user_id):

    auth = check_role("admin")
    if auth:
        return auth

    user = User.query.get(user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    db.session.delete(user)
    db.session.commit()

    return jsonify({"message": "Deleted"})


# 👤 USER - VIEW OWN MEMBERSHIP
@member_bp.route("/my-membership/<int:user_id>", methods=["GET"])
def my_membership(user_id):

    auth = check_role("user")
    if auth:
        return auth

    membership = Membership.query.filter_by(user_id=user_id).first()

    if not membership:
        return jsonify({"message": "No membership"})

    return jsonify({
        "plan": membership.plan,
        "status": membership.status,
        "join_date": str(membership.join_date),
        "expiry_date": str(membership.expiry_date)
    })


# ❌ USER - CANCEL MEMBERSHIP
@member_bp.route("/cancel/<int:user_id>", methods=["PUT"])
def cancel_membership(user_id):

    auth = check_role("user")
    if auth:
        return auth

    membership = Membership.query.filter_by(user_id=user_id).first()

    if not membership:
        return jsonify({"message": "Not found"}), 404

    membership.status = "cancelled"
    db.session.commit()

    return jsonify({"message": "Cancelled"})


# ⏰ EXPIRY ALERT (ADMIN)
@member_bp.route("/expiry", methods=["GET"])
def expiry_alert():

    auth = check_role("admin")
    if auth:
        return auth

    today = date.today()
    members = Membership.query.filter_by(status="active").all()

    data = []
    for m in members:
        days = (m.expiry_date - today).days

        if days <= 5:
            data.append({
                "user_id": m.user_id,
                "days_left": days
            })

    return jsonify(data)