from flask import Blueprint, redirect, render_template, session, url_for

pages_bp = Blueprint("pages", __name__)


@pages_bp.get("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("pages.dashboard"))
    return render_template("auth.html")


@pages_bp.get("/dashboard")
def dashboard():
    if not session.get("user_id"):
        return redirect(url_for("pages.index"))
    return render_template("dashboard.html")
