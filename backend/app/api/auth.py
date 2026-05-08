from flask import Blueprint, request, session

from ..extensions import db
from ..models import User
from ..utils import api_error, api_success, login_required_json

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    payload = request.get_json(silent=True) or {}
    name = (payload.get("name") or "").strip()
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""

    if len(name) < 2:
        return api_error("Name must be at least 2 characters.")
    if "@" not in email or "." not in email:
        return api_error("Enter a valid email address.")
    if len(password) < 8:
        return api_error("Password must be at least 8 characters.")
    if User.query.filter_by(email=email).first():
        return api_error("An account with this email already exists.", 409)

    user = User(name=name, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    session["user_id"] = user.id
    return api_success({"user": user.to_dict()}, "Registration successful.", 201)


@auth_bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password):
        return api_error("Invalid email or password.", 401)

    session["user_id"] = user.id
    return api_success({"user": user.to_dict()}, "Login successful.")


@auth_bp.post("/logout")
@login_required_json
def logout():
    session.clear()
    return api_success(message="Logged out successfully.")


@auth_bp.get("/me")
def me():
    user_id = session.get("user_id")
    if not user_id:
        return api_success({"user": None}, "No active session.")
    user = db.session.get(User, user_id)
    if not user:
        session.clear()
        return api_success({"user": None}, "No active session.")
    return api_success({"user": user.to_dict()}, "Active session found.")
